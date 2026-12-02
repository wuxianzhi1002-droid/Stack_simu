"""Compare a frozen five-ROI spectrum with a conditional three-fiber DWS model.

This script does not claim experimental accuracy. ROI uncertainty is a local
linear propagation around the saved TMM-only solution; DWS is a coherent
Gaussian overlap at three assumed fiber sites. Original files are read-only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
CODE = ROOT / 'work/02_analysis_code/multi_roi_gpu_20261010'
sys.path.insert(0, str(CODE))
import source_bridge
import backend
from backend import SpatialBackend
FROZEN_ANALYSIS = ROOT / 'work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v4_scxm685/frozen_dependencies_01/frozen_snapshot/work/02_analysis_code'
sys.path.insert(0, str(ROOT / 'work/02_analysis_code/gpu_acc'))
sys.path.insert(0, str(ROOT / 'work/02_analysis_code/open_optics_validation_20261002'))
sys.path.insert(0, str(FROZEN_ANALYSIS / 'open_optics_validation_20261002'))
source_bridge.ANALYSIS = FROZEN_ANALYSIS
backend.ANALYSIS = FROZEN_ANALYSIS
source_bridge.verify_sources()
_original_cpu_web = backend.cpu_web
def _cpu_web_with_original_input():
    module = _original_cpu_web()
    module.INPUT = ROOT / 'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz'
    return module
backend.cpu_web = _cpu_web_with_original_input

C = {'wavelength_m': 632.9915e-9, 'fiber_radius_m': 0.5e-3,
     'fiber_mode_radius_m': 50e-6, 'beam_radius_m': 0.9e-3,
     'detector_power_W_per_fiber': 10e-9, 'visibility': 0.5,
     'quantum_efficiency': 0.8, 'integration_s': 1.0,
     'n_trials': 500, 'seed': 20261021,
     'roi_white_sigma': [1e-5, 1e-4, 1e-3],
     'roi_channel_gain_sigma': 1e-4,
     'mirror_truth_deg': [0.0011, -0.0007],
     'roi_truth_gap_um': 100.173}

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def complex_fiber(theta_deg, shift_m=(0.,0.), Rm=1.0, Rr=1.0):
    """Complex 20 MHz beat envelope from overlap of two Gaussian fields.

    Assumed fiber mode is Gaussian; three sites form an equilateral triangle.
    Only differential spatial phases are used, so common piston cancels.
    """
    lam=C['wavelength_m']; k=2*np.pi/lam
    radius=C['fiber_radius_m']; w=C['beam_radius_m']; wf=C['fiber_mode_radius_m']
    ang=np.arange(3)*2*np.pi/3
    centers=np.stack((radius*np.cos(ang),radius*np.sin(ang)),axis=1)
    q=np.linspace(-3*wf,3*wf,31)
    qx,qy=np.meshgrid(q,q,indexing='xy')
    th=np.deg2rad(theta_deg)
    out=[]
    for xc,yc in centers:
        x=xc+qx; y=yc+qy
        er=np.exp(-(x*x+y*y)/w**2)*np.exp(1j*k*(x*x+y*y)/(2*Rr))
        xm=x-shift_m[0]; ym=y-shift_m[1]
        em=np.exp(-(xm*xm+ym*ym)/w**2)*np.exp(1j*k*((xm*xm+ym*ym)/(2*Rm)+2*(th[0]*x+th[1]*y)))
        mode=np.exp(-(qx*qx+qy*qy)/wf**2)
        out.append(np.sum(mode*em*np.conj(er)))
    return np.asarray(out),centers

def dws_model():
    truth=np.array(C['mirror_truth_deg'])
    h0,centers=complex_fiber([0.,0.])
    phase0=np.angle(h0)
    step=1e-5
    K=np.empty((3,2))
    for j in range(2):
        a=np.zeros(2);a[j]=step
        hp,_=complex_fiber(a); hm,_=complex_fiber(-a)
        K[:,j]=np.angle(hp*np.conj(hm))/(2*step) # radians/degree
    # Unknown common heterodyne phase: project out piston before inversion.
    P=np.eye(3)-np.ones((3,3))/3
    A=np.linalg.pinv(P@K)@P
    ht,_=complex_fiber(truth)
    measured=np.angle(ht*np.conj(h0))
    nominal=A@measured
    # Assumed curvature and 50 um lateral mismatch at measurement state.
    hd,_=complex_fiber(truth,shift_m=(50e-6,0.),Rm=0.8,Rr=1.0)
    hdz,_=complex_fiber([0.,0.],shift_m=(50e-6,0.),Rm=0.8,Rr=1.0)
    # Rezeroing at the perturbed state leaves only gain/nonlinearity changes.
    rezero=A@np.angle(hd*np.conj(hdz))
    # Keeping the old zero includes offset drift.
    stale_zero=A@np.angle(hd*np.conj(h0))
    h=6.62607015e-34; clight=299792458.0
    N=C['quantum_efficiency']*C['detector_power_W_per_fiber']*C['integration_s']/(h*clight/C['wavelength_m'])
    sigma_phi=np.sqrt(2/N)/C['visibility'] # small-visibility Poisson approximation
    sigma_deg=np.sqrt(np.diag(A@A.T))*sigma_phi
    rng=np.random.default_rng(C['seed'])
    trials=nominal+rng.normal(0,sigma_phi,(C['n_trials'],3))@A.T
    sd=np.std(trials,axis=0,ddof=1)
    return {'fiber_positions_mm':(centers*1e3).tolist(),
            'baseline_mm':float(np.linalg.norm(centers[0]-centers[1])*1e3),
            'K_rad_per_degree':K.tolist(), 'photon_count_each_1s':N,
            'phase_sigma_rad_each_1s':sigma_phi,
            'nominal_angle_deg':nominal.tolist(),
            'nominal_bias_nrad':((nominal-truth)*np.pi/180*1e9).tolist(),
            'shot_sigma_nrad_analytic':(sigma_deg*np.pi/180*1e9).tolist(),
            'shot_sigma_nrad_mc':(sd*np.pi/180*1e9).tolist(),
            'changed_curvature_and_shift_rezero_bias_nrad':((rezero-truth)*np.pi/180*1e9).tolist(),
            'changed_curvature_and_shift_stale_zero_bias_nrad':((stale_zero-truth)*np.pi/180*1e9).tolist()}

def roi_model():
    obs_path=ROOT/'work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/observations.npz'
    fit_path=ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/joint_spectra.npz'
    manifest=json.loads((ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/manifest.json').read_text(encoding='utf-8'))
    summary=json.loads((ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/summary.json').read_text(encoding='utf-8'))
    with np.load(obs_path,allow_pickle=False) as z: y=z['spectra']; axis=z['wavelength_nm']
    with np.load(fit_path,allow_pickle=False) as z: pred_saved=z['predicted']; axis_saved=z['wavelength_nm']
    if sha(obs_path)!=manifest['observation_sha256']: raise RuntimeError('Original observation hash differs from frozen manifest')
    if y.shape!=(5,20001) or not np.array_equal(axis,axis_saved): raise RuntimeError('Original ROI contract failed')
    u=np.asarray(summary['joint']['parameters'],dtype=float)
    b=SpatialBackend(manifest['configuration'],backend='numpy-diagnostic')
    if not np.array_equal(axis,b.axis): raise RuntimeError('Backend spectral axis changed')
    pred=b.host(b.proxy_device(u))
    if np.max(np.abs(pred-pred_saved))>1e-9: raise RuntimeError('Frozen ROI proxy closure failed')
    # Differentiation in physical units; using scaled columns avoids severe conditioning.
    scales=np.array([0.001,0.001,0.001]) # um, deg, deg
    steps=np.array([1e-4,1e-5,1e-5]) # um, deg, deg
    J=np.column_stack([((b.host(b.proxy_device(u+np.eye(3)[j]*steps[j]))-
                        b.host(b.proxy_device(u-np.eye(3)[j]*steps[j])))/(2*steps[j])*scales[j]).ravel()
                       for j in range(3)])
    Q,R=np.linalg.qr(J,mode='reduced')
    if np.linalg.cond(R)>1e9: raise RuntimeError('ROI local Jacobian poorly conditioned')
    B=np.linalg.solve(R,Q.T) # scaled-parameter response to spectral perturbations
    truth=np.array([C['roi_truth_gap_um'],*C['mirror_truth_deg']])
    rng=np.random.default_rng(C['seed']+1)
    out=[]
    for sigma in C['roi_white_sigma']:
        # Local linear propagation, independent white spectral noise. No full optimizer rerun.
        noise=rng.normal(0,sigma,(C['n_trials'],3))@np.linalg.inv(R).T
        samples=u+noise*scales
        out.append({'white_sigma_normalized':sigma,
                    'angle_bias_nrad':((u[1:]-truth[1:])*np.pi/180*1e9).tolist(),
                    'angle_sigma_nrad_analytic':(np.sqrt(np.diag(np.linalg.inv(R.T@R)))[1:]*sigma*scales[1:]*np.pi/180*1e9).tolist(),
                    'angle_sigma_nrad_mc':(np.std(samples[:,1:],axis=0,ddof=1)*np.pi/180*1e9).tolist()})
    gain=C['roi_channel_gain_sigma']
    gains=np.zeros((5,20001))
    gain_effect=[]
    for i in range(5):
        gains[:]=0; gains[i]=gain*y[i]
        shift=(B@gains.ravel())*scales
        gain_effect.append((shift[1:]*np.pi/180*1e9).tolist())
    return {'observation_sha256':sha(obs_path),'fitted_parameters':u.tolist(),
            'spectral_points_per_roi':len(axis),'finite_difference_steps_um_deg':steps.tolist(),
            'jacobian_condition_scaled':float(np.linalg.cond(R)),
            'fit_proxy_max_abs_closure':float(np.max(np.abs(pred-pred_saved))),
            'white_noise_scenarios':out,
            'one_channel_gain_1e_minus4_angle_shift_nrad':gain_effect}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if args.output.exists() and any(args.output.iterdir()): raise SystemExit('Preserve prior result: choose a fresh output directory')
    args.output.mkdir(parents=True,exist_ok=True)
    result={'scope':'conditional simulation, not experimental accuracy',
            'configuration':C,'dws':dws_model(),'roi':roi_model(),
            'source_sha256':sha(Path(__file__)),
            'python':sys.version,'numpy':np.__version__}
    (args.output/'comparison.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'output':str(args.output),'dws':result['dws'],'roi':result['roi']},indent=2))
if __name__=='__main__': main()
