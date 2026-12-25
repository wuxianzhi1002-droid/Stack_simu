"""Frozen v4 adapters and dimensioned PMMA/BARC optical model."""
from __future__ import annotations

import inspect
import os
import sys
from pathlib import Path

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS',
                 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[variable] = '1'
sys.dont_write_bytecode = True

ROOT = Path(os.environ.get('BARC_FROZEN_ROOT',
    'D:/\u6fc0\u5149\u5e72\u6d89\u4eea/simulation/Lumerical_simulation/STACK_simu')).resolve()
CODE = Path(__file__).resolve().parent
NAME = 'pmma_barc_9p_compare_20261216_v1'
OUT = Path(os.environ.get('BARC_OUTPUT', ROOT / 'work/04_results_and_datasets' / NAME)).resolve()
V4_CODE = ROOT / 'work/02_analysis_code/sparse_wavelength_phase_shift_20261214_v4'
V4_OUT = ROOT / 'work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4'
sys.path.insert(0, str(V4_CODE))

import numpy as np
import common_baseline_v4 as cb
import blind_solver_v4 as v4

LAYERS = ('PMMA', 'BARC', 'PSS', 'SOC', 'TiO2')
NOMINAL = np.array([100., .008, .006, 30., 50., 10., 40., 40., 0.])
BARC_EPS_INF = 1.7372017
# f (eV^2), E0 (eV), gamma (eV), positive damped Lorentz oscillators
BARC_OSC = np.array([
    [0.3111536, 3.0739899, .2511412],
    [0.7340384, 3.3922649, .4297401],
    [1.4926408, 3.8602791, .6837722],
    [3.2599213, 4.5442911, 1.002121],
    [14.2253804, 5.680183, .3994561],
])


def barc_index(wave):
    energy = 1239.841984 / np.asarray(wave, float)
    f, e0, gamma = BARC_OSC.T
    return np.sqrt(BARC_EPS_INF + np.sum(
        f[:, None] / (e0[:, None]**2 - energy**2 - 1j*gamma[:, None]*energy), axis=0))


def pmma_index(wave):
    l2 = (np.asarray(wave) / 1000.) ** 2
    return np.sqrt(1. + 1.1819*l2/(l2-.011313))


def dimensions(stack):
    values = [NOMINAL, np.insert(cb.LOWER_8P, 4, 30.),
              np.insert(cb.UPPER_8P, 4, 70.), np.insert(cb.SCALE_8P, 4, 10.)]
    return values if stack != 'four' else [np.delete(v, 4) for v in values]


def adapt(function, changes, extra):
    """Adapt only enumerated fragments of the fingerprinted frozen functions."""
    source = inspect.getsource(function)
    for old, new in changes:
        if old not in source:
            raise ValueError(f'{function.__name__} missing expected source fragment {old!r}')
        source = source.replace(old, new)
    env = {**function.__globals__, **extra}
    filename = f'{function.__code__.co_filename}::{function.__name__} [B adapted]'
    exec(compile(source, filename, 'exec'), env)
    return env[function.__name__]


class Cavity(cb.ComplexCavityModel8P):
    def __init__(self, wave_nm, geometry, centers_nm=None, *, stack='five'):
        super().__init__(wave_nm, geometry, centers_nm=centers_nm)
        self.stack = stack
        self.n[2] = pmma_index(self.wave)
        if stack != 'four':
            n = barc_index(self.wave)
            self.n = np.concatenate((self.n[:3], (n.real if stack == 'transparent'
                                                 else n)[None, :], self.n[3:]))


def adapt_method(function, changes):
    from textwrap import dedent
    source = dedent(inspect.getsource(function))
    for old, new in changes:
        assert old in source, old
        source = source.replace(old, new)
    namespace = dict(function.__globals__)
    exec(compile(source, f'{function.__code__.co_filename} [B adapted]', 'exec'), namespace)
    return namespace[function.__name__]


Cavity.evaluate_complex = adapt_method(cb.ComplexCavityModel8P.evaluate_complex, [
    ('p.shape[0] == 7', 'p.shape[0] == len(self.n)'),
    ('p.shape[0] == 8', 'p.shape[0] == len(self.n) + 1'),
    ('p[7]', 'p[-1]'), ('p[3:7]', 'p[3:len(self.n)]'),
    ('Expected 7 or 8 parameters', 'Parameters incompatible with the optical stack'),
])
Cavity.evaluate_dc = adapt_method(cb.ComplexCavityModel8P.evaluate_dc, [
    ('p[3:7]', 'p[3:len(self.n)]'),
])

