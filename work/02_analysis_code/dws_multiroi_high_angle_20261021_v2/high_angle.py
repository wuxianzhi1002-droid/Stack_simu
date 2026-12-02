"""Conditional 0.1-degree comparison using original TMM ROI proxy and 3-fiber DWS.

The ROI high-angle proxy is unqualified; no full spatial forward or blind global
inverse is claimed. DWS can be tracked by continuous phase unwrap, whereas a
single wrapped frame is ambiguous. Do not overwrite existing output.
"""
from __future__ import annotations
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from scipy.special import j1

ROOT=Path(__file__).resolve().parents[3]
OLD=ROOT/'work/02_analysis_code/dws_multiroi_comparison_20261021_v1'
sys.path.insert(0,str(OLD))
import compare as old

C={
 'beam_diameter_mm':1.8, 'beam_radius_m':0.9e-3,
 'fiber_mode_radius_m':50e-6, 'receiver_model':'single_mode_gaussian_weight',
 'fiber_position_model':'centroids of three equal 120-degree sectors of a Gaussian intensity disk',
 'fiber_radius_scale':[0.75,1.0,1.25],
 'truth_gap_um':100.173,'truth_angles_deg':[0.1,-0.07],
 'dws_wavelength_m':632.9915e-9,
 'dws_power_W_each':10e-9,'visibility_at_zero':0.5,
 'quantum_efficiency':0.8,'integration_s':1.,
 'roi_white_sigma':[1e-5,1e-4,1e-3],
 'seed':20261021,
 'track_step_deg':0.0005,
 'beam_walk_lever_m':[0.,0.05,0.1],
 'reference_curvature_m':1.0,'measurement_curvature_m':1.0
}
DEG_TO_NRAD=np.pi/180*1e9

