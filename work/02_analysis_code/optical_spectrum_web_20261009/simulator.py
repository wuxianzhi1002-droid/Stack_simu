"""Browser adapter for the existing TMM, vector cavity and strict instrument."""
from pathlib import Path
import copy
import json
import sys
import time
import numpy as np
from scipy.interpolate import CubicSpline
from threadpoolctl import threadpool_limits
from continuous_receiver import gram as continuous_gram

ROOT = Path(__file__).resolve().parents[3]
CORE = ROOT / "work/02_analysis_code/open_optics_tilt_relay_20261002"
sys.path.insert(0, str(CORE))
from spatial import Cavity
from interfaces import indices, cavity_terms
from fullband_limit import Flat
sys.path.insert(0, str(ROOT / "work/02_analysis_code/gpu_acc"))
from v16_optimizer.eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend
threadpool_limits(2)

DEFAULT = dict(mode="spatial", gap_um=100., hsq_nm=30., pss_nm=10.,
               soc_nm=40., tio2_nm=40., theta_deg=.1,
               beta_x_deg=.0008, beta_y_deg=.0006,
               beam_mm=1., profile="hard", roi_um=200.,
               roi_x_um=0., roi_y_um=0., na=.0125, focus_um=0.,
               grid=512, window_mm=1.6, pupil_radial=128, pupil_azimuthal=512,
               roi_radial=24, roi_azimuthal=96, node_step_nm=.625,
               check_level="extended", output_step_nm=.02,
               start_nm=200., stop_nm=600., ils_nm=.02)
RANGES = dict(gap_um=(95.,105.), hsq_nm=(20.,40.), pss_nm=(1.,20.),
              soc_nm=(30.,50.), tio2_nm=(30.,50.), theta_deg=(0.,.2),
              beta_x_deg=(-.005,.005), beta_y_deg=(-.005,.005),
              beam_mm=(.3,1.), roi_um=(50.,400.), roi_x_um=(-100.,100.),
              roi_y_um=(-100.,100.), na=(.0003,.0125), focus_um=(-100.,100.),
              window_mm=(1.2,3.2), node_step_nm=(.3125,10.),
              start_nm=(200.,598.), stop_nm=(202.,600.), ils_nm=(.005,.1))
INTEGER_CHOICES = dict(grid=(256,512,1024), pupil_radial=(16,32,64,128,256),
                       pupil_azimuthal=(64,128,256,512,1024),
                       roi_radial=(12,24,48), roi_azimuthal=(48,96,192))
KERNEL_VERSION = "continuous-pupil-20261009"
INPUT = ROOT / "work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz"


class Cancelled(Exception):
    pass


def validate(payload):
    if not isinstance(payload, dict):
        raise ValueError("参数必须为对象。")
    unknown = set(payload)-set(DEFAULT)
    if unknown:
        raise ValueError("未知参数：" + ", ".join(sorted(unknown)))
    p = {**DEFAULT, **payload}
    for key, (lo, hi) in RANGES.items():
        if isinstance(p[key], bool):
            raise ValueError(f"{key} 必须为数值。")
        try:
            p[key] = float(p[key])
        except (TypeError, ValueError):
            raise ValueError(f"{key} 必须为数值。")
        if not np.isfinite(p[key]) or not lo <= p[key] <= hi:
            raise ValueError(f"{key} 必须在 {lo}–{hi} 范围内。")
    if p["mode"] not in ("plane", "spatial"):
        raise ValueError("计算方式无效。")
    if p["profile"] not in ("hard", "supergaussian8"):
        raise ValueError("光斑形状无效。")
    for key, choices in INTEGER_CHOICES.items():
        if isinstance(p[key], bool) or p[key] not in choices:
            raise ValueError(f"{key} 只能选择 {choices}。")
        p[key] = int(p[key])
    if p["output_step_nm"] not in (.01,.02,.04,.08):
        raise ValueError("输出间隔只能选择0.01、0.02、0.04或0.08 nm。")
    if p["check_level"] not in ("spectral","extended"):
        raise ValueError("数值检查方式无效。")
    if p["stop_nm"]-p["start_nm"] < 2:
        raise ValueError("波段宽度至少为2 nm。")
    if p["mode"] == "spatial":
        if p["window_mm"] < p["beam_mm"]*1.2:
            raise ValueError("空间窗口至少为光斑直径的1.2倍；此限制不代表窗口已收敛。")
        radius = p["roi_um"]/2 + np.hypot(p["roi_x_um"],p["roi_y_um"])
        if radius > p["beam_mm"]*500:
            raise ValueError("ROI应位于名义照明范围内，请减小ROI或偏移。")
    return p


def parameters(p):
    return np.array([p["gap_um"]*1000,p["hsq_nm"],p["pss_nm"],p["soc_nm"],p["tio2_nm"]])