ACQUISITION_EDITS = [
    ('    t_total_s: float = 1.0,', '    stack: str = "five",\n    trace: dict | None = None,\n    t_total_s: float = 1.0,'),
    ('    if p_true.shape[0] == 7:', '    n_params = 8 if stack == "four" else 9\n    if p_true.shape[0] == n_params - 1:'),
    ('p_true.shape[0] == 8', 'p_true.shape[0] == n_params'),
    ('Expected 7 or 8 parameters', 'Parameters incompatible with the optical stack'),
    ('ComplexCavityModel8P(w_nom, geometry)', 'Cavity(w_nom, geometry, stack=stack)'),
    ('ComplexCavityModel8P(lam, geometry, centers_nm=centers_nm)',
     'Cavity(lam, geometry, centers_nm=centers_nm, stack=stack)'),
    ('theta_eff[7]', 'theta_eff[-1]'), ('theta_eff[:7]', 'theta_eff[:-1]'),
    ('    if not zero_noise and lamp_fluct_rms > 0.0:',
     '    gray = color = mon_codes = None\n    if not zero_noise and lamp_fluct_rms > 0.0:'),
    ('    return {\n        "wave_nm"',
     '    if trace is not None:\n'
     '        trace.update({"frames_after_monitor_e": frames_e, "z_ref_e": z_ref_nom_e,\n'
     '                      "rel_dk": rel_k, "abs_dk": abs_k, "ppm_cav": ppm_cav,\n'
     '                      "ppm_ref": ppm_ref, "centers_nm": cm_nom.centers if centers_nm is None else centers_nm,\n'
     '                      "theta_drift": theta_eff - p_true8, "e2_field_factor": loss,\n'
     '                      "lamp_gray": gray, "lamp_color": color, "monitor_codes": mon_codes})\n'
     '    return {\n        "wave_nm"'),
]
acquire = adapt(v4.simulate_pzt_acquisition_v4, ACQUISITION_EDITS, {'Cavity': Cavity})


def quadrature_grid(wave, order=16):
    """Gauss–Hermite nodes and normalized weights for the 0.05 nm Gaussian."""
    node, weight = np.polynomial.hermite.hermgauss(order)
    lam = np.asarray(wave)[:, None] + (0.05 / (2.0 * np.sqrt(np.log(2.0)))) * node
    return lam, weight / np.sqrt(np.pi)


class IntegratedCavity:
    """The frozen four-step noiseless demodulation with explicit spectral integration."""
    def __init__(self, wave, geometry, stack, order=16):
        self.wave = np.asarray(wave, float)
        self.lam, weight = quadrature_grid(wave, order)
        self.optical = Cavity(self.lam.ravel(), geometry, stack=stack)
        self.phase = np.exp(-2j*np.pi*(self.wave[:, None, None]/4) *
                            np.arange(4)[None, None, :] / self.lam[:, :, None])
        self.integral = self.phase * weight[None, :, None]
        self.opd = np.outer(self.wave/4, np.arange(4))

    def evaluate_complex(self, p, **kwargs):
        field = self.optical.evaluate_complex(p).reshape(5, len(self.wave), -1)
        ac = np.einsum('rwg,wgm->rwm', field, self.integral).real
        # A phase-independent DC term is removed by the frozen demodulator.
        return v4.demodulate_mstep_gls(ac, self.opd, self.wave, np.ones(ac.shape[:2]))


def read(path):
    import json
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    cb.atomic_json(path, obj)


def initialize():
    return cb.load_frozen_bundle(), cb.Port1Radiometry('Diel_5050')


def verify_upstream(snapshot, *, before=False):
    history = read(V4_OUT / 'frozen_input_hashes.json')
    manifest = read(V4_OUT / 'manifest_sha256.json')
    expected = dict(history)
    for field in ('code_files_sha256', 'output_files_sha256'):
        expected.update(manifest[field])
    paths = {path: ROOT / path for path in expected}
    for name in ['manifest_sha256.json', 'frozen_input_hashes.json', 'blind_truth_sealed_hashes.json']:
        path = V4_OUT / name
        paths[path.relative_to(ROOT).as_posix()] = path
    actual = {key: cb.file_sha256(path) for key, path in paths.items()}
    historical_diffs = {k: {'historical': v, 'observed': actual[k]}
                        for k, v in expected.items() if actual[k] != v}
    allowed = {
        'wiki/04_Experiments/Sparse_Wavelength_PhaseShift_Feasibility_20261211_v1.md',
        'wiki/04_Experiments/Sparse_Wavelength_PhaseShift_8Param_Coupled_20261211_v2.md',
    }
    if set(historical_diffs) - allowed:
        raise ValueError(f'Numerical or v4 frozen input fingerprint mismatch: {historical_diffs}')
    seal = read(V4_OUT / 'blind_truth_sealed_hashes.json')
    for name, key in [('blind_truth_table.json', 'blind_truth_table_sha256'),
                      ('blind_observations.npz', 'blind_observations_npz_sha256')]:
        if cb.file_sha256(V4_OUT / name) != seal[key]:
            raise ValueError(f'Frozen v4 blind seal mismatch: {name}')
    obj = {'historical_differences': historical_diffs, 'files': actual, 'count': len(actual),
           'verified_v4_blind_seal': True}
    if before and not snapshot.exists():
        write(snapshot, obj)
    elif read(snapshot) != obj:
        raise ValueError('Frozen input changed after start')
    return obj
