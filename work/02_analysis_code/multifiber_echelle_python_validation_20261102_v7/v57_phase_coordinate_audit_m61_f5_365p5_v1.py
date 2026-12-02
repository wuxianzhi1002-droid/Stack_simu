from __future__ import annotations
import importlib.util, json, hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
def load(name,file):
 s=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py')
tabpath=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json'
D=json.loads(tabpath.read_text(encoding='utf-8')); src=next(x for x in D['nodes'] if int(x['fiber'])==5 and int(x['node'])==21)
origin=np.array([src['field_x_mm'],src['field_y_mm'],0.]); lam_nm=365.5; order=61
tr=w.trace_path(origin,[0,0,1],lam_nm/1000,order); det=w.SURF['Fixed_8192_detector']
chief=w.chief_detector(origin,lam_nm/1000,order); q0=det['P']+np.r_[chief['xy'],0.]@det['R'].T
p0=np.asarray(tr['hits'][-1]['p']); d0=np.asarray(tr['direction']); z=float((q0-p0)@d0)
ex=det['R'][:,0]-(det['R'][:,0]@d0)*d0; ex/=np.linalg.norm(ex); ey=np.cross(d0,ex)
q0_tangent=np.array([(q0-p0)@ex,(q0-p0)@ey]);
# Order-local detector dispersion and FFT image coordinate scale.
lo=w.chief_detector(origin,(lam_nm-.005)/1000,order)['xy']; hi=w.chief_detector(origin,(lam_nm+.005)/1000,order)['xy']; disp=(hi-lo)/.01; dispnorm=float(np.linalg.norm(disp)); dhat=disp/dispnorm
lam_mm=lam_nm*1e-6; dx=.0375; nfft=8192; image_step_mm=lam_mm*z/(nfft*dx)
# Compute OPD W = OPL + |q0-P| and its polynomial gradient in p0-anchored tangent coordinates.
pupil=w.pupil_data(origin,lam_nm,order,128,64); P=pupil['points']; W=pupil['opls']+np.linalg.norm(q0[None,:]-P,axis=1); W-=np.average(W,weights=pupil['weights'])
coord=np.column_stack(((P-p0)@ex,(P-p0)@ey)); scale=float(np.max(np.linalg.norm(coord,axis=1))); u=coord[:,0]/scale; v=coord[:,1]/scale
terms=[(i,j) for total in range(9) for i in range(total,-1,-1) for j in [total-i]]; M=np.column_stack([u**i*v**j for i,j in terms]); coef=np.linalg.lstsq(M,W,rcond=None)[0]
idxx=terms.index((1,0)); idxy=terms.index((0,1)); grad=np.array([coef[idxx],coef[idxy]])/scale # dimensionless mm OPD/mm pupil
pred=z*grad # mm image displacement in ex/ey coordinates
# Project predicted shift onto physical detector's local axes and dispersion coordinate.
pred3=pred[0]*ex+pred[1]*ey; pred_det=det['R'][:,:2].T@pred3; pred_disp_um=float(pred3@((dhat[0]*det['R'][:,0]+dhat[1]*det['R'][:,1]))*1000)
# The DFT convention is exp(-i 2pi f.x), so exp(+i2pi W/lambda) peaks at f=grad(W)/lambda.
res={
 'task':'v57 f5/m61/node21 phase-to-image coordinate audit',
 'q0_detector_plane_point_mm':q0.tolist(),'p0_camera_oap_exit_mm':p0.tolist(),'d0_unit':d0.tolist(),
 'q0_minus_p0_axial_mm':z,'q0_minus_p0_transverse_xy_mm':q0_tangent.tolist(),
 'detector_axes_projected_on_pupil_basis':{'ex':ex.tolist(),'ey':ey.tolist()},
 'chief_detector_xy_mm':chief['xy'].tolist(),'dispersion_local_mm_per_nm':disp.tolist(),'dispersion_norm_um_per_nm':dispnorm,
 'fft_mapping_formula':'x_image_mm=lambda_mm*z_mm*fftfreq(N,d=dx_mm); x_image_microns=1000*x_image_mm',
 'fft_dx_mm':dx,'fft_n':nfft,'fft_image_step_um':image_step_mm*1000,
 'opd_definition':'W = OPL_to_pupil + distance(pupil_point,q0); remove weighted piston only',
 'dft_sign':'F=fft2(field), exp(-i2pi f.x); for field phase exp(+i2pi W/lambda), linear OPD gradient predicts image shift +z*grad(W)',
 'fitted_center_linear_opd_gradient_mm_per_mm':grad.tolist(),
 'predicted_peak_shift_ex_ey_um':(pred*1000).tolist(),
 'predicted_peak_shift_dispersion_um':pred_disp_um,
 'existing_peak_offsets_um':{'FFT':459.0,'RS':439.0},
 'existing_peak_minus_tilt_prediction_um':{'FFT':459.0-pred_disp_um,'RS':439.0-pred_disp_um},
 'linear_control_v3':{'expected_shift_um':500.0,'FFT_RS_correlation':0.999970,'FFT_peak_error_um':'see control output; same sign and scale verified'},
 'ray_count':int(len(W)),'pupil_grid':[128,64],
 'source_table_sha256':hashlib.sha256(tabpath.read_bytes()).hexdigest().upper(),
 'wavefront_script_sha256':hashlib.sha256((HERE/'wavefront_huygens_pilot.py').read_bytes()).hexdigest().upper(),
}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/phase_coordinate_audit_m61_f5_365p5_v1';out.mkdir(parents=True,exist_ok=True)
p=out/'result.json';p.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps(res,indent=2));print('RESULT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest().upper())
