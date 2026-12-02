"""Standalone power-domain angular TMM; frozen original rt AST, no source edits."""
import ast
import hashlib
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent


def definitions(path, names, namespace):
    tree = ast.parse(Path(path).read_text(encoding='utf-8-sig'))
    nodes = [x for x in tree.body if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes} == set(names)
    exec(compile(ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[])), str(path), 'exec'), namespace)


def load_equations(xp):
    ns = {}
    definitions(HERE/'frozen/source_bridge.py', {'ArrayNamespace'}, ns)
    eq = {'np': ns['ArrayNamespace'](xp)}
    definitions(HERE/'frozen/interfaces.py', {'silica_n', 'indices', 'rt', 'cavity_r', 'cavity_terms'}, eq)
    return eq


def directions(na, chief_deg, azimuth_deg, radial_order, phi_order):
    """Exact 3D rotation; quadrature uniform in solid angle, not uniform alpha."""
    if not 0 <= na < 1:
        raise ValueError('Air NA must be in [0,1)')
    theta, az = np.deg2rad([chief_deg, azimuth_deg])
    k = np.array([np.sin(theta)*np.cos(az), np.sin(theta)*np.sin(az), np.cos(theta)])
    e1 = np.array([np.cos(theta)*np.cos(az), np.cos(theta)*np.sin(az), -np.sin(theta)])
    e2 = np.cross(k, e1)
    if na == 0:
        return k[None, :], np.ones(1)
    # Stable interval size: avoid cancellation for the smallest NA.
    width = na*na/(1+np.sqrt(1-na*na))
    x, w = np.polynomial.legendre.leggauss(radial_order)
    mu = 1-width*(x+1)/2
    phi = 2*np.pi*np.arange(phi_order)/phi_order
    transverse = np.sqrt(np.maximum(0, (1-mu)*(1+mu)))
    vectors = (mu[:, None, None]*k + transverse[:, None, None] *
               (np.cos(phi)[None, :, None]*e1 + np.sin(phi)[None, :, None]*e2))
    weights = np.repeat(w/2/phi_order, phi_order)
    return vectors.reshape(-1, 3), weights


class AngularModel:
    def __init__(self, config, instrument, films_nm, na, chief_deg, order, xp, cache=False):
        self.config, self.xp = config, xp
        self.eq = load_equations(xp)
        self.w = xp.asarray(instrument['internal_nm'], dtype=xp.float64)
        self.n = self.eq['indices'](self.w)
        self.weight = xp.asarray(instrument['electron_weight'])
        self.left = xp.asarray(instrument['left'])
        self.alpha = xp.asarray(instrument['alpha'])
        self.instrument = instrument
        if xp is np:
            from scipy.ndimage import gaussian_filter1d
        else:
            from cupyx.scipy.ndimage import gaussian_filter1d
        self.filter = gaussian_filter1d
        self.reference = self.apply(xp.ones_like(self.w))
        vectors, weights = directions(na, chief_deg, config['chief_azimuth_deg'], order, config['azimuth_order'])
        normal = np.asarray(config['sample_normal_xyz'], dtype=float)
        normal /= np.linalg.norm(normal)
        cosine = vectors@normal
        if np.any(cosine <= 0):
            raise ValueError('Back-incident directions are outside this benchmark')
        self.cosine = xp.asarray(cosine)
        self.weights = xp.asarray(weights)
        self.films = films_nm
        self.cache = {} if cache else None
        self.chunk = config['angle_chunk']

    def apply(self, raw):
        meta = self.instrument
        f = self.filter(raw*self.weight, sigma=meta['sigma_nm']/meta['internal_step_nm'],
                        axis=-1, mode='nearest', truncate=meta['truncate_sigma'])
        return f[..., self.left]+self.alpha*(f[..., self.left+1]-f[..., self.left])

    def coefficients(self, first):
        if self.cache is not None and first in self.cache:
            return self.cache[first]
        xp = self.xp
        cosgap = self.cosine[first:first+self.chunk, None]
        invariant = xp.sqrt(xp.maximum(0., 1-cosgap*cosgap))
        n = self.n[:, None, :]
        c = xp.sqrt(1-(invariant/n)**2+0j)
        c = xp.where((n*c).imag < -1e-14, -c, c)
        result = []
        for pol in ('s', 'p'):
            q = n*c if pol == 's' else n/c
            r0 = (q[0]-q[1])/(q[0]+q[1])
            down = 2*q[0]/(q[0]+q[1]); up = 2*q[1]/(q[0]+q[1])
            rw = self.eq['rt'](self.w, n[1:], self.films, invariant, pol)[0]
            result.append((r0, -r0*rw, down*up*rw))
        value = (cosgap, result)
        if self.cache is not None:
            self.cache[first] = value
        return value

    def raw(self, gaps_um, pol_only=None):
        xp = self.xp
        gaps = xp.asarray(gaps_um, dtype=xp.float64).reshape(-1)
        out = xp.zeros((len(gaps), len(self.w)), dtype=xp.float64)
        # Memory-safe candidate chunks, all evaluations still on GPU.
        for bi in range(0, len(gaps), 2):
            current = out[bi:bi+2]
            for first in range(0, len(self.cosine), self.chunk):
                cg, coefficients = self.coefficients(first)
                phase = xp.exp(4j*xp.pi*gaps[bi:bi+2, None, None]*1000*cg[None]/self.w)
                for pi, pol in enumerate(('s', 'p')):
                    if pol_only is not None and pol != pol_only:
                        continue
                    r0, back_wafer, through_wafer = coefficients[pi]
                    z = back_wafer[None]*phase
                    amplitude = r0[None]+through_wafer[None]*phase*(1-z**self.config['returns'])/(1-z)
                    power = abs(amplitude)**2
                    fraction = 1. if pol_only else self.config['polarization_power_weights'][pol]
                    current += fraction*xp.sum(power*self.weights[first:first+self.chunk, None], axis=1)
        return out

    def predict(self, gaps_um):
        return self.instrument['exposure_ratio']*self.apply(self.raw(gaps_um))/self.reference

    def host(self, value):
        return np.asarray(value) if self.xp is np else self.xp.asnumpy(value)


def read_instrument():
    meta = json.loads((HERE/'data/instrument.json').read_text())
    with np.load(HERE/'data/instrument.npz', allow_pickle=False) as data:
        meta.update({k: data[k].copy() for k in data.files})
    return meta
