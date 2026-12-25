"""PMMA materials, detector proxies, and adapters for the frozen Verification B forward model."""
from __future__ import annotations
import os
import sys
from functools import lru_cache

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"
sys.dont_write_bytecode = True

from freeze import CODE, OUT
import numpy as np
from scipy.interpolate import PchipInterpolator

V2 = CODE / "sparse_wavelength_phase_shift_20261211_v2"
V3 = CODE / "sparse_wavelength_phase_shift_20261211_v3"
V4 = CODE / "sparse_wavelength_phase_shift_20261214_v4"
sys.path[0:0] = list(map(str, (V4, V3, V2)))
import blind_solver_v4 as frozen
import common_baseline as base
from lineshape_and_forward_v3 import lineshape_quadrature_grid
from m1_h1_eq99x_pareto import compute_complex_jacobians_8p

PARAMS = ("gap_nm", "beta_x_deg", "beta_y_deg", "PMMA_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_nm")
RECIPES = np.array([[30,10,40,40], [15,5,25,25], [60,18,65,65], [80,10,40,20], [20,15,30,70], [35,3,55,45]], float)
NOMINAL = np.r_[100., 0., 0., RECIPES[0], 0.]
WINDOWS = {"Opt250": (250, 600), "Pure_NIR": (700, 1650), "Vis_NIR": (400, 1650), "Hybrid_UV_NIR": (250, 1650)}
LAYERS = ("PMMA", "PSS", "SOC", "TiO2")
WL_FWHM = 0.05
BOUNDS_LO = np.array([90, -.0155, -.0155, 10, 1, 15, 12, -10.], float)
BOUNDS_HI = np.array([110, .0155, .0155, 95, 25, 80, 85, 10.], float)

def pmma_index(wave_nm):
    wave = np.asarray(wave_nm, float)
    if (wave < 240).any():
        raise ValueError("PMMA UV absorption below 240 nm requires a separately calibrated model")
    # The Gaussian integration at a 250 nm channel extends slightly below its center.
    u = (wave / 1000.)**2
    return np.sqrt(1 + 1.1819 * u / (u - .011313)) + 0j

def glass_ii(wave_nm):
    u = (np.asarray(wave_nm) / 1000.)**2
    coeff = [(0.03550277875,-0.004826183477), (0.7353314507,0.005808687673),
             (0.3334560303,0.01399572492), (0.9269506614,101.2182926)]
    return np.sqrt(1 + sum(a * u / (u - b) for a, b in coeff))

def glass_ii_dn_dt(wave_nm):
    u = (np.asarray(wave_nm) / 1000.)**2
    return 1e-6 * (9.545124 - .09835579*u + .2003170/u - .002209816/u**2 + .0001980644/u**3)

@lru_cache
def tabulation(name):
    lines = (OUT / "references" / name).read_text(encoding="utf-8").split("data: |", 1)[1].strip().splitlines()
    table = np.array([[float(v) for v in row.split()] for row in lines])
    table[:, 0] *= 1000
    if not np.all(np.diff(table[:, 0]) > 0) or np.any(table[:, 1:] < 0):
        raise ValueError(name)
    return table

@lru_cache
def interpolator(name):
    data = tabulation(name)
    return PchipInterpolator(data[:, 0], data[:, 1:], extrapolate=False)

def nk(name, wave, linear=False):
    data = tabulation(name)
    wave = np.asarray(wave)
    if np.any(wave < data[0,0]) or np.any(wave > data[-1,0]):
        raise ValueError(f"Optical data out of range: {name}")
    parts = np.stack([np.interp(wave, data[:, 0], data[:, j]) for j in (1, 2)], -1) if linear else interpolator(name)(wave)
    return parts[..., 0] + 1j*parts[..., 1]

def devore(wave, axis):
    data = (OUT / "references" / f"tio2_devore_{axis}.yml").read_text(encoding="utf-8")
    a, b, _, c, _, *_ = map(float, data.split("coefficients:")[1].strip().split())
    wave = np.asarray(wave)
    if (wave < 430).any() or (wave > 1530).any():
        raise ValueError("DeVore rutile range: 430–1530 nm")
    return np.sqrt(a + b / ((wave / 1000)**2 - c))