def instrument(p):
    a = np.load(INPUT, allow_pickle=False)
    config = copy.deepcopy(json.loads(a["config_json"].item()))
    config["SPECTROMETER"]["ILS_FWHM_NM"] = p["ils_nm"]
    step = p.get("output_step_nm", .02)
    count = int(np.floor((p["stop_nm"]-p["start_nm"])/step+1e-8))+1
    axis = p["start_nm"]+np.arange(count)*step
    # Keep ILS tails inside the calculation margin even when the user broadens it.
    margin = max(float(a["margin"]), 4*p["ils_nm"]/2.354820045/1000+.002/1000)
    model = Eq99xNumpyStrictSpectrometerBackend(axis/1000,config,margin).model
    def response(r):
        y = model.exposure_ratio*model._convolve_and_sample(model.electron_weight*r)/model.reference_sampled
        if not np.all(np.isfinite(y)):
            raise ValueError("仪器输出出现非有限数值。")
        return y
    return axis, model, response


class WebCavity(Cavity):
    """Keep receive axis consistent with user-selected gap incidence."""
    def image(self, e, na=.0125, focus_depth_m=0., axis_theta_deg=None):
        axis = tuple(np.rad2deg(self.theta)) if axis_theta_deg is None else axis_theta_deg
        return super().image(e,na,focus_depth_m,axis)


def central_factors(w, p, npaths=13):
    # Existing helper evaluated with CURRENT films and angle, never nominal P.
    r0,rb,td,tu,rw,_ = cavity_terms(np.atleast_1d(w),parameters(p)[1:],
                                  gap_angle_deg=p["theta_deg"])
    a = np.empty((len(np.atleast_1d(w)),npaths),complex)
    a[:,0] = r0
    a[:,1:] = (td*tu*rw)[:,None]*(rb*rw)[:,None]**np.arange(npaths-1)
    f = a[:,:,None]*a[:,None,:].conj()
    if np.min(abs(f)) < 1e-24:
        raise ValueError("路径系数过小，当前系数分离不稳定。")
    return f


def direct_gram(w, p, grid=None):
    c = WebCavity(float(w),n=grid or p["grid"],side_m=p["window_mm"]*1e-3,
                  beta_deg=(p["beta_x_deg"],p["beta_y_deg"]),
                  theta_deg=(p["theta_deg"],0.),parameters_nm=parameters(p),
                  beam_diameter_m=p["beam_mm"]*1e-3,beam_profile=p["profile"])
    paths = c.paths(returns=12)
    g = continuous_gram(c,paths,p["na"],p["pupil_radial"],p["pupil_azimuthal"],
               p["roi_radial"],p["roi_azimuthal"],roi_diameter_m=p["roi_um"]*1e-6,
               roi_center_m=(p["roi_x_um"]*1e-6,p["roi_y_um"]*1e-6),
               focus_depth_m=p["focus_um"]*1e-6)
    v = np.exp(1j*np.arange(len(paths))*c.phi)
    return g, float(np.real(v@g@v.conj()))


def reconstruct_current(g, w, p):
    v = np.exp(1j*np.arange(g.shape[-1])[None,:]*
               (4*np.pi*p["gap_um"]*1000*np.cos(np.deg2rad(p["theta_deg"]))/w)[:,None])
    return np.real(np.einsum("ni,nij,nj->n",v,g,v.conj()))


