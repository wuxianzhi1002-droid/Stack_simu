from pathlib import Path
import json,hashlib,math,csv
import numpy as np
ROOT=Path.cwd();TASK=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';EX=TASK/'executor';B4=EX/'b4a';B3=EX/'b3b'
CAM=json.loads((TASK/'dispatch/stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'));CAT=json.loads((TASK/'review/B3b_final_case_q_catalog_v1.json').read_text(encoding='utf-8'));MASTER=json.loads((B3/'checkpoints/B3b_master_checkpoint_v1.json').read_text(encoding='utf-8'));SCREEN=json.loads((TASK/'review/B4a_independent_camera_screen_v1.json').read_text(encoding='utf-8'))
F=float(CAM['f_mm']);PIX=float(CAM['pixel_um'])/1000.
def unit(x):
 x=np.asarray(x,float);return x/np.linalg.norm(x)
def resolve(s):
 s=str(s).replace('\\','/')
 if s.startswith('work/'):return ROOT/s
 if s.startswith('executor/'):return EX/s[len('executor/'):]
 raise ValueError(s)
def frame(a):
 ca=unit(a['nominal_axis_global']);cx=unit(np.asarray(a['x_axis_global'])-np.dot(a['x_axis_global'],ca)*ca);cy=unit(np.cross(ca,cx));return ca,cx,cy
def map_ray(z,a,R,theta,shift):
 ca,cx,cy=frame(a);p=np.asarray(z['positions'][:,-1,:],float);d=np.asarray(z['directions'][:,-1,:],float);alive=np.asarray(z['valid'][:,-1],bool);lc=np.asarray(a['lens_center_mm'],float);den=d@ca;t=np.divide((lc-p)@ca,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);lh=p+t[:,None]*d;lx=(lh-lc)@cx;ly=(lh-lc)@cy;rad=np.hypot(lx,ly);front=alive&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(lh).all(1);lens=front&(rad<=R+1e-10)
 du=d@cx;dv=d@cy;xi=F*np.divide(du,den,out=np.full(len(p),np.nan),where=lens);yi=F*np.divide(dv,den,out=np.full(len(p),np.nan),where=lens);ang=math.radians(theta);xd=math.cos(ang)*cx+math.sin(ang)*cy;yd=-math.sin(ang)*cx+math.cos(ang)*cy;Dnom=lc+F*ca;Dc=Dnom+shift[0]*xd+shift[1]*yd;Q=Dnom+xi[:,None]*cx+yi[:,None]*cy;uv=np.column_stack([(Q-Dc)@xd,(Q-Dc)@yd]);od=Q-lh;nn=np.linalg.norm(od,axis=1);od=np.divide(od,nn[:,None],out=np.full_like(od,np.nan),where=nn[:,None]>0);return {'p':p,'d':d,'t':t,'hit':lh,'r':rad,'front':front,'lens':lens,'Q':Q,'od':od,'uv':uv,'ca':ca,'cx':cx,'cy':cy,'Dc':Dc}
def feret(P):
 mx=0.
 for i in range(len(P)-1):mx=max(mx,float(np.max(np.linalg.norm(P[i+1:]-P[i],axis=1))))
 return mx