def hashfile(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def nominal_radius():
    w=C['beam_radius_m']
    return w*np.sqrt(np.pi)/(2*np.sqrt(2))*np.sin(np.pi/3)/(np.pi/3)

def fiber_field(theta_deg,radius,shift_m=(0.,0.)):
    """Complex beat envelope: two Gaussian fields sampled by finite fiber modes."""
    w=C['beam_radius_m'];wf=C['fiber_mode_radius_m'];k=2*np.pi/C['dws_wavelength_m']
    angles=np.arange(3)*2*np.pi/3
    centers=np.stack((radius*np.cos(angles),radius*np.sin(angles)),axis=1)
    grid=np.linspace(-3*wf,3*wf,31);qx,qy=np.meshgrid(grid,grid)
    theta=np.deg2rad(theta_deg); beat=[]
    for xc,yc in centers:
        x=xc+qx;y=yc+qy
        xr=x-shift_m[0];yr=y-shift_m[1]
        er=np.exp(-(x*x+y*y)/w**2)
        em=np.exp(-(xr*xr+yr*yr)/w**2)*np.exp(1j*2*k*(theta[0]*x+theta[1]*y))
        Rm=C['measurement_curvature_m'];Rr=C['reference_curvature_m']
        curvature=np.exp(1j*k*((xr*xr+yr*yr)/(2*Rm)-(x*x+y*y)/(2*Rr)))
        mode=np.exp(-(qx*qx+qy*qy)/wf**2)
        beat.append(np.sum(mode*em*np.conj(er)*curvature))
    return np.array(beat),centers

def dws_case(radius):
    truth=np.array(C['truth_angles_deg']);zero=np.zeros(2)
    h0,pos=fiber_field(zero,radius)
    P=np.eye(3)-np.ones((3,3))/3
    step=1e-5;K=np.zeros((3,2))
    for j in range(2):
        a=zero.copy();a[j]=step
        p,_=fiber_field(a,radius);m,_=fiber_field(-a,radius)
        K[:,j]=np.angle(p*np.conj(m))/(2*step)
    A=np.linalg.pinv(P@K)@P
    # Continuous calibrated path from zero to high angle; track all 3 channels.
    fractions=np.linspace(0,1,int(np.ceil(np.max(abs(truth))/C['track_step_deg']))+1)
    traces=np.array([fiber_field(f*truth,radius)[0] for f in fractions])
    unwrapped=np.unwrap(np.angle(traces),axis=0)
    continuous=A@(unwrapped[-1]-unwrapped[0])
    wrapped=A@np.angle(traces[-1]*np.conj(traces[0]))
    # Rezero at high-angle center, then scan locally around both axes.
    high=traces[-1]
    local=[]
    for axis in (0,1):
        for offset in [-.005,-.001,0,.001,.005]:
            u=truth.copy();u[axis]+=offset
            hu,_=fiber_field(u,radius)
            delta=A@np.angle(hu*np.conj(high))
            local.append({'axis':axis,'offset_deg':offset,
                          'error_nrad':((truth+delta-u)*DEG_TO_NRAD).tolist()})
    gain=np.abs(high)/np.abs(h0)
    N=C['quantum_efficiency']*C['dws_power_W_each']*C['integration_s']/(6.62607015e-34*299792458/C['dws_wavelength_m'])
    # Visibility loss approximated by the relative coherent beat envelope.
    phase_sigma=np.sqrt(2/N)/(C['visibility_at_zero']*np.maximum(gain,1e-12))
    angle_cov=A@np.diag(phase_sigma**2)@A.T
    walk=[]
    for lever in C['beam_walk_lever_m']:
        # Lever is an explicit optical transport assumption, not the 100 mm dead path.
        shift=(2*lever*np.tan(np.deg2rad(truth[0])),2*lever*np.tan(np.deg2rad(truth[1])))
        hw,_=fiber_field(truth,radius,shift)
        # Unwrapped continuation should use the whole angle+walk path.
        seq=np.array([fiber_field(f*truth,radius,(f*shift[0],f*shift[1]))[0] for f in fractions])
        phase=np.unwrap(np.angle(seq),axis=0)
        estimate=A@(phase[-1]-phase[0])
        walk.append({'lever_m':lever,'shift_um':(np.array(shift)*1e6).tolist(),
                     'tracked_error_nrad':((estimate-truth)*DEG_TO_NRAD).tolist(),
                     'relative_beat_amplitude':(np.abs(hw)/np.abs(h0)).tolist(),
                     'curvature_m':[C['measurement_curvature_m'],C['reference_curvature_m']]})
    return {'fiber_radius_mm':radius*1e3,'fiber_coordinates_mm':(pos*1e3).tolist(),
            'pair_baseline_mm':np.linalg.norm(pos[0]-pos[1])*1e3,
            'unambiguous_half_range_deg':C['dws_wavelength_m']/(4*np.linalg.norm(pos[0]-pos[1]))*180/np.pi,
            'phase_turns_pair_approx':2*np.linalg.norm(pos[0]-pos[1])*np.deg2rad(truth[0])/C['dws_wavelength_m'],
            'wrapped_single_frame_deg':wrapped.tolist(),
            'tracked_from_zero_deg':continuous.tolist(),
            'tracked_error_nrad':((continuous-truth)*DEG_TO_NRAD).tolist(),
            'beat_amplitude_ratio_at_truth':gain.tolist(),
            'shot_noise_nrad_at_truth':(np.sqrt(np.diag(angle_cov))*DEG_TO_NRAD).tolist(),
            'local_rezero_scan':local,'walk_scenarios':walk}

def roi_case():
    # Reuse hash-verified original CPU/TMM implementation; no original edits.
    manifest=json.loads((ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/manifest.json').read_text(encoding='utf-8'))
    backend=old.SpatialBackend(manifest['configuration'],backend='numpy-diagnostic')
    u=np.array([C['truth_gap_um'],*C['truth_angles_deg']])
    p=backend.host(backend.proxy_device(u))
    if p.shape!=(5,20001) or not np.all(np.isfinite(p)): raise RuntimeError('ROI spectral output contract failed')
    scale=np.array([.001,.001,.001]);steps=np.array([1e-4,1e-5,1e-5])
    J=np.column_stack([((backend.host(backend.proxy_device(u+np.eye(3)[j]*steps[j]))-
                        backend.host(backend.proxy_device(u-np.eye(3)[j]*steps[j])))/(2*steps[j])*scale[j]).ravel()
                       for j in range(3)])
    Q,R=np.linalg.qr(J,mode='reduced')
    if np.linalg.cond(R)>1e10: raise RuntimeError('High-angle ROI local Jacobian ill-conditioned')
    sigmas=[]
    cov=np.linalg.inv(R.T@R)
    for noise in C['roi_white_sigma']:
        sigmas.append({'spectral_white_sigma':noise,
                       'angle_sigma_nrad':(np.sqrt(np.diag(cov))[1:]*noise*scale[1:]*DEG_TO_NRAD).tolist()})
    # Search nearby x-angle with y,L fixed; this is profile exploration, not blind inversion.
    grid=np.linspace(.08,.12,81)
    mse=np.array([np.mean((backend.host(backend.proxy_device([u[0],x,u[2]]))-p)**2) for x in grid])
    minima=[{'x_deg':float(grid[i]),'mse':float(mse[i])} for i in range(1,len(grid)-1) if mse[i]<=mse[i-1] and mse[i]<=mse[i+1]]
    return {'truth_parameters':u.tolist(),'wavelength_nm':[200,600],'points_per_roi':20001,
            'spectrum_min_max':[float(np.min(p)),float(np.max(p))],
            'jacobian_condition_scaled':float(np.linalg.cond(R)),
            'local_noise_scenarios':sigmas,'x_profile_local_minima':minima,
            'x_profile_best_deg':float(grid[np.argmin(mse)]),
            'model':'frozen TMM-only ROI proxy extrapolated beyond original +/-0.005 deg bound; unqualified at 0.1 deg'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists(): raise SystemExit('Preserve prior output')
    args.output.mkdir(parents=True)
    radius=nominal_radius()
    result={'config':C,'nominal_fiber_radius_mm':radius*1e3,
            'dws':[dws_case(radius*f) for f in C['fiber_radius_scale']],
            'roi':roi_case(),'runner_sha256':hashfile(__file__),
            'frozen_manifest_sha256':hashfile(ROOT/'work/04_results_and_datasets/tmm_only_1688228/gpu/manifest.json'),
            'scope':'conditional high-angle comparison; no exact-spatial ROI qualification or experimental accuracy'}
    (args.output/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'output':str(args.output),'radius_mm':result['nominal_fiber_radius_mm'],
                      'dws_nominal':result['dws'][1],'roi':result['roi']},indent=2))
if __name__=='__main__':main()
