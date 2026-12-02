from pathlib import Path
import json,hashlib,time
from collections import Counter
import numpy as np
B=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');EX=B/'route_C/executor';CP=EX/'checkpoints/fullband_camera_fold_v2';O=B/'review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=json.loads((CP/'run_summary_v1.json').read_text(encoding='utf-8'));assert s['status']=='COMPLETE' and s['conditions_complete']==1496
engine=EX/'route_c_engine_v15.py';eh=sha(engine);assert eh==s['engine_sha256'];files=sorted(CP.glob('m*_node*.json'));assert len(files)==1496
out={'task_id':s['task_id'],'scope':'Independent full saved C native population/hash/forward/CCD audit; no retracing and no PSF or continuous separation certificate','engine_sha256':eh,'run_summary_sha256':sha(CP/'run_summary_v1.json'),'conditions':[],'errors':[]};ref=None;t=time.time();orders=Counter();loss=Counter();maxunit=0.;maxw=0.;zero=[]
keys=['fiber_id','core_id','pupil_id','ray_id','source_position_input_design_mm','source_position_output_design_mm','source_direction_design','full_NA_input_weight','weight_after_OAP','weight_after_front_mask','position_design_mm','direction_design','weight_by_surface','alive_by_surface','condition_loss_reason','first_loss_surface_index','ccd_uv_mm','pixel_index','ccd_inside']
for j,ck in enumerate(files,1):
 c=json.loads(ck.read_text(encoding='utf-8'));p=Path(c['raw_file']);z=np.load(p);a={k:z[k] for k in keys};w=a['weight_by_surface'];fid=a['fiber_id'];live=w>0;checks={'raw_sha_ok':sha(p)==c['raw_sha256'],'engine_sha_ok':c['engine_sha256']==eh,'ray_count_ok':len(fid)==7680,'unique_ids_ok':len(np.unique(a['ray_id']))==7680,'cartesian_id_ok':np.array_equal(a['ray_id'],((fid.astype(np.int64)-1)*32+a['core_id'])*48+a['pupil_id']),'alive_ok':np.array_equal(live,a['alive_by_surface']),'nonnegative_ok':bool(np.all(w>=0)),'nonincrease_ok':bool(np.all(np.diff(w,axis=1)<=1e-12)),'input_weight_ok':np.array_equal(w[:,0],a['weight_after_front_mask'])}
 samekeys=keys[:10]
 if ref is None:ref={k:a[k].copy() for k in samekeys}
 checks['same_source_population_ok']=all(np.array_equal(ref[k],a[k]) for k in samekeys)
 progress=np.einsum('nkj,nkj->nk',a['position_design_mm'][:,1:]-a['position_design_mm'][:,:-1],a['direction_design'][:,:-1]);checks['retained_segments_forward_ok']=bool(np.all(progress[live[:,1:]&live[:,:-1]]>0))
 ue=float(np.max(np.abs(np.linalg.norm(a['direction_design'],axis=-1)[live]-1)));maxunit=max(maxunit,ue);checks['active_unit_direction_ok']=ue<1e-10
 st=a['first_loss_surface_index'];checks['terminal_zero_ok']=all(not np.any(w[st==k,k:]) for k in range(w.shape[1]));checks['loss_reason_complete_ok']=not np.any((w[:,-1]==0)&(a['condition_loss_reason']==''))
 uv=a['ccd_uv_mm'];fi=np.all(np.isfinite(uv),axis=1);pix=np.full((7680,2),-1,dtype=np.int32);pix[fi]=np.floor(uv[fi]/.0135+np.array([1792,5926])/2).astype(np.int32);ins=live[:,-1]&fi&(pix[:,0]>=0)&(pix[:,0]<1792)&(pix[:,1]>=0)&(pix[:,1]<5926);checks['pixel_index_ok']=np.array_equal(pix,a['pixel_index']);checks['ccd_inside_ok']=np.array_equal(ins,a['ccd_inside']);maxw=max(maxw,float(np.max(w)))
 if not all(checks.values()):out['errors'].append({'checkpoint':ck.name,'failed':[k for k,v in checks.items() if not v]})
 powers={str(f):float(w[(fid==f)&ins,-1].sum()) for f in range(1,6)};zero.extend({'order':c['order'],'wavelength_nm':c['wavelength_nm'],'fiber':f} for f in range(1,6) if powers[str(f)]==0);orders[c['order']]+=1;loss.update(Counter(map(str,a['condition_loss_reason'][w[:,-1]==0])))
 out['conditions'].append({'checkpoint':ck.name,'raw_file':str(p),'raw_sha256':c['raw_sha256'],'order':c['order'],'wavelength_nm':c['wavelength_nm'],'all_invariants_ok':all(checks.values()),'CCD_inside_weight_by_fiber':powers})
 if j%100==0:print(json.dumps({'event':'C_independent_audit','done':j,'total':len(files),'elapsed_s':time.time()-t,'errors':len(out['errors'])}),flush=True)
out.update({'formal_conditions':len(files),'native_ray_histories':len(files)*7680,'orders':dict(sorted(orders.items())),'max_active_direction_norm_error':maxunit,'max_per_ray_weight':maxw,'first_loss_reason_counts':dict(loss),'zero_CCD_fiber_conditions':zero,'all_saved_population_invariants_pass':not out['errors'],'elapsed_s':time.time()-t,'not_proven':['Continuous full-field envelope minimum clearance','Wavefront/diffraction PSF and detector integrated ILS','Sampling convergence','Actual UV coatings/grating orders/QE/fiber guiding FRD','Physical blank/housing qualification']})
(O/'route_C_full_population_independent_audit_20261116_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'all_invariants_pass':not out['errors'],'conditions':len(files),'histories':len(files)*7680,'zero_CCD_fiber_conditions':len(zero),'max_unit_direction_error':maxunit,'elapsed_s':out['elapsed_s']},indent=2),flush=True)
