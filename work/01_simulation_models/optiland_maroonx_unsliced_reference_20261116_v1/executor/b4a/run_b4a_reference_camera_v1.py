from __future__ import annotations
import json, math, hashlib, csv, time
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'
EX=TASK/'executor'; OUT=EX/'b4a'; RAW=EX/'b3b/raw'; RES=EX/'b3b/results'
for d in ('raw','results','logs','checkpoints','figures'): (OUT/d).mkdir(parents=True,exist_ok=True)
CAM=json.loads((TASK/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'))
CAT=json.loads((TASK/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'))
MASTER=json.loads((EX/'b3b/checkpoints/B3b_master_checkpoint_v1.json').read_text(encoding='utf-8'))
GEOM=json.loads((TASK/'dispatch/stage_B3_fixed_routing_candidate_v1.json').read_text(encoding='utf-8'))
PIX=float(CAM['pixel_um'])/1000.; F=float(CAM['f_mm'])
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(a):
 a=np.asarray(a,dtype=float); return a/np.linalg.norm(a)
def resolve_b3b(rel):
 s=str(rel).replace('\\','/')
 if s.startswith('work/'): return ROOT/s
 if s.startswith('executor/'): return EX/s[len('executor/'):]
 raise ValueError(rel)
def load_raw(path):
 z=np.load(path,allow_pickle=False); return {k:z[k] for k in z.files}
def frame_for(arm):
 a=next(x for x in CAM['arms'] if x['name']==arm)
 axis=unit(a['nominal_axis_global']);x0=np.array(a['x_axis_global'],float); x=unit(x0-np.dot(x0,axis)*axis); y=unit(np.cross(axis,x))
 # retain declared roll handedness; x cross y must point along camera axis
 if np.dot(np.cross(x,y),axis)<0:y=-y
 return a,axis,x,y
def trace_map(raw,camarm,lens_radius,roll_deg,shift_uv):
 p=np.asarray(raw['positions'][:,-1,:],float);d=np.asarray(raw['directions'][:,-1,:],float);alive=np.asarray(raw['valid'][:,-1],bool)
 lc=np.asarray(camarm['lens_center_mm'],float);ca=unit(camarm['nominal_axis_global']);cx=unit(np.asarray(camarm['x_axis_global'])-np.dot(camarm['x_axis_global'],ca)*ca);cy=unit(np.cross(ca,cx))
 den=d@ca;t=np.divide((lc-p)@ca,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);pl=p+t[:,None]*d
 lx=(pl-lc)@cx;ly=(pl-lc)@cy;r=np.hypot(lx,ly);front=alive&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(pl).all(axis=1);apok=r<=lens_radius+1e-10;lens_valid=front&apok
 du=d@cx;dv=d@cy;dw=den;xi=F*np.divide(du,dw,out=np.full(len(p),np.nan),where=lens_valid);yi=F*np.divide(dv,dw,out=np.full(len(p),np.nan),where=lens_valid)
 theta=math.radians(float(roll_deg));xdet=math.cos(theta)*cx+math.sin(theta)*cy;ydet=-math.sin(theta)*cx+math.cos(theta)*cy
 lens_center=np.asarray(camarm['lens_center_mm'],float);Dnom=lens_center+F*ca;Dcenter=Dnom+float(shift_uv[0])*xdet+float(shift_uv[1])*ydet
 Qccd=Dnom+xi[:,None]*cx+yi[:,None]*cy;uv=np.column_stack([(Qccd-Dcenter)@xdet,(Qccd-Dcenter)@ydet]);outdir=Qccd-pl;norm=np.linalg.norm(outdir,axis=1);outdir=np.divide(outdir,norm[:,None],out=np.full_like(outdir,np.nan),where=norm[:,None]>0)
 return {'lens_t_mm':t,'lens_hit_global_mm':pl,'lens_radius_mm':r,'lens_valid':lens_valid,'front_facing':den>1e-12,'lens_forward':t>0,'image_xy_mm':np.column_stack([xi,yi]),'ccd_uv_mm':uv,'ccd_point_global_mm':Qccd,'camera_out_direction':outdir,'input_exit_position':p,'input_exit_direction':d,'direction_cosines':np.column_stack([du,dv,dw]),'fixed_ccd_center_global_mm':Dcenter,'ccd_axis_global':ca}

def weighted_cov_diameter(points):
 p=np.asarray(points,float);p=p[np.isfinite(p).all(axis=1)]
 if len(p)<2:return [0.,0.,0.]
 # Use the two camera-axis pupil coordinates, not a 3-D hull that is nearly planar.
 # Focal coordinates are affine in direction cosines for a fixed camera.
 if p.shape[1]==3: p=p[:,:2]
 c=np.cov(p.T,bias=True);ev=np.maximum(np.linalg.eigvalsh(c),0)[::-1];axes=4*np.sqrt(ev)
 # Exact finite-sample Feret diameter via chunked pairwise distances (no convex hull conditioning).
 mx=0.
 for i in range(len(p)):
  ds=np.sum((p[i+1:]-p[i])**2,axis=1) if i+1<len(p) else np.empty(0)
  if ds.size:mx=max(mx,float(ds.max()))
 return [float(axes[0]),float(axes[1]),math.sqrt(mx)]

def core_key(r): return (int(r['fiber_id']),bool(r['is_geometry_control']),int(r['core_id']))
def read_catalog():
 rows=[]
 for r in CAT['rows']:
  rp=resolve_b3b(r['raw']); rows.append({**r,'path':rp})
 return rows
def main():
 t0=time.time(); arms={}; all_rows=[]; qrows=read_catalog(); mainrows=[]
 for x in MASTER['completed']:
  if int(x['q'])!=-1:continue
  p=resolve_b3b(x['raw_path']);mainrows.append((x,p))
 assert len(mainrows)==39
 for arm in ('blue','red'):
  ca,axis,xx,yy=frame_for(arm); ma=[(x,p) for x,p in mainrows if x['arm']==arm];assert ma
  # fixed-center main-lens footprint over all case/ray points; add 5% radius margin after union
  lenspts=[]; main_data=[]
  for meta,path in ma:
   z=load_raw(path); m=trace_map(z,ca,1e12,0.,[0.,0.]);ok=m['lens_valid']
   lenspts.append(m['lens_hit_global_mm'][ok]);main_data.append((meta,z,m,path))
  cloud=np.concatenate(lenspts);lc=np.asarray(ca['lens_center_mm'],float);rad=float(np.max(np.linalg.norm(cloud-lc,axis=1)));clear=2*rad*1.05
  arms[arm]={'camera':ca,'axis':axis,'x':xx,'y':yy,'lens_radius_sampled':rad,'lens_clear_diameter_with_5pct':clear,'lens_center':lc,'main_data':main_data}
 # Fixed global roll/translation independently screened from the full main-case envelope; no per-case adjustments.
 transforms={}
 for arm,a in arms.items():
  allxy=[]
  for meta,z,m,path in a['main_data']:
   u=m['image_xy_mm'][m['lens_valid']&(~z['is_geometry_control'].astype(bool))];allxy.append(u)
  pts=np.concatenate(allxy); lo=pts.min(axis=0);hi=pts.max(axis=0)
  # Parent independent pilot screen measured this one-time rigid CCD transform on the same 39 main cases.
  ref=json.loads((TASK/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8')); rr=next(x for x in ref['arms'] if x['arm']==arm)
  ang=float(rr['fixed_CCD_roll_deg']); shift=np.asarray(rr['fixed_image_translation_to_center_mm'],float)
  rad=math.radians(ang);R2=np.array([[math.cos(rad),-math.sin(rad)],[math.sin(rad),math.cos(rad)]])
  pr=pts@R2.T;lo=pr.min(axis=0);hi=pr.max(axis=0)
  transforms[arm]={'roll_deg':ang,'translation_uv_mm':shift.tolist(),'translation_global_mm':(shift[0]*a['x']+shift[1]*a['y']).tolist(),'pre_shift_bbox_uv_mm':[lo.tolist(),hi.tolist()]}
 for arm,a in arms.items():
  tr=transforms[arm];detcenter=np.asarray(a['camera']['detector_nominal_center_mm'],float)+np.asarray(tr['translation_global_mm']);rad=math.radians(float(tr['roll_deg']));detx=np.array([math.cos(rad),-math.sin(rad),0.]);dety=np.array([math.sin(rad),math.cos(rad),0.]);nx,ny=map(int,a['camera']['nominal_detector_pixels']);
  # transform axis roll fixed at zero; shifted detector center is encoded into camera metadata and uv recentered on the shifted CCD center.
  fiber_acc={f:{'source':1.,'upstream':0.,'lens':0.,'ccd':0.,'lens_loss':0.,'ccd_loss':0.} for f in range(1,6)}; ranges=[]; pupil=[]; allcontrols={'lens_in':0,'lens_out':0,'ccd_in':0};
  for meta,z,m,path in a['main_data']:
   # Recompute UV with chosen shift once; all cases share same transform.
   mapped=trace_map(z,a['camera'],a['lens_clear_diameter_with_5pct']/2.,tr['roll_deg'],tr['translation_uv_mm']); valid=mapped['lens_valid'];fiber=z['fiber_id'];ctrl=z['is_geometry_control'].astype(bool);science=~ctrl;accepted=z['accepted_branch'].astype(bool);sw=z['source_weight'].astype(float)
   u=mapped['ccd_uv_mm'][:,0];v=mapped['ccd_uv_mm'][:,1];side_u=nx*PIX;side_v=ny*PIX;inside=valid&(np.abs(u)<=side_u/2)&(np.abs(v)<=side_v/2)
   # conservation at each fiber, denominator remains complete source-weight=1; selected arm branch only.
   for f in range(1,6):
    fm=(fiber==f)&science;fiber_acc[f]['upstream']+=float(sw[fm&z['valid'][:,0]].sum())/len(a['main_data']);fiber_acc[f]['lens']+=float(sw[fm&valid].sum())/len(a['main_data']);fiber_acc[f]['ccd']+=float(sw[fm&inside].sum())/len(a['main_data']);fiber_acc[f]['lens_loss']+=float(sw[fm&z['valid'][:,0]].sum()-sw[fm&valid].sum())/len(a['main_data']);fiber_acc[f]['ccd_loss']+=float(sw[fm&valid].sum()-sw[fm&inside].sum())/len(a['main_data'])
   allcontrols['lens_in']+=int(np.sum(ctrl&z['valid'][:,0]));allcontrols['lens_out']+=int(np.sum(ctrl&valid));allcontrols['ccd_in']+=int(np.sum(ctrl&inside))
   # core-wise pupil footprint at lens for science and control sets, grouping by fiber/control/core.
   for key in np.unique(np.column_stack((fiber,ctrl.astype(int),z['core_id'])),axis=0):
    f,ct,core=map(int,key);g=(fiber==f)&(ctrl==(ct==1))&(z['core_id']==core)&z['valid'][:,0]&valid
    if not g.any():continue
    lens_xy=np.column_stack([(mapped['lens_hit_global_mm'][g]-np.asarray(a['camera']['lens_center_mm']))@a['x'],(mapped['lens_hit_global_mm'][g]-np.asarray(a['camera']['lens_center_mm']))@a['y']]);axes=weighted_cov_diameter(lens_xy);pupil.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'fiber_id':f,'is_control':bool(ct),'core_id':core,'ray_count':int(g.sum()),'pupil_major_4sigma_mm':axes[0],'pupil_minor_4sigma_mm':axes[1],'pupil_max_feret_mm':axes[2],'working_f_from_max_feret':F/axes[2] if axes[2]>0 else None})
   # per-ray identity results, retain every row including dead and CCD misses
   ranges.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'rows':len(fiber),'lens_valid':int(valid.sum()),'lens_forward_fail':int(np.sum(z['valid'][:,0]&~valid)),'ccd_inside':int(inside.sum()),'ccd_outside_after_lens':int(np.sum(valid&~inside)),'bbox_uv_mm':[np.nanmin(mapped['ccd_uv_mm'][valid],axis=0).tolist(),np.nanmax(mapped['ccd_uv_mm'][valid],axis=0).tolist()] if valid.any() else None,'bbox_uv_mm_full':None,'nominal_pixels':[nx,ny],'active_area_mm':[side_u,side_v]})
   # store per-case full identity and mapped coords compactly
   of=OUT/'raw'/f"B4a_main_{arm}_{meta['case_id']}_m{int(meta['order']):03d}_v1.npz"
   np.savez_compressed(of,ray_id=z['ray_id'],source_row_id=z['source_row_id'],fiber_id=fiber,core_id=z['core_id'],angle_id=z['angle_id'],source_weight=sw,is_geometry_control=ctrl,accepted_branch=accepted,order=z['echelle_order'],lambda_nm=z['source_lambda_nm'],input_valid=z['valid'],loss_reason=z['loss_reason'],input_exit_position=mapped['input_exit_position'],input_exit_direction=mapped['input_exit_direction'],lens_hit_global=mapped['lens_hit_global_mm'],lens_t=mapped['lens_t_mm'],lens_valid=valid,front_facing=mapped['front_facing'],ccd_uv_mm=mapped['ccd_uv_mm'],ccd_point_global=mapped['ccd_point_global_mm'],camera_out_direction=mapped['camera_out_direction'],ccd_inside=inside)
  # q branches are handled in a separate resumable postprocessor after both main arms complete.\n  # save per arm outputs
  (OUT/'results'/f'B4a_fixed_camera_{arm}_v1.json').write_text(json.dumps({'arm':arm,'f_mm':F,'lens_center_mm':a['lens_center'].tolist(),'lens_clear_diameter_5pct_mm':a['lens_clear_diameter_with_5pct'],'camera_axis':a['axis'].tolist(),'x_axis':detx.tolist(),'y_axis':dety.tolist(),'fixed_detector_center_global_mm':detcenter.tolist(),'roll_deg':tr['roll_deg'],'global_translation_uv_mm':tr['translation_uv_mm'],'nominal_detector_pixels':[nx,ny],'pixel_mm':PIX,'active_mm':[nx*PIX,ny*PIX],'main_bbox_before_shift_mm':[tr['pre_shift_bbox_uv_mm'][0],tr['pre_shift_bbox_uv_mm'][1]],'main_fiber_weight_mean_over_cases':fiber_acc,'control_counts':allcontrols,'case_results':ranges,'pupil_groups':pupil},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 # Persist all q rows as JSON/CSV
 (OUT/'results/B4a_q_branch_reachability_v1.json').write_text(json.dumps({'task_id':CAM['task_id'],'q_branch_policy':'Each q is a separate geometry branch; no physical power summation.','rows':all_rows},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 with (OUT/'results/B4a_q_branch_reachability_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(all_rows[0].keys()));w.writeheader();w.writerows(all_rows)
 print(json.dumps({'task_id':CAM['task_id'],'stage':'B4a','main_cases':len(mainrows),'q_branches':len(qrows),'lens_diameters_mm':{k:v['lens_clear_diameter_with_5pct'] for k,v in arms.items()},'qdiag_rows':len(all_rows),'elapsed_s':time.time()-t0},ensure_ascii=False),flush=True)
if __name__=='__main__':
 import csv
 main()
