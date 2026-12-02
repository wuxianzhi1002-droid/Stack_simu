"""Execute hash-pinned equations with an explicit NumPy/CuPy namespace.

Only named function/class AST nodes are compiled; no source-module imports,
global output paths or main routines execute. This is a backend adapter, not
a silent rewrite of the running CPU sources. Array arithmetic stays on device.
"""
import ast
import hashlib
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ANALYSIS = ROOT / 'work/02_analysis_code'
FROZEN = {
    'open_optics_tilt_relay_20261002/spatial.py': '34ce2792d6d6e42fb01f4e9a500ece6b5147fcfeed8aca0143ebc8e4870d41c2',
    'optical_spectrum_web_multi_roi_20261009/continuous_receiver.py': 'e9873fa790cc850e45aeb1eeb2bac9ec8b6a126e0005f76bad6426ecc81ca298',
    'open_optics_validation_20261002/interfaces.py': '0cf0358f518f9e9fa6e8d8b82dd5a6b9c4e3b8027eb5119f566b29ff6a4cbf61',
    'optical_spectrum_web_multi_roi_20261009/simulator.py': 'fe7e48abef1f975413de72c104295e8ec73ff5efad515f565dd8f40ea09e2879',
    'multi_roi_known_film_fullband_20261009/run.py': '07ca2093f407020c41f7dc3cbf831f37843f9c5878889f6b8c9332fb7e9b1164',
}


def verify_sources():
    actual = {p: hashlib.sha256((ANALYSIS/p).read_bytes()).hexdigest() for p in FROZEN}
    if actual != FROZEN:
        raise RuntimeError('Frozen CPU source changed; review and version GPU adapter before continuing')
    return actual


def gpu_source_hashes():
    directory=Path(__file__).parent
    return {name:hashlib.sha256((directory/name).read_bytes()).hexdigest() for name in
            ['source_bridge.py','backend.py','inverse.py','run_gpu.py','validate_gpu.py']}


class ArrayNamespace:
    """CuPy does not support cp.array([device_array, ...]); stack explicitly."""
    def __init__(self, xp): self.xp = xp
    def __getattr__(self, name):
        operation = getattr(self.xp, name)
        if isinstance(operation, self.xp.ufunc):
            # NumPy accepts sequence inputs to ufuncs; CuPy requires explicit
            # device arrays. Adapt inputs, not equations or returned precision.
            def sequence_safe(*args, **kwargs):
                args = tuple(self.array(a) if isinstance(a, (list, tuple)) else a for a in args)
                return operation(*args, **kwargs)
            return sequence_safe
        return operation
    def divide(self, a, b, out=None, where=True):
        # CuPy ufunc support for NumPy's where keyword is version-dependent.
        # Avoid both unsupported keywords and zero divisions in masked cells.
        xp = self.xp
        if where is True: return xp.divide(a, b, out=out)
        safe = xp.where(where, b, 1.)
        result = xp.where(where, xp.divide(a, safe), out if out is not None else 0.)
        if out is not None: out[...] = result; return out
        return result
    def array(self, value, dtype=None):
        xp = self.xp
        if isinstance(value, (list, tuple)) and value:
            def has_array(x):
                return isinstance(x, xp.ndarray) or (isinstance(x, (list, tuple)) and any(has_array(y) for y in x))
            if any(has_array(x) for x in value):
                result = xp.stack([self.array(x, dtype=dtype) for x in value])
                return result.astype(dtype, copy=False) if dtype else result
        return xp.array(value, dtype=dtype)


class NufftNamespace:
    def __init__(self, lib, gpu): self.lib, self.gpu = lib, gpu
    def Plan(self, *args, **kwargs):
        if self.gpu: kwargs.pop('nthreads', None)
        return self.lib.Plan(*args, **kwargs)
    def nufft2d3(self, *args, **kwargs):
        if self.gpu: kwargs.pop('nthreads', None)
        return self.lib.nufft2d3(*args, **kwargs)


def load_nodes(relative, names, namespace):
    path = ANALYSIS/relative
    tree = ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    if {node.name for node in selected} != set(names): raise RuntimeError('Missing pinned source definition')
    # Strip unused grid-image/ROI methods, whose pointer-cache is NumPy-specific.
    for node in selected:
        if isinstance(node, ast.ClassDef) and node.name == 'Cavity':
            node.body = [n for n in node.body if not isinstance(n, ast.FunctionDef) or n.name in
                         {'__init__', 'boundary_apply', 'wafer', 'paths'}]
    module = ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[]))
    exec(compile(module, str(path), 'exec'), namespace)


def build_equations(xp, nufft, gpu=False):
    verify_sources()
    ns = {'np': ArrayNamespace(xp), 'finufft': NufftNamespace(nufft, gpu),
          'P': xp.asarray([100000., 30., 10., 40., 40.], dtype=xp.float64)}
    load_nodes('open_optics_validation_20261002/interfaces.py',
               {'silica_n', 'indices', 'rt', 'cavity_terms'}, ns)
    load_nodes('open_optics_tilt_relay_20261002/spatial.py', {'circle_weights', 'Cavity'}, ns)
    load_nodes('optical_spectrum_web_multi_roi_20261009/simulator.py',
               {'parameters', 'roi_layout', 'central_factors', 'reconstruct_current'}, ns)

    @lru_cache(maxsize=16)
    def leggauss(n):
        # Immutable quadrature construction only; no physical evaluation on CPU.
        t, w = np.polynomial.legendre.leggauss(n)
        return xp.asarray(t, dtype=xp.float64), xp.asarray(w, dtype=xp.float64)
    ns['leggauss'] = leggauss
    load_nodes('optical_spectrum_web_multi_roi_20261009/continuous_receiver.py', {'disk', 'gram_many'}, ns)
    return SimpleNamespace(**ns)


def availability():
    try:
        import cupy as cp
        import cufinufft
        if not hasattr(cufinufft, 'nufft2d3'): raise RuntimeError('cuFINUFFT type 3 required (2.5.0+)')
        count = cp.cuda.runtime.getDeviceCount()
        if count < 1: raise RuntimeError('No CUDA device')
        properties=cp.cuda.runtime.getDeviceProperties(cp.cuda.runtime.getDevice())
        name=properties['name']
        if isinstance(name,bytes): name=name.decode()
        return dict(available=True, cupy=cp.__version__, cufinufft=getattr(cufinufft, '__version__', 'unknown'),
                    visible_devices=count,device_name=name,driver_version=cp.cuda.runtime.driverGetVersion())
    except Exception as exc:
        return dict(available=False, reason=f'{type(exc).__name__}: {exc}')
