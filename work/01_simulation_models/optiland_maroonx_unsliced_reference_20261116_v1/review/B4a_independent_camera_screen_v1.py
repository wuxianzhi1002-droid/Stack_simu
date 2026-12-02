from pathlib import Path
import json,numpy as np,math
from scipy.spatial import ConvexHull
from scipy.optimize import minimize_scalar
T=Path(__file__).resolve().parents[1];CAT=json.loads((T/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))['rows'];G=json.loads((T/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));f=G['f_mm'];rows=[]
for arm in G['arms']:
 name=arm['name'];z=np.array(arm['nominal_axis_global']);x=np.array(arm['x_axis_global']);y=np.array(arm['y_axis_global']);C=np.array(arm['lens_center_mm']);xy_basis=np.column_stack([x,y]);images=[];rmax=0.;bundles=[];case_rows=[]
 for r in CAT:
  if r['arm']!=name or r['q']!=-1:continue
  with np.load(T/r['raw']) as d:
   valid=d['valid'][:,-1].astype(bool);p=d['positions'][:,-1];dr=d['directions'][:,-1];ctrl=d['is_geometry_control'].astype(bool);fib=d['fiber_id'];core=d['core_id'];den=dr@z;tt=((C-p)@z)/den;ok=valid&(tt>0)&(den>0);assert np.array_equal(ok,valid);Q=p+tt[:,None]*dr;pupil=(Q-C)@xy_basis;img=f*(dr[ok]@xy_basis)/den[ok,None];images.append(img);rmax=max(rmax,float(np.max(np.linalg.norm(pupil[ok],axis=1))));case_rows.append(dict(case_id=r['case_id'],min_lens_t_mm=float(tt[ok].min()),image_min_mm=img.min(0).tolist(),image_max_mm=img.max(0).tolist()))
   for k in range(1,6):
    for ct in [False,True]:
     for ci in np.unique(core[ok&(fib==k)&(ctrl==ct)]):
      mask=ok&(fib==k)&(ctrl==ct)&(core==ci);q=pupil[mask];diam=float(np.sqrt(np.max(np.sum((q[:,None,:]-q[None,:,:])**2,axis=2))));mean=q.mean(0);cov=(q-mean).T@(q-mean);_,V=np.linalg.eigh(cov);axes=np.ptp(q@V,axis=0);bundles.append(dict(case_id=r['case_id'],fiber=k,is_control=ct,core_id=int(ci),diameter_mm=diam,pca_axis_spans_mm=axes.tolist(),working_F=f/diam))
 image=np.vstack(images);hull=image[ConvexHull(image).vertices];W,H=np.array(arm['nominal_detector_pixels'])*G['pixel_um']/1000;angles=np.linspace(0,math.pi,7201)[:-1];c=np.cos(angles)[:,None];s=np.sin(angles)[:,None];spanx=np.ptp(c*hull[:,0]+s*hull[:,1],axis=1);spany=np.ptp(-s*hull[:,0]+c*hull[:,1],axis=1);scores=np.maximum(spanx/W,spany/H);i=int(np.argmin(scores));step=math.pi/7200
 def score(a):
  xx=math.cos(a)*hull[:,0]+math.sin(a)*hull[:,1];yy=-math.sin(a)*hull[:,0]+math.cos(a)*hull[:,1];return max(np.ptp(xx)/W,np.ptp(yy)/H)
 opt=minimize_scalar(score,bounds=(angles[i]-step,angles[i]+step),method='bounded',options={'xatol':1e-13});theta=float(opt.x);rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]]);out=image@rot;span=np.ptp(out,0);center=(out.min(0)+out.max(0))/2;worst=max(bundles,key=lambda r:r['diameter_mm']);fneeded=2*worst['diameter_mm'];budget=[]
 for nx in [4096,6144,8192]:
  for ny in [4096,6144,8192]:
   if np.all(span*(fneeded/f)<=np.array([nx,ny])*G['pixel_um']/1000+1e-9):budget.append([nx,ny])
 rows.append(dict(arm=name,pilot_case_count=len(case_rows),core_bundle_groups=len(bundles),nominal_f_mm=f,maximum_point_source_pupil_diameter_mm=worst['diameter_mm'],worst_bundle=worst,working_F_min=f/worst['diameter_mm'],pass_F2=f/worst['diameter_mm']>=2,minimum_f_for_F2_mm=fneeded,lens_clear_diameter_with_5pct_mm=2*rmax*1.05,f_over_union_clear=f/(2*rmax*1.05),fixed_CCD_roll_deg=math.degrees(theta),fixed_image_translation_to_center_mm=center.tolist(),image_span_mm=span.tolist(),CCD_mm=[float(W),float(H)],CCD_pixels=arm['nominal_detector_pixels'],nominal_CCD_fits=bool((span<=[W,H]).all()),span_at_minimum_F2_f_budget_mm=(span*fneeded/f).tolist(),grid_detector_options_at_min_f_budget=budget,cases=case_rows))
out=dict(task_id=G['task_id'],arms=rows,scope='Independent pilot-only native-output postprocessing, fixed nominal perfect angular camera. Working F from exact finite source-point pupil groups (science/control separate) at fixed lens plane; roll/translation once per arm. Focal alternatives are budgets, not new validated CCD or corrected optical model. No full-band/core/angle convergence or clearance/PSF qualification.')
(T/'review/B4a_independent_camera_screen_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps([dict(arm=r['arm'],working_F_min=r['working_F_min'],f_needed_mm=r['minimum_f_for_F2_mm'],lens_diameter_mm=r['lens_clear_diameter_with_5pct_mm'],span_mm=r['image_span_mm'],CCD_fits=r['nominal_CCD_fits'],span_at_f_needed_mm=r['span_at_minimum_F2_f_budget_mm']) for r in rows],ensure_ascii=False))