@lru_cache
def geometry():
    return base.load_frozen_bundle()["geometry"]

@lru_cache(maxsize=72)
def frozen_model(wavelengths):
    return base.ComplexCavityModel8P(np.asarray(wavelengths), geometry())

@lru_cache
def carrier_ii():
    carrier = base.extract(base.BUNDLE / "code/model.py", ("center_carrier",), {})["center_carrier"]
    # Isolate the single refractive-index substitution in the original Snell trace.
    import ast
    trees = ast.parse((base.BUNDLE / "code/model.py").read_text(encoding="utf-8"))
    node = next(i for i in trees.body if isinstance(i, ast.FunctionDef) and i.name == carrier.__name__)
    assignment = next(i for i in node.body if isinstance(i, ast.Assign) and
                      any(isinstance(t, ast.Name) and t.id == "n" for t in i.targets))
    assignment.value = ast.Call(func=ast.Name(id="glass_ii", ctx=ast.Load()),
                                args=[ast.Name(id="w", ctx=ast.Load())], keywords=[])
    scope = {"glass_ii": glass_ii}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])), "<carrier_ii>", "exec"), scope)
    return scope[carrier.__name__]

class Model(base.ComplexCavityModel8P):
    def __init__(self, wave, geom=None, centers_nm=None, *, material="I", sensitivity=None):
        # Public runs all use the sealed geometry. Cache read-only wavelength-dependent arrays.
        cached = frozen_model(tuple(float(w) for w in wave))
        self.__dict__.update(cached.__dict__)
        if geom is not None and geom is not geometry():
            raise ValueError("Unexpected geometry")
        if centers_nm is not None:
            self.centers = np.asarray(centers_nm)
        self.n = cached.n.copy()
        if material != "HSQ":
            self.n[2] = pmma_index(self.wave)
        if material == "II":
            self.n[0] = glass_ii(self.wave)
            self.n[5] = nk("tio2_siefke.yml", self.wave)
            self.n[6] = nk("cu_johnson.yml", self.wave, linear=sensitivity == "Cu_linear")
            self.transverse = np.linalg.norm(carrier_ii()(self.wave, geometry()["planes"], np), axis=1)
            self.cos_cav = np.sqrt(1 - self.transverse**2)
            self.q = 4*np.pi*self.cos_cav/self.wave
            adm = self.n[:2] / np.sqrt(1 - (self.transverse/self.n[:2])**2 + 0j)
            self.r0 = (adm[0]-adm[1])/(adm[0]+adm[1])
            self.tt = 1-self.r0**2
        if sensitivity == "proxy_low":
            self.n[3] += -.12 - .04j
            self.n[4] += -.10
        elif sensitivity == "proxy_high":
            self.n[3] += .15 + .10j
            self.n[4] += .20 + .08j
        elif sensitivity in ("rutile_o", "rutile_e"):
            valid = (self.wave >= 430) & (self.wave <= 1530)
            self.n[5, valid] = devore(self.wave[valid], sensitivity[-1])
        elif sensitivity == "PMMA_extrap":
            outside = ((self.wave < 437) | (self.wave > 1052))
            self.n[2, outside] += .02 + .005j

    def _film_paths(self, film, n_sub=None, r0=None, tt=None):
        return self.stack_paths(list(zip(LAYERS, film, strict=True)), n_sub=n_sub, r0=r0, tt=tt)

    def stack_paths(self, layers, *, n_sub=None, r0=None, tt=None):
        """Ordered explicit (name, thickness_nm[, n_complex]) layers. No implicit BARC layer."""
        n = self.n[1:] if n_sub is None else n_sub
        known = dict(zip(LAYERS, n[1:-1], strict=True))
        middle = []
        for layer in layers:
            name, thickness, *override = layer
            if name == "BARC" and not override:
                raise ValueError("An explicit BARC complex index and thickness are required")
            index = override[0] if override else known[name]
            middle.append((thickness, np.broadcast_to(index, self.wave.shape)))
        indices = np.stack([n[0], *(index for _, index in middle), n[-1]])
        reflected = self.rt(self.wave, indices, [thick for thick, _ in middle], self.transverse)[0]
        r0 = self.r0 if r0 is None else r0
        tt = self.tt if tt is None else tt
        return [r0, *(tt * reflected * (-r0 * reflected)**i for i in range(12))]

