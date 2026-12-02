"""Low-CPU audits of v57 exit-pupil weights, OPL residual and RS kernel factors."""
from __future__ import annotations
import importlib.util,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('wavefront_pilot',HERE/'wavefront_huygens_pilot.py');w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
nd=next(q for q in w.g.load(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json')['nodes'] if q['fiber']==1 and q['node']==21)
origin=np.array([nd['field_x_mm'],nd['field_y_mm'],0.]);lam_nm=400.;lam_mm=lam_nm*1e-6;order=56
chief=w.chief_detector(origin,lam_nm/1000.,order)['xy'];det=w.SURF['Fixed_8192_detector'];Q=det['P']+np.array([chief[0],chief[1],0.])@det['R'].T
rows=[]
for nr,nphi in ((8,64),(16,32),(16,64),(16,128),(32,64)):
 d=w.pupil_data(origin,lam_nm,order,nr,nphi);P=d['points'];N=d['normals'];O=d['opls'];A=d['area'];wt=d['weights'];delta=Q[None,:]-P;r=np.linalg.norm(delta,axis=1);cos_signed=np.einsum('ij,ij->i',delta/r[:,None],N);cos=np.abs(cos_signed)
 opl_plus=O+r;opl_minus=O-r
 def stats(v):
  v=v-v.mean();return {'rms_mm':float(np.sqrt(np.mean(v*v))),'rms_waves':float(np.sqrt(np.mean(v*v))/lam_mm),'p95_abs_waves':float(np.percentile(np.abs(v),95)/lam_mm),'range_waves':float(np.ptp(v)/lam_mm)}
 rows.append({'grid':[nr,nphi],'N':len(P),'accepted_fraction':d['accepted_fraction'],'failures':d['fail'],'sum_uniform_direction_weights':float(wt.sum()),'Delaunay_surface_area_mm2':float(A.sum()),'area_percentiles_mm2':np.percentile(A,[0,10,50,90,100]).tolist(),'direction_weights_percentiles':np.percentile(wt,[0,50,100]).tolist(),'equal_power_surface_amplitude_sqrt_area_weight_percentiles':np.percentile(d['amp'],[0,10,50,90,100]).tolist(),'detector_distance_mm_percentiles':np.percentile(r,[0,10,50,90,100]).tolist(),'normal_cosine_signed_percentiles':np.percentile(cos_signed,[0,10,50,90,100]).tolist(),'abs_cosine_percentiles':np.percentile(cos,[0,10,50,90,100]).tolist(),'opl_plus_R_residual':stats(opl_plus),'opl_minus_R_residual':stats(opl_minus),'RS_amplitude_prefactor_cos_over_lambda_r':np.percentile(cos/(lam_mm*r),[0,10,50,90,100]).tolist(),'complex_field_magnitude_plus':float(abs(np.sum(d['amp']*cos*np.exp(2j*np.pi*opl_plus/lam_mm)/(lam_mm*r)))),'complex_field_magnitude_minus':float(abs(np.sum(d['amp']*cos*np.exp(2j*np.pi*opl_minus/lam_mm)/(lam_mm*r))))})
out={'test':'v57 real point-source output pupil; chief detector target; diagnostic only','wavelength_nm':lam_nm,'order':order,'fiber':1,'node':21,'source_xy_mm':origin.tolist(),'chief_detector_local_mm':chief.tolist(),'results':rows,'weighting_review':'current code uses sqrt(surface_node_area_mm2 * equal_input_direction_power) as Huygens surface-element amplitude; this is consistent only if the mapped source angular cells represent ray-bundle power and are mutually coherent for this single point source.'}
path=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/rs_integral_diagnostics_v57_400nm_f01_n21.json';path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