def simulate(payload, progress=lambda *args:None, cancelled=lambda:False):
    p = validate(payload)
    start = time.perf_counter()
    def update(value, message):
        if cancelled():
            raise Cancelled("计算已停止。")
        progress(value,message)
    update(1,"初始化材料与严格仪器响应")
    axis, model, response = instrument(p)
    internal = model.internal_nm
    warnings = ["材料、源谱、QE与参考通道采用现有名义模型；输出为无随机噪声合成光谱。"]
    if p["mode"] == "plane":
        update(40,"计算平行层TMM")
        flat = Flat(internal,indices(internal),np.sin(np.deg2rad(p["theta_deg"])))
        raw = flat.raw(parameters(p))
        checks = {"status":"plane_limit","description":"单角度p偏振平行层TMM；光斑、楔角、ROI与接收NA不进入此模型。"}
        warnings.append(checks["description"])
    else:
        nyquist_sin = internal.min()*1e-9/(2*(p["window_mm"]*1e-3/p["grid"]))
        if np.sin(np.deg2rad(p["theta_deg"]))+p["na"] >= nyquist_sin:
            raise ValueError("当前空间网格不能覆盖全部接收角谱，请增加N、减小窗口W或降低入射角/NA。")
        # Fresh geometry for every request; all user-selected physical inputs apply.
        spacing = p["node_step_nm"]
        knots = np.unique(np.r_[np.arange(np.floor(internal.min()),internal.max(),spacing),
                                np.ceil(internal.max())])
        grams = []
        for j,w in enumerate(knots):
            update(5+65*j/len(knots),f"二维传播节点 {j+1}/{len(knots)} · {w:.3f} nm")
            g,_ = direct_gram(w,p)
            grams.append(g)
        geometry = np.array(grams)/central_factors(knots,p)
        spline = CubicSpline(knots,geometry,axis=0)
        raw = np.empty_like(internal)
        for k in range(0,len(internal),2048):
            w = internal[k:k+2048]
            g = spline(w)*central_factors(w,p)
            raw[k:k+len(w)] = reconstruct_current(g,w,p)
        # Six independent off-knot checks, separate from two grid-refinement checks.
        holdouts = p["start_nm"]+np.array([.00731,.13,.31,.53,.73,.99137])*(p["stop_nm"]-p["start_nm"])
        spectral_errors = []
        for j,w in enumerate(holdouts):
            update(72+12*j/len(holdouts),f"独立波长检查 {j+1}/{len(holdouts)}")
            _,exact = direct_gram(w,p)
            g = spline(np.array([w]))*central_factors(np.array([w]),p)
            spectral_errors.append(abs(float(reconstruct_current(g,np.array([w]),p)[0])-exact))
        spatial_errors, pupil_errors, roi_errors = [], [], []
        if p["check_level"] == "extended":
            for j,w in enumerate([holdouts[0],holdouts[2]]):
                update(85+3*j,f"空间加密检查 {j+1}/2：{p['grid']}→{2*p['grid']}")
                _,coarse = direct_gram(w,p)
                _,fine = direct_gram(w,p,2*p["grid"])
                spatial_errors.append(abs(coarse-fine))
            w = holdouts[0]
            _,coarse = direct_gram(w,p)
            update(92,"独立 pupil 积分加密检查")
            _,fine = direct_gram(w,{**p,"pupil_radial":2*p["pupil_radial"],
                                   "pupil_azimuthal":2*p["pupil_azimuthal"]})
            pupil_errors.append(abs(coarse-fine))
            update(94,"独立 ROI 积分加密检查")
            _,fine = direct_gram(w,{**p,"roi_radial":2*p["roi_radial"],
                                   "roi_azimuthal":2*p["roi_azimuthal"]})
            roi_errors.append(abs(coarse-fine))
        max_spec = float(max(spectral_errors))
        max_space = float(max(spatial_errors)) if spatial_errors else None
        measured = spectral_errors+spatial_errors+pupil_errors+roi_errors
        status = "sampled_fail" if max(measured)>=2e-5 else ("sampled_pass" if spatial_errors else "partial_check")
        checks = dict(status=status,
                      interpolation_max_abs_R=max_spec,spatial_max_abs_R=max_space,
                      criterion=2e-5,knot_count=len(knots),holdout_count=6,
                      pupil_max_abs_R=max(pupil_errors) if pupil_errors else None,
                      roi_max_abs_R=max(roi_errors) if roi_errors else None,
                      holdout_wavelengths_nm=holdouts.tolist(),
                      spectral_errors_R=spectral_errors,spatial_errors_R=spatial_errors,
                      spatial_check_count=len(spatial_errors),grid=p["grid"],returns=12,
                      pupil_check_count=len(pupil_errors),roi_check_count=len(roi_errors),
                      window_check_count=0,receiver="continuous_polar_type3_nufft",
                      description="6个谱留出点；扩展模式另检查2个空间点及1个pupil/ROI点。不含窗口或多程截断收敛，不是全波段或全bounds认证。")
        warnings.append(checks["description"])
        if checks["status"] == "sampled_fail":
            warnings.append("本次参数未通过抽样数值门槛，光谱仅供探索；不能据此报告精度。")
        if p["profile"] == "hard":
            warnings.append("硬边照明保留原数值困难，本次检查不能替代完整收敛验证。")
        if status == "partial_check":
            warnings.append("仅完成谱插值抽查，空间、pupil、ROI未检查；不能视为数值收敛通过。")
        warnings.append("当前设置每次独立重算；不使用历史名义参数缓存。真实光源、未知镀膜和实验误差未认证。")
    if p["output_step_nm"] > .02:
        warnings.append("较粗输出采样可能使短波端高次腔谐波混叠；基频粗定位可行不等于精细反演已验证。ILS未随输出间隔自动改变。")
    update(97,"施加source/QE、ILS与参考归一化")
    spectrum = response(raw)
    reference_flat = Flat(internal,indices(internal),np.sin(np.deg2rad(p["theta_deg"])))
    plane = response(reference_flat.raw(parameters(p)))
    update(99,"保存光谱与参数记录")
    return dict(kernel_version=KERNEL_VERSION,parameters=p,wavelength_nm=axis.tolist(),spectrum=spectrum.tolist(),
                plane_spectrum=plane.tolist(),checks=checks,warnings=warnings,
                elapsed_seconds=time.perf_counter()-start,internal_points=len(internal),
                source_model="EQ99X digitized nominal spectrum",random_noise=False,
                height_definition="h = -gap relative to RF lower plane at x=y=0",
                rmse_vs_plane=float(np.sqrt(np.mean((spectrum-plane)**2))))