def window_reflection(wave, rc, *, material="I", r_top_mode="diel_ar_0p5pct",
                      delta_T_K=0., delta_d_rf_nm=0.):
    if material != "II":
        return base.rf_slab_effective_reflection(wave, rc, r_top_mode=r_top_mode,
                                                delta_T_K=delta_T_K, delta_d_rf_nm=delta_d_rf_nm)
    if r_top_mode != "diel_ar_0p5pct":
        raise ValueError(r_top_mode)
    r = -np.sqrt(.005)
    n = glass_ii(wave) + glass_ii_dn_dt(wave)*delta_T_K
    phase = np.exp(4j*np.pi*n*(3e6*(1+.55e-6*delta_T_K)+delta_d_rf_nm)/wave)
    return r/phase + (1-r*r)*rc/(1 + r*rc*phase)

def group_index(wave, material):
    index = glass_ii if material == "II" else base.c79_refractive_index
    return index(wave) - wave*(index(wave+.01)-index(wave-.01))/.02

# Engineering digitization of typical manufacturer response plots; units are A/W.
SI_W = [250,300,350,400,450,500,550,600,633,700,800,900,930,960,1000,1050]
SI_R = [.115,.13,.145,.175,.215,.255,.285,.315,.33,.37,.43,.48,.50,.50,.43,.22]
IR_W = [900,920,950,1000,1050,1100,1200,1300,1400,1500,1550,1600,1650,1700]
IR_R = [.08,.21,.42,.55,.65,.72,.81,.89,.96,1.04,1.10,1.08,.94,.10]

def detector(wave, mode):
    wave = np.asarray(wave)
    if mode != "II":
        historical = base.responsivity_a_per_w(wave, base.uv_si_qe(wave))
        # The UV-Si equation alone is unsupported past its band. Retain it to 1050 nm
        # for model I and use the same InGaAs curve as II above the crossover.
        si = historical
        si_dark, si_rsh, si_cap = 10e-12, np.inf, 30e-12
    else:
        si = np.interp(wave, SI_W, SI_R, left=0, right=0)
        si_dark, si_rsh, si_cap = 50e-12, .6e9, 65e-12
    ir = np.interp(wave, IR_W, IR_R, left=0, right=0)
    use_ir = wave > 1000
    return (np.where(use_ir, ir, si), np.where(use_ir, .1e-9, si_dark),
            np.where(use_ir, 1e9, si_rsh), np.where(use_ir, 7e-12, si_cap))

@lru_cache
def radiometry():
    return base.Port1Radiometry("Diel_5050")

def exact_cavity(w, p, material, fold_rf=False, width=WL_FWHM, refine=1, temperature=0., sensitivity=None):
    # This converges the actual sampled Gaussian integral, using a common grid where possible.
    if not fold_rf:
        nodes, weights = np.polynomial.hermite.hermgauss(24 * refine)
        lam = (np.asarray(w)[:, None] + nodes * width / (2*np.sqrt(np.log(2)))).ravel()
        field = Model(lam, material=material, sensitivity=sensitivity).evaluate_complex(p)
        return (field.reshape(5, len(w), -1) @ weights) / np.sqrt(np.pi)
    values = []
    for center in w:
        lam, weight = lineshape_quadrature_grid(center, width, max_opd_nm=float(6e6*group_index(center, material)),
                                              grid_refine=refine)
        r = Model(lam, material=material, sensitivity=sensitivity).evaluate_complex(p[:7])
        total = window_reflection(lam, r, material=material, delta_T_K=temperature) / .995
        values.append(np.trapz(total*np.exp(-4j*np.pi*1000*p[7]/lam)*weight, lam, axis=1))
    return np.array(values).T

