import sys,csv,json,math,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import run_m1_native_v1 as K
ROOT=K.ROOT;b,fi,ctx=K.load();P,Dp,mat,F,ints,faces,cam,D=ctx
acc=float(b['source_power']['entrance_acceptance_factor_estimate']);S0=float(b['source_power']['S0_per_full_fiber_W_per_nm'])
names=['Input plane (not an optic)','Echelle','Prism entrance','Prism exit','OAP','Fixed CCD'];

def readcsv(name):return list(csv.DictReader(open(HERE/name,encoding='utf-8-sig')))
def writecsv(name,rows):
 with open(HERE/name,'w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def local_geom():
 H=np.asarray(F['H']);gb=H@np.asarray(F['R']);g=[(np.zeros(3),[1.,0,0],[0.,1,0],'rect',np.inf,np.inf),(np.zeros(3),gb[:,0],gb[:,1],'rect',25.,20.)]
 for h,c,e in faces:
  u,v,_,_=K.CM.upstream.face_frame(K.unit(h),F['main'],F['H']);g.append((np.asarray(c),u,v,'rect',25.,20.))
 g.extend([(np.asarray(cam['vertex_design_mm']),K.unit(cam['ex']),K.unit(cam['ey']),'off',float(cam['offset_mm']),34.),(np.asarray(D['center_design_mm']),K.unit(D['main_axis_design']),K.unit(D['cross_axis_design']),'rect',D['pixels'][0]*D['pixel_um']/2000,D['pixels'][1]*D['pixel_um']/2000)])
 return g
g=local_geom()
def bounds_all(q,k):
 lo=q.min(0);hi=q.max(0);typ=g[k][3];A,B=g[k][4:]
 if typ=='off':r=np.hypot(q[:,0]-A,q[:,1]);W=Hh=2*r.max();mu=B-r.max();mv=np.nan;span=hi-lo
 else:W=2*max(abs(lo[0]),abs(hi[0]));Hh=2*max(abs(lo[1]),abs(hi[1]));mu=A-max(abs(lo[0]),abs(hi[0]));mv=B-max(abs(lo[1]),abs(hi[1]));span=hi-lo
 return lo,hi,span,W,Hh,mu,mv
# All-fiber union from per-fiber coarse rows.
rows=[]
for model,file,mode in [('M0.1','results_footprints_M0p1_v4.csv','M0.1'),('M1 formal','results_footprints_M1_v4.csv','M1_formal'),('M1 virtual','results_footprints_M1_v4.csv','M1_virtual')]:
 data=[r for r in readcsv(file) if int(r['surface_index'])>0 and r.get('model',r.get('mode'))==mode]
 for k,nm in enumerate(names[1:],start=1):
  rr=[r for r in data if int(r['surface_index'])==k]
  if not rr:continue
  if g[k][3]=='off':
   W=max(float(r['fixed_center_width_required_mm']) for r in rr);Hh=W;u0=u1=v0=v1=np.nan
  else:
   u0=min(float(r['u_min_mm']) for r in rr);u1=max(float(r['u_max_mm']) for r in rr);v0=min(float(r['v_min_mm']) for r in rr);v1=max(float(r['v_max_mm']) for r in rr);W=2*max(abs(u0),abs(u1));Hh=2*max(abs(v0),abs(v1))
  A,B=g[k][4:];clearW=(2*A if g[k][3]=='rect' else 2*B);clearH=2*B if g[k][3]=='rect' else np.nan
  rows.append({'surface':nm,'model':model,'aperture_center':'frozen center/pose; union all 5 fibers','clear_width_or_diameter_mm':clearW,'clear_height_mm':clearH,'required_width_or_diameter_mm':W,'required_height_mm':Hh,'width_or_radial_margin_mm':clearW/2-W/2,'height_margin_mm':clearH/2-Hh/2 if np.isfinite(clearH) else np.nan,'observed_union_u_min_mm':u0,'observed_union_u_max_mm':u1,'observed_union_v_min_mm':v0,'observed_union_v_max_mm':v1,'evidence':'17-node/order finite sample; not a continuous-field bound'})
# All-order marginal boundary guard union; only zero-power edge marginal scans.
guard_rows=[]
for m in range(44,132):
 a=np.load(HERE/'raw'/f'M1_m{m:03d}_boundary_guard_v1.npz');p=a['position_design_mm'];inten=a['trace_intensity'];fid=a['fiber_id']
 for k,nm in enumerate(names[1:],start=1):
  c,u,v,typ,A,B=g[k];d=p[:,:,:,k,:]-c;q=np.stack((d@u,d@v),axis=-1);prev=np.ones(inten.shape[:3],bool) if k==0 else inten[:,:,:,k-1]>0
  for mode,gn in enumerate(['core_edge_with_center_pupil','pupil_edge_with_center_core']):
   mask=prev[:,mode,:]&np.isfinite(q[:,mode]).all(-1);z=q[:,mode][mask]
   if not len(z):continue
   lo,hi,span,W,Hh,mu,mv=bounds_all(z,k)
   guard_rows.append({'order':m,'surface':nm,'guard_kind':gn,'union_fibers':'1-5','samples':len(z),'u_min_mm':lo[0],'u_max_mm':hi[0],'v_min_mm':lo[1],'v_max_mm':hi[1],'required_width_or_diameter_mm':W,'required_height_mm':Hh,'margin_width_or_radial_mm':mu,'margin_height_mm':mv,'power_weight':'zero'})
writecsv('results_boundary_guard_union_v2.csv',guard_rows)
# Local 96x96 plus full joint boundary union, per selected condition and model.
local_rows=[]
for path in sorted((HERE/'raw').glob('M1_local96_*_v1.npz')):
 a=np.load(path);cond=json.loads(str(a['condition_json']));mode='virtual' if 'virtual' in path.name else 'formal'
 for pop,pk,wk in [('96x96_interior','interior_position_design_mm','interior_trace_intensity'),('joint_96x96_edge_boundary_zero_power','joint_boundary_position_design_mm','joint_boundary_trace_intensity')]:
  p=a[pk];inten=a[wk]
  for k,nm in enumerate(names[1:],start=1):
   live=np.ones(len(inten),bool) if k==0 else inten[:,k-1]>0;d=p[:,k,:]-g[k][0];q=np.stack((d@g[k][1],d@g[k][2]),axis=-1);q=q[live&np.isfinite(q).all(-1)]
   if not len(q):continue
   lo,hi,span,W,Hh,mu,mv=bounds_all(q,k);A,B=g[k][4:];cw=2*A if g[k][3]=='rect' else 2*B;ch=2*B if g[k][3]=='rect' else np.nan
   local_rows.append({'case':cond['tag'],'order':cond['order'],'lambda_nm':cond['actual_lambda_nm'],'mode':mode,'population':pop,'surface':nm,'union_fibers':'1-5','incoming_samples':len(q),'required_width_or_diameter_mm':W,'required_height_mm':Hh,'current_clear_width_or_diameter_mm':cw,'current_clear_height_mm':ch,'width_or_radial_margin_mm':mu,'height_margin_mm':mv,'u_min_mm':lo[0],'u_max_mm':hi[0],'v_min_mm':lo[1],'v_max_mm':hi[1],'interpretation':'finite sampled footprint support; not a converged minimum size'})
writecsv('results_local96_union_v2.csv',local_rows)
# Band-integrated ray-weight ledger. Each order gets wavelength trapezoids across its frozen interval.
power=readcsv('results_per_surface_power_v4.csv');stage_int=np.zeros((5,6));total_nm=0.;minratio=np.ones(5);minwitness=[None]*5;integrals={}
for m in range(44,132):
 sub=[r for r in power if int(r['order'])==m];wl=np.array(sorted(set(float(r['lambda_nm']) for r in sub)));lo,hi=K.order_bounds(ctx,m);total_nm+=hi-lo
 for f in range(1,6):
  for k in range(6):
   rr=sorted((r for r in sub if int(r['fiber_id'])==f and int(r['surface_index'])==k),key=lambda r:int(r['lambda_index']));y=np.array([float(r['transmitted_conditional_weight']) for r in rr]);x=np.array([float(r['lambda_nm']) for r in rr]);stage_int[f-1,k]+=np.trapz(y,x)
  rr=sorted((r for r in sub if int(r['fiber_id'])==f and int(r['surface_index'])==5),key=lambda r:int(r['lambda_index']));
  for r in rr:
   val=float(r['transmitted_conditional_weight']);
   if val<minratio[f-1]:minratio[f-1]=val;minwitness[f-1]={'order':m,'lambda_nm':float(r['lambda_nm'])}
source_rows=[]
for f in range(1,6):
 for k,nm in enumerate(names):
  frac=stage_int[f-1,k]/400.;source_rows.append({'fiber_id':f,'surface_index':k,'surface':nm,'band_integrated_conditional_weight_nm':stage_int[f-1,k],'conditional_fraction_of_400nm_input':frac,'fraction_of_complete_NA_output_estimate':frac*float(b['source_power']['entrance_acceptance_factor_estimate']),'estimated_W_over_400nm':S0 if False else float(b['source_power']['S0_per_full_fiber_W_per_nm'])*stage_int[f-1,k]*float(b['source_power']['entrance_acceptance_factor_estimate'])})
writecsv('results_band_integrated_power_v1.csv',source_rows)
block=readcsv('results_ccd_blocking_v4.csv');early=sum(int(r['early_CCD_obstruction_rays']) for r in block);ret=sum(int(r['OAP_return_prism_rays']) for r in block)
summary={'task_id':b['task_id'],'baseline_sha256':fi['new_baseline']['sha256'],'M1_formal_ray_histories':88*17*7680,'M1_virtual_ray_histories':88*17*7680,'zero_weight_all_order_marginal_guard_ray_histories':88*17*2*480,'zero_weight_guard_extra_trace_for_label_arrays_ray_histories':88*6*480,'local96_ray_histories_including_interior_and_joint_boundary':5*2*2*5*96*96,'exact_wavelength_coarse_support_ray_histories':2*2*7680,'M44_formal_virtual_pilot_duplicate_histories':2*7680,'total_native_ray_histories_including_saved-attempt-recreation':88*17*7680*2+88*17*2*480+88*6*480+5*2*2*5*96*96+2*2*7680+2*7680,'wavelength_band_coverage_nm':total_nm,'source_weight_per_ray_formal':1/1536,'per_fiber_input_weight_sum_formal':1.0,'ideal_entrance_acceptance_factor_estimate':float(b['source_power']['entrance_acceptance_factor_estimate']),'fiber_band_integrated_CCD_conditional_fraction':[stage_int[i,5]/400 for i in range(5)],'fiber_band_integrated_CCD_fraction_of_complete_NA_output_estimate':[stage_int[i,5]/400*acc for i in range(5)],'min_sampled_CCD_conditional_weight_by_fiber':minratio.tolist(),'min_sampled_CCD_witness':minwitness,'integrated_stage_weights_nm':stage_int.tolist(),'early_CCD_intersections':early,'OAP_return_prism_intersections':ret,'residual_science_scope':'L1 native execution and finite-sample geometric footprint/power accounting; not continuous aperture proof, wavefront/PSF, detector-integrated resolution, or 0.04/0.02 nm validation'}
(HERE/'results_execution_summary_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
# Explicit model rebuild bundle, preserve source baseline by reference and include actual serialized m66 Optiland model.
optic=K.make_model(ctx,66,False);md=optic.to_dict();
(HERE/'models'/'optiland_native_model_m066_M1_v1.json').write_text(json.dumps(md,indent=2,default=lambda o:o.tolist() if isinstance(o,np.ndarray) else o.item() if isinstance(o,np.generic) else str(o)),encoding='utf-8')
rebuild={'task_id':b['task_id'],'frozen_baseline_path':'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/dispatch/baseline_M1_fixed_v1.json','frozen_baseline_sha256':fi['new_baseline']['sha256'],'serialized_example_order':66,'serialized_model_path':'work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/executor/models/optiland_native_model_m066_M1_v1.json','ray_builder':'run_m1_native_v1.py; order-specific grating model built from frozen face poses, camera, detector and M=1 source mapping','source_core_radius_mm':0.1,'fiber_centers_du_mm':[-1.6,-0.8,0,0.8,1.6],'core_disk_points':32,'pupil_disk_points':48,'per_ray_weight':1/1536,'fixed_elements':{'collimator_mm':300,'pupil_diameter_mm':25,'grating_aperture_mm':[50,40],'prism_faces_mm':[50,40],'OAP_clear_diameter_mm':68,'CCD_mm':[24.192,48.384]},'thread_limit':4,'virtual_model':'same geometric surfaces, pose, material and spaces, all finite physical apertures disabled; never contributes physical power'}
(HERE/'models'/'model_rebuild_config_M1_v1.json').write_text(json.dumps(rebuild,indent=2),encoding='utf-8')
print(json.dumps({'size_comparison_rows':len(rows),'guard_union_rows':len(guard_rows),'local96_union_rows':len(local_rows),'execution_summary':summary,'size_union':rows},indent=2,default=lambda x:float(x) if isinstance(x,np.generic) else x))