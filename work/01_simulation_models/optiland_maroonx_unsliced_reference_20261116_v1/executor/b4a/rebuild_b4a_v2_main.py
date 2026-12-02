from pathlib import Path
import json,hashlib,math,csv
import numpy as np
ROOT=Path.cwd();TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';EX=TASK/'executor';B4=EX/'b4a';B3=EX/'b3b'
CAM=json.loads((TASK/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));CAT=json.loads((TASK/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'));MASTER=json.loads((B3/'checkpoints/B3b_master_checkpoint_v1.json').read_text(encoding='utf-8'));SCREEN=json.loads((TASK/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'))
F=float(CAM['f_mm']);PIX=float(CAM['pixel_um'])/1000.
def unit(x): x=np.asarray(x,float);return x/np.linalg.norm(x)
def resolve(s):
 s=str(s).replace('\\','/')
 if s.startswith('work/'):return ROOT/s
 if s.startswith('executor/'):return EX/s[len('executor/'):]
 raise ValueError(s)
def frame(a):
 ca=unit(a['nominal_axis_global']);cx=unit(np.asarray(a['x_axis_global'])-np.dot(a['x_axis_global'],ca)*ca);cy=unit(np.cross(ca,cx));return ca,cx,cy
def map_ray(z,a,R,theta,shift):
 ca,cx,cy=frame(a);p=np.asarray(z['positions'][:,-1,:],float);d=np.asarray(z['directions'][:,-1,:],float);alive=np.asarray(z['valid'][:,-1],bool);lc=np.asarray(a['lens_center_mm'],float);den=d@ca;t=np.divide((lc-p)@ca,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);lh=p+t[:,None]*d;lx=(lh-lc)@cx;ly=(lh-lc)@cy;rad=np.hypot(lx,ly);forward=alive&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(lh).all(1);lens=forward&(rad<=R+1e-10)
 du=d@cx;dv=d@cy;xi=F*np.divide(du,den,out=np.full(len(p),np.nan),where=lens);yi=F*np.divide(dv,den,out=np.full(len(p),np.nan),where=lens);ang=math.radians(theta);xd=math.cos(ang)*cx+math.sin(ang)*cy;yd=-math.sin(ang)*cx+math.cos(ang)*cy;Dnom=lc+F*ca;Dc=Dnom+shift[0]*xd+shift[1]*yd;Q=Dnom+xi[:,None]*cx+yi[:,None]*cy;uv=np.column_stack([(Q-Dc)@xd,(Q-Dc)@yd]);od=Q-lh;nn=np.linalg.norm(od,axis=1);od=np.divide(od,nn[:,None],out=np.full_like(od,np.nan),where=nn[:,None]>0);return {'p':p,'d':d,'t':t,'lens_hit':lh,'lens_r':rad,'front':forward,'lens':lens,'Q':Q,'od':od,'uv':uv,'Dcenter':Dc,'ca':ca,'cx':cx,'cy':cy}