def main():
 arms={};maininput=[]
 for r in MASTER['completed']:
  if int(r['q'])==-1:maininput.append((r,resolve(r['raw_path'])))
 assert len(maininput)==39
 for arm in ('blue','red'):
  a=next(x for x in CAM['arms'] if x['name']==arm);scr=next(x for x in SCREEN['arms'] if x['arm']==arm);theta=float(scr['fixed_CCD_roll_deg']);shift=np.asarray(scr['fixed_image_translation_to_center_mm'],float);pts=[]
  for meta,path in maininput:
   if meta['arm']!=arm:continue
   z=np.load(path,allow_pickle=False);ca,cx,cy=frame(a);p=z['positions'][:,-1,:];d=z['directions'][:,-1,:];den=d@ca;t=np.divide((np.asarray(a['lens_center_mm'])-p)@ca,den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14);hit=p+t[:,None]*d;ok=z['valid'][:,-1].astype(bool)&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(hit).all(1);pts.append(hit[ok])
  allp=np.concatenate(pts);lc=np.asarray(a['lens_center_mm'],float);rawR=float(np.max(np.linalg.norm(allp-lc,axis=1)));arms[arm]={'a':a,'theta':theta,'shift':shift,'rawR':rawR,'R':1.05*rawR}
 # Main branch calculations
 mainrows=[];pup=[];fiber={a:{k:{'source':0.,'lens':0.,'ccd':0.} for k in range(1,6)} for a in arms};controls={a:{'active':0,'front':0,'aperture_loss':0,'ccd':0} for a in arms};counts={a:0 for a in arms}
 for meta,path in maininput:
  arm=meta['arm'];cfg=arms[arm];a=cfg['a'];z=np.load(path,allow_pickle=False);m=map_ray(z,a,cfg['R'],cfg['theta'],cfg['shift']);f=z['fiber_id'];core=z['core_id'];ctl=z['is_geometry_control'].astype(bool);w=z['source_weight'].astype(float);nx,ny=map(int,a['nominal_detector_pixels']);dims=np.array([nx*PIX,ny*PIX]);inside=m['lens']&(np.abs(m['uv'][:,0])<=dims[0]/2)&(np.abs(m['uv'][:,1])<=dims[1]/2);counts[arm]+=1
  for k in range(1,6):
   g=(f==k)&~ctl;fiber[arm][k]['source']+=float(w[g&z['valid'][:,0]].sum());fiber[arm][k]['lens']+=float(w[g&m['lens']].sum());fiber[arm][k]['ccd']+=float(w[g&inside].sum())
  controls[arm]['active']+=int(np.sum(ctl&z['valid'][:,0]));controls[arm]['front']+=int(np.sum(ctl&m['front']));controls[arm]['aperture_loss']+=int(np.sum(ctl&m['front']&~m['lens']));controls[arm]['ccd']+=int(np.sum(ctl&inside))
  for ct in (False,True):
   for ff in np.unique(f):
    for cc in np.unique(core[(f==ff)&(ctl==ct)]):
     g=(f==ff)&(ctl==ct)&(core==cc)&m['front']
     if g.sum()<3:continue
     P=np.column_stack([(m['hit'][g]-np.asarray(a['lens_center_mm']))@m['cx'],(m['hit'][g]-np.asarray(a['lens_center_mm']))@m['cy']]);cov=np.cov(P.T,bias=True);ev=np.maximum(np.linalg.eigvalsh(cov),0)[::-1];evc,V=np.linalg.eigh(cov);proj=P@V[:,::-1];sp=np.ptp(proj,axis=0);fd=feret(P);pup.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'fiber_id':int(ff),'is_control':ct,'core_id':int(cc),'ray_count':int(g.sum()),'pca_axis_span_major_mm':float(max(sp)),'pca_axis_span_minor_mm':float(min(sp)),'major_4sigma_mm':float(4*math.sqrt(ev[0])),'minor_4sigma_mm':float(4*math.sqrt(ev[1])),'max_feret_mm':fd,'working_F':F/fd})
  out=B4/'raw'/f"B4a_main_{arm}_{meta['case_id']}_m{int(meta['order']):03d}_v2.npz";np.savez_compressed(out,ray_id=z['ray_id'],source_row_id=z['source_row_id'],fiber_id=f,core_id=core,angle_id=z['angle_id'],source_weight=w,is_geometry_control=ctl,accepted_branch=z['accepted_branch'],source_lambda_nm=z['source_lambda_nm'],echelle_order=z['echelle_order'],input_valid=z['valid'],loss_reason=z['loss_reason'],input_exit_position=m['p'],input_exit_direction=m['d'],lens_hit_global=m['hit'],lens_t_mm=m['t'],lens_radius_mm=m['r'],lens_front_valid=m['front'],lens_inside_fixed_aperture=m['lens'],ccd_point_global=m['Q'],camera_out_direction=m['od'],ccd_uv_mm=m['uv'],ccd_inside=inside)
  mainrows.append({'arm':arm,'case_id':meta['case_id'],'order':int(meta['order']),'lambda_nm':float(meta['lambda_nm']),'records':len(f),'lens_forward':int(m['front'].sum()),'lens_aperture_lost':int(np.sum(m['front']&~m['lens'])),'lens_inside':int(m['lens'].sum()),'ccd_inside':int(inside.sum()),'ccd_outside':int(np.sum(m['lens']&~inside)),'bbox':[np.min(m['uv'][m['lens']],axis=0).tolist(),np.max(m['uv'][m['lens']],axis=0).tolist()] if m['lens'].any() else None,'npz':out.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()})
 for arm,cfg in arms.items():
  a=cfg['a'];ar=[r for r in mainrows if r['arm']==arm];bb=np.array([r['bbox'] for r in ar if r['bbox']]);bbox=[bb[:,0,:].min(0).tolist(),bb[:,1,:].max(0).tolist()];n=counts[arm];fib={str(k):{'full_source_weight':1.,'upstream_weight_mean':fiber[arm][k]['source']/n,'lens_weight_mean':fiber[arm][k]['lens']/n,'ccd_weight_mean':fiber[arm][k]['ccd']/n,'lens_loss':(fiber[arm][k]['source']-fiber[arm][k]['lens'])/n,'ccd_loss':(fiber[arm][k]['lens']-fiber[arm][k]['ccd'])/n} for k in range(1,6)};nx,ny=a['nominal_detector_pixels'];ca,cx,cy=frame(a);ang=math.radians(cfg['theta']);xd=math.cos(ang)*cx+math.sin(ang)*cy;yd=-math.sin(ang)*cx+math.cos(ang)*cy;Dcenter=np.asarray(a['lens_center_mm'])+F*ca+cfg['shift'][0]*xd+cfg['shift'][1]*yd
  doc={'arm':arm,'f_mm':F,'lens_union_radius_raw_mm':cfg['rawR'],'lens_clear_radius_mm':cfg['R'],'lens_clear_diameter_mm':2*cfg['R'],'explicit_5pct_radial_margin_mm':cfg['R']-cfg['rawR'],'roll_deg':cfg['theta'],'detector_translation_uv_mm':cfg['shift'].tolist(),'ccd_center_global_mm':Dcenter.tolist(),'pixels':[nx,ny],'pixel_um':cam['pixel_um'],'active_dimensions_mm':[nx*PIX,ny*PIX],'main_union_uv_bbox_mm':bbox,'fiber_weights':fib,'geometry_control_counts':controls[arm],'case_rows':ar,'pupil_groups':[p for p in pup if p['arm']==arm]};(B4/'results'/f'B4a_fixed_camera_{arm}_v2.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 (B4/'results/B4a_main_ray_index_v2.json').write_text(json.dumps({'rows':mainrows},indent=2,ensure_ascii=False)+'\n',encoding='utf-8');(B4/'results/B4a_pupil_groups_v2.json').write_text(json.dumps({'groups':pup,'science_and_controls_separate':True},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 cfgout={}
 for arm,cfg in arms.items():
  a=cfg['a'];ca,cx,cy=frame(a);ang=math.radians(cfg['theta']);xd=math.cos(ang)*cx+math.sin(ang)*cy;yd=-math.sin(ang)*cx+math.cos(ang)*cy;cfgout[arm]={'lens_center_global_mm':a['lens_center_mm'],'lens_clear_diameter_mm':2*cfg['R'],'lens_union_radius_raw_mm':cfg['rawR'],'margin_mm':cfg['R']-cfg['rawR'],'camera_axis_global':ca.tolist(),'camera_x_global':cx.tolist(),'camera_y_global':cy.tolist(),'ccd_x_global':xd.tolist(),'ccd_y_global':yd.tolist(),'roll_deg':cfg['theta'],'translation_uv_mm':cfg['shift'].tolist(),'ccd_center_global_mm':(np.asarray(a['lens_center_mm'])+F*ca+cfg['shift'][0]*xd+cfg['shift'][1]*yd).tolist(),'pixels':a['nominal_detector_pixels'],'pixel_um':cam['pixel_um']}
 (B4/'models/B4a_fixed_camera_and_ccd_v2.json').write_text(json.dumps({'task_id':CAM['task_id'],'f_mm':F,'model':'real exiting rays intersect fixed finite circular lens; ideal focal direction map; fixed planar CCD using global coordinates'},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print('MAIN_DONE',len(mainrows),'PUPIL',len(pup),'LENS_D',{k:round(v['R']*2,4) for k,v in arms.items()})
if __name__=='__main__':main()
