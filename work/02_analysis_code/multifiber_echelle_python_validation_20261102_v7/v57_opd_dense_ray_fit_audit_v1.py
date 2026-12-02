from __future__ import annotations
import importlib.util,json,hashlib,math,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def load(name,file):
 sp=importlib.util.spec_from_file_location(name,HERE/file);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
w=load('wave','wavefront_huygens_pilot.py');TABLE=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json';tab=json.loads(TABLE.read_text(encoding='utf-8'));src=[x for x in tab['nodes'] if int(x['fiber'])==5];origin=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in src]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in src]),0.])
LAM=365.5;ORDER=61;NA=w.CFG['na'];fit_results=[]
def design(u,v,d):return np.column_stack([u**i*v**j for t in range(d+1) for i in range(t,-1,-1) for j in [t-i]])
for nr,nphi in ((128,64),(256,128)):
 t0=time.time();pupil=w.pupil_data(origin,LAM,ORDER,nr,nphi);rays,_=w.angle_rule(nr,nphi,NA);uv=rays[:,:2]/NA;loc=np.asarray(pupil['local']);P=np.asarray(pupil['points']);wt=np.asarray(pupil['weights']);center=w.chief_detector(origin,LAM/1000,ORDER);det=w.SURF['Fixed_8192_detector'];q0=det['P']+np.r_[center['xy'],0.]@det['R'].T
 W=np.asarray(pupil['opls'])+np.linalg.norm(q0[None,:]-P,axis=1);W-=np.average(W,weights=wt);keep=np.arange(len(uv))%5!=0;hold=~keep;fits=[];fitarrays={}
 for deg in (8,10,12):
  A=design(uv[:,0],uv[:,1],deg);coef=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0];pred=A[hold]@coef;res=(pred-W[hold])*1e6;phase=2*np.pi*res/LAM;phasor=np.abs(np.exp(1j*phase)-1)
  xyhat=A[hold]@np.linalg.lstsq(A[keep],loc[:,:2][keep],rcond=None)[0];xyerr=np.linalg.norm(xyhat-loc[hold,:2],axis=1)*1000.
  fits.append({'degree':deg,'nterms':A.shape[1],'holdout_rms_opd_nm':float(np.sqrt(np.mean(res**2))),'holdout_p95_abs_opd_nm':float(np.quantile(np.abs(res),.95)),'holdout_max_abs_opd_nm':float(np.max(np.abs(res))),'holdout_rms_phase_rad':float(np.sqrt(np.mean(phase**2))),'holdout_p95_abs_phase_rad':float(np.quantile(np.abs(phase),.95)),'holdout_max_complex_phasor_error':float(np.max(phasor)),'holdout_p95_complex_phasor_error':float(np.quantile(phasor,.95)),'holdout_xy_p95_um':float(np.quantile(xyerr,.95)),'holdout_xy_max_um':float(np.max(xyerr))})
  fitarrays[f'opd_resid_deg{deg}_nm']=res
  del A,coef,pred,res,phase,phasor,xyhat,xyerr
 out=ROOT/f'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/opd_dense_ray_fit_audit_v1/{nr}x{nphi}';out.mkdir(parents=True,exist_ok=True);npz=out/'rays_and_holdout.npz';np.savez_compressed(npz,uv=uv,local_um=loc[:,:2]*1000.,opd_nm=W*1e6,holdout_mask=hold,weights=wt,**fitarrays)
 row={'nr':nr,'nphi':nphi,'rays_traced':len(uv),'accepted_weight_fraction':float(wt.sum()),'source_center_mm':origin.tolist(),'wavelength_nm':LAM,'order':ORDER,'fit_train_rule':'indices modulo 5 are held out','fit_results':fits,'raw_npz':str(npz),'raw_npz_sha256':hashlib.sha256(npz.read_bytes()).hexdigest().upper(),'elapsed_s':time.time()-t0,'trace_failures':pupil['fail']};fit_results.append(row);print(json.dumps(row,ensure_ascii=False),flush=True)
summary={'identity':'v57 dense direct-ray sampling versus polynomial OPD complex-phase fit; diagnostic only','fiber':5,'wavelength_nm':LAM,'order':ORDER,'NA':NA,'source_center_mm':origin.tolist(),'v57_zmx_sha256':hashlib.sha256((ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx').read_bytes()).hexdigest().upper(),'source_table_sha256':hashlib.sha256(TABLE.read_bytes()).hexdigest().upper(),'wavefront_code_sha256':hashlib.sha256(Path(w.__file__).read_bytes()).hexdigest().upper(),'results':fit_results,'limits':['Held-out direct ray comparisons test the fitted OPD/map against the same independently traced grid; ray tracing model itself is not validated here.','No PSF/FWHM inference; source angular radiance/coherence and mechanical occlusion remain separate.']}
out=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/opd_dense_ray_fit_audit_v1';out.mkdir(parents=True,exist_ok=True);f=out/'summary.json';f.write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print('SUMMARY_SHA256',hashlib.sha256(f.read_bytes()).hexdigest().upper(),flush=True)