def main():
  configs={}; all_main=[]
  for arm in ('blue','red'):
   a=next(q for q in CAM['arms'] if q['name']==arm);screen_a=next(q for q in SCREEN['arms'] if q['arm']==arm);theta=float(screen_a['fixed_CCD_roll_deg']);shift=np.array(screen_a['fixed_image_translation_to_center_mm'],float);pts=[]
   cases=[(x,resolve(x['raw_path'])) for x in MASTER['completed'] if x['arm']==arm and int(x['q'])==-1]
   for meta,path in cases:
    z=np.load(path,allow_pickle=False);ca,cx,cy=frame(a);p=z['positions'][:,-1,:];d=z['directions'][:,-1,:];den=d@ca;t=np.divide((np.asarray(a['lens_center_mm'])-p)@ca,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);lh=p+t[:,None]*d;ok=z['valid'][:,-1].astype(bool)&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(lh).all(1);pts.append(lh[ok])
   allp=np.concatenate(pts);lc=np.asarray(a['lens_center_mm'],float);rho=np.linalg.norm(allp-lc,axis=1);rawR=float(rho.max());R=rawR*1.05;configs[arm]={'camera':a,'theta':theta,'shift':shift,'Rraw':rawR,'R':R}
  # process main and save per-ray arrays
  mainrows=[];pup=[];fiber_acc={arm:{f:{'input':0.,'lens':0.,'ccd':0.} for f in range(1,6)} for arm in configs};control_counts={arm:{'lens_in':0,'lens_aperture_loss':0,'ccd_inside':0} for arm in configs};bboxes={}
  for meta,path in [(x,resolve(x['raw_path'])) for x in MASTER['completed'] if int(x['q'])==-1]:
   arm=meta['arm'];cfg=configs[arm];a=cfg['camera'];z=np.load(path,allow_pickle=False);m=map_ray(z,a,cfg['R'],cfg['theta'],cfg['shift']);f=z['fiber_id'];ctrl=z['is_geometry_control'].astype(bool);sw=z['source_weight'].astype(float);nx,ny=map(int,a['nominal_detector_pixels']);dims=np.array([nx*PIX,ny*PIX]);inside=m['lens']&(np.abs(m['uv'][:,0])<=dims[0]/2)&(np.abs(m['uv'][:,1])<=dims[1]/2)
   for k in range(1,6):
    g=(f==k)&(~ctrl);fiber_acc[arm][k]['input']+=float(sw[g&z['valid'][:,0]].sum())/len([q for q in MASTER['completed'] if q['arm']==arm and q['q']==-1]);fiber_acc[arm][k]['lens']+=float(sw[g&m['lens']].sum())/len([q for q in MASTER['completed'] if q['arm']==arm and q['q']==-1]);fiber_acc[arm][k]['ccd']+=float(sw[g&inside].sum())/len([q for q in MASTER['completed'] if q['arm']==arm and q['q']==-1])
   control_counts[arm]['lens_in']+=int(np.sum(ctrl&z['valid'][:,0]));control_counts[arm]['lens_aperture_loss']+=int(np.sum(ctrl&m['front']&~m['lens']));control_counts[arm]['ccd_inside']+=int(np.sum(ctrl&inside))
   # Per-source pupil bundles, scientific 32x48 and geometric 33x49 held separate.
   for ctl in (False,True):
    for ff in np.unique(f):
     for cc in np.unique(z['core_id'][(f==ff)&(ctrl==ctl)]):
      g=(f==ff)&(ctrl==ctl)&(z['core_id']==cc)&m['front'];
      if g.sum()<3:continue
      P=np.column_stack([(m['lens_hit'][g]-np.asarray(a['lens_center_mm']))@m['cx'],(m['lens_hit'][g]-np.asarray(a['lens_center_mm']))@m['cy']]);cov=np.cov(P.T,bias=True);ev=np.maximum(np.linalg.eigvalsh(cov),0)[::-1];vals,vec=np.linalg.eigh(cov);proj=P@vec[:,::-1];spans=np.ptp(proj,axis=0);fer=max(float(np.max(np.linalg.norm(P[i+1:]-P[i],axis=1))) for i in range(len(P)-1));pup.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'fiber_id':int(ff),'is_control':ctl,'core_id':int(cc),'ray_count':int(g.sum()),'pca_axis_span_major_mm':float(max(spans)),'pca_axis_span_minor_mm':float(min(spans)),'pupil_major_4sigma_mm':float(4*math.sqrt(ev[0])),'pupil_minor_4sigma_mm':float(4*math.sqrt(ev[1])),'pupil_max_feret_mm':fer,'working_f_from_max_feret':F/fer})
   dst=B4/'raw'/f"B4a_main_{arm}_{meta['case_id']}_m{int(meta['order']):03d}_v2.npz";np.savez_compressed(dst,ray_id=z['ray_id'],source_row_id=z['source_row_id'],fiber_id=f,core_id=z['core_id'],angle_id=z['angle_id'],source_weight=sw,is_geometry_control=ctrl,accepted_branch=z['accepted_branch'],source_lambda_nm=z['source_lambda_nm'],echelle_order=z['echelle_order'],input_valid=z['valid'],loss_reason=z['loss_reason'],input_exit_position=m['p'],input_exit_direction=m['d'],lens_hit_global=m['lens_hit'],lens_t_mm=m['t'],lens_radius_mm=m['lens_r'],lens_front_valid=m['front'],lens_inside_fixed_aperture=m['lens'],ccd_point_global=m['Q'],camera_out_direction=m['od'],ccd_uv_mm=m['uv'],ccd_inside=inside)
   mainrows.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'records':len(f),'lens_forward_records':int(m['front'].sum()),'lens_aperture_loss_records':int(np.sum(m['front']&~m['lens'])),'lens_records':int(m['lens'].sum()),'ccd_inside_records':int(inside.sum()),'ccd_outside_after_lens':int(np.sum(m['lens']&~inside)),'ccd_uv_bbox_mm':[np.min(m['uv'][m['lens']],axis=0).tolist(),np.max(m['uv'][m['lens']],axis=0).tolist()] if m['lens'].any() else None,'raw_path':dst.relative_to(ROOT).as_posix(),'raw_sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
  # Main summaries per arm
  for arm,cfg in configs.items():
   a=cfg['camera'];nx,ny=map(int,a['nominal_detector_pixels']);lims=np.array([nx*PIX,ny*PIX]);arows=[r for r in mainrows if r['arm']==arm];bb=np.array([r['ccd_uv_bbox_mm'] for r in arows if r['ccd_uv_bbox_mm']]);bbox=[bb[:,0,:].min(0).tolist(),bb[:,1,:].max(0).tolist()];fiber={str(k):{'source_full':1.,'upstream_mean':fiber_acc[arm][k]['input'],'lens_mean':fiber_acc[arm][k]['lens'],'ccd_mean':fiber_acc[arm][k]['ccd'],'lens_loss':fiber_acc[arm][k]['input']-fiber_acc[arm][k]['lens'],'ccd_loss':fiber_acc[arm][k]['lens']-fiber_acc[arm][k]['ccd']} for k in range(1,6)}
   doc={'arm':arm,'f_mm':F,'lens_center_global_mm':a['lens_center_mm'],'lens_union_raw_radius_mm':cfg['Rraw'],'lens_clear_radius_mm':cfg['R'],'lens_clear_diameter_mm':2*cfg['R'],'explicit_radial_margin_mm':cfg['R']-cfg['Rraw'],'nominal_detector_pixels':[nx,ny],'pixel_mm':PIX,'active_dimensions_mm':lims.tolist(),'roll_deg':cfg['theta'],'detector_translation_uv_mm':cfg['shift'].tolist(),'fixed_detector_center_global_mm':(np.asarray(a['lens_center_mm'])+F*frame(a)[0]+cfg['shift'][0]*(math.cos(math.radians(cfg['theta']))*frame(a)[1]+math.sin(math.radians(cfg['theta']))*frame(a)[2])+cfg['shift'][1]*(-math.sin(math.radians(cfg['theta']))*frame(a)[1]+math.cos(math.radians(cfg['theta']))*frame(a)[2])).tolist(),'sampled_main_bbox_uv_mm':bbox,'main_fiber_weight_mean_over_cases':fiber,'control_counts':control_counts[arm],'case_results':arows,'pupil_groups':[x for x in pup if x['arm']==arm]}
   (B4/'results'/f'B4a_fixed_camera_{arm}_v2.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 (B4/'results/B4a_main_ray_index_v2.json').write_text(json.dumps({'task_id':CAM['task_id'],'rows':mainrows},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');(B4/'results/B4a_pupil_groups_v2.json').write_text(json.dumps({'task_id':CAM['task_id'],'science_and_controls_separated':True,'groups':pup},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 # fixed camera/CCD configuration
 arms_out={}
 for arm,cfg in configs.items():
  a=cfg['camera'];ca,cx,cy=frame(a);ang=math.radians(cfg['theta']);xd=math.cos(ang)*cx+math.sin(ang)*cy;yd=-math.sin(ang)*cx+math.cos(ang)*cy;arms_out[arm]={'lens_center_global_mm':a['lens_center_mm'],'lens_clear_radius_mm':cfg['R'],'lens_clear_diameter_mm':2*cfg['R'],'union_radius_before_margin_mm':cfg['Rraw'],'margin_mm':cfg['R']-cfg['Rraw'],'cam_axis_global':ca.tolist(),'cam_x_global':cx.tolist(),'cam_y_global':cy.tolist(),'ccd_x_global':xd.tolist(),'ccd_y_global':yd.tolist(),'roll_deg':cfg['theta'],'ccd_translation_uv_mm':cfg['shift'].tolist(),'ccd_center_global_mm':(np.asarray(a['lens_center_mm'])+F*ca+cfg['shift'][0]*xd+cfg['shift'][1]*yd).tolist(),'pixels':a['nominal_detector_pixels'],'pixel_um':cam['pixel_um']}
 (B4/'models/B4a_fixed_reference_camera_v2.json').write_text(json.dumps({'task_id':CAM['task_id'],'f_mm':F,'model':'ideal direction-angle map, real rays intersect fixed lens plane; finite circular lens aperture; fixed focal plane; one global CCD roll and translation per arm','arms':arms_out},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print('MAIN_DONE',len(mainrows),'PUPIL_GROUPS',len(pup),'LENS_D', {k:round(v['R']*2,4) for k,v in configs.items()})

if __name__ == "__main__":
 main()
