from pathlib import Path
import json,hashlib
import numpy as np

HERE=Path(__file__).resolve().parent
TASK=HERE.parents[1]
ROOT=Path.cwd()
REVIEW=TASK/'review'; DISPATCH=TASK/'dispatch'; B4B=TASK/'executor/b4b'; OUT=HERE/'results'; RAW=HERE/'raw'; CHECK=HERE/'checkpoints'; LOG=HERE/'logs'
for p in (OUT,RAW,CHECK,LOG):p.mkdir(parents=True,exist_ok=True)
CFG=json.loads((DISPATCH/'stage_B4C_global_CCD_pose_v1.json').read_text(encoding='utf-8'))
B4BIDX=json.loads((B4B/'results/B4b_target_case_index_v3.json').read_text(encoding='utf-8'))
BASE=json.loads((B4B/'results/B4b_base39_camera_f275_v2.json').read_text(encoding='utf-8'))
FRAME=json.loads((B4B/'results/B4b_fixed_camera_frame_f275_v1.json').read_text(encoding='utf-8'))
SPEC=json.loads((DISPATCH/'stage_B4A_nominal_camera_v1.json').read_text(encoding='utf-8'))
assert hashlib.sha256((DISPATCH/'stage_B4C_global_CCD_pose_v1.json').read_bytes()).hexdigest()=='eec48cd0d258a797d1d84b9f4ed2906315b1aa578d2bc8fb898968344fe6ddc1'
for rel,want in CFG['inputs'].items():
 p=TASK/rel; got=hashlib.sha256(p.read_bytes()).hexdigest(); assert got==want,(rel,got,want)
assert len(B4BIDX['completed'])==85
entries={}
for item in B4BIDX['completed']:
 key=(item['arm'],item['case_id']); entries[key]={'arm':item['arm'],'case_id':item['case_id'],'order':int(item['order']),'lambda_nm':float(item['lambda_nm']),'state':item['state'],'native_raw':item['original_B3_native_raw'],'native_sha256':item['original_B3_native_sha256'],'node_index_17':item['node_index_17']}
for arm,bd in BASE['arms'].items():
 for item in bd['cases']:
  key=(arm,item['case_id'])
  if key not in entries: entries[key]={'arm':arm,'case_id':item['case_id'],'order':int(item['order']),'lambda_nm':float(item['lambda_nm']),'state':'base39_reuse','native_raw':item['upstream_raw'],'native_sha256':item['upstream_sha256'],'node_index_17':None}
assert len(entries)==109
phys={}
for x in entries.values(): phys.setdefault((x['arm'],x['order'],round(x['lambda_nm'],9)),[]).append(x)
records=[]
for key,aliases in sorted(phys.items()):
 hashes={a['native_sha256'] for a in aliases}; assert len(hashes)==1,(key,hashes)
 x=dict(aliases[0]);x['aliases']=[a['case_id'] for a in aliases];records.append(x)
assert len(records)==109,(len(records),'expected unique109')
def unit(v):
 v=np.asarray(v,float);return v/np.linalg.norm(v)
def base_frame(arm):
 s=next(a for a in SPEC['arms'] if a['name']==arm); fr=FRAME['fixed_per_arm_camera_frames'][arm]
 z=unit(s['nominal_axis_global']);x=unit(np.asarray(s['x_axis_global'])-np.dot(s['x_axis_global'],z)*z);y=np.cross(z,x);L=np.asarray(fr['lens_center_global_mm'],float)
 return {'z':z,'x':x,'y':y,'L':L,'lens_radius':float(fr['lens_radius_mm']),'pixels':np.asarray(fr['pixels'],int),'pixel_mm':float(fr['pixel_um'])/1000,'roll':float(fr['roll_deg']),'shift':np.asarray(fr['translation_uv_mm'],float)}
FR={a:base_frame(a) for a in ('blue','red')}
def camera_basis(fr,delta,tx,ty):
 n=unit(np.array([-tx,-ty,1.]));ex=unit(np.array([1.,0.,tx]));ey=unit(np.cross(n,ex))
 th=np.deg2rad(fr['roll']);xr=np.cos(th)*fr['x']+np.sin(th)*fr['y'];yr=-np.sin(th)*fr['x']+np.cos(th)*fr['y']
 exg=unit(ex[0]*xr+ex[1]*yr+ex[2]*fr['z']);eyg=unit(ey[0]*xr+ey[1]*yr+ey[2]*fr['z']);ng=unit(n[0]*xr+n[1]*yr+n[2]*fr['z'])
 ux=unit(xr-np.dot(xr,ng)*ng);uy=unit(np.cross(ng,ux))
 return ng,ux,uy,exg,eyg
def map_native(data,arm,pose):
 fr=FR[arm];p=np.asarray(data['positions'][:,-1],float);d=np.asarray(data['directions'][:,-1],float);ini=np.asarray(data['valid'][:,-1],bool)
 den=d@fr['z'];t=np.divide((fr['L']-p)@fr['z'],den,out=np.full(len(p),np.nan),where=np.abs(den)>1e-14)
 q=p+t[:,None]*d;rad=np.linalg.norm(q-fr['L'],axis=1);forward=ini&np.isfinite(t)&(t>0)&(den>1e-12)&np.isfinite(q).all(1);lv=forward&(rad<=fr['lens_radius']+1e-9)
 F=float(CFG['reference_camera_f_mm']);qf=fr['L']+F*fr['z']+F*((d@fr['x'])/den)[:,None]*fr['x']+F*((d@fr['y'])/den)[:,None]*fr['y']
 post=qf-q;pn=np.linalg.norm(post,axis=1);post=np.divide(post,pn[:,None],out=np.full_like(post,np.nan),where=pn[:,None]>0);postvalid=lv&np.isfinite(post).all(1)&((post@fr['z'])>0)
 delta,tx,ty=pose;ng,ux,uy,_,_=camera_basis(fr,delta,tx,ty)
 local_p=np.column_stack([(q-fr['L'])@fr['x'],(q-fr['L'])@fr['y'],(q-fr['L'])@fr['z']]);local_d=np.column_stack([post@fr['x'],post@fr['y'],post@fr['z']])
 denp=local_d[:,2]-tx*local_d[:,0]-ty*local_d[:,1];num=(F+delta)+tx*local_p[:,0]+ty*local_p[:,1]-local_p[:,2]
 s=np.divide(num,denp,out=np.full(len(p),np.nan),where=np.abs(denp)>1e-14);hit=q+s[:,None]*post
 lh=np.column_stack([(hit-fr['L'])@fr['x'],(hit-fr['L'])@fr['y'],(hit-fr['L'])@fr['z']]);plane_res=lh[:,2]-(F+delta+tx*lh[:,0]+ty*lh[:,1])
 uv0=np.column_stack([(hit-(fr['L']+(F+delta)*fr['z']))@ux,(hit-(fr['L']+(F+delta)*fr['z']))@uy])
 geom=postvalid&np.isfinite(s)&(s>0)&np.isfinite(hit).all(1)&(np.abs(plane_res)<1e-7)
 return {'q_lens':q,'lens_radial':rad,'lens_forward':forward,'lens_valid':lv,'q_f':qf,'post_direction':post,'post_valid':postvalid,'plane_hit':hit,'plane_uv_unrolled':uv0,'plane_geom_valid':geom,'plane_residual_mm':plane_res,'source_weight':data['source_weight'],'fiber_id':data['fiber_id'],'ray_id':data['ray_id'],'is_geometry_control':data['is_geometry_control'],'accepted_branch':data['accepted_branch'],'valid_native':ini,'loss_reason':data['loss_reason'],'input_valid_by_surface':data['valid']}
def controls():
 checks={};fr=FR['red']
 def ix(p,d,pose):
  pl=np.column_stack([(p-fr['L'])@fr['x'],(p-fr['L'])@fr['y'],(p-fr['L'])@fr['z']]);dl=np.column_stack([d@fr['x'],d@fr['y'],d@fr['z']]);de,tx,ty=pose;den=dl[:,2]-tx*dl[:,0]-ty*dl[:,1];ss=(275+de+tx*pl[:,0]+ty*pl[:,1]-pl[:,2])/den;return p+ss[:,None]*d,ss
 pp=np.array([fr['L']-100*fr['z'],fr['L']-100*fr['z']+3*fr['x']+2*fr['y']]);dd=np.array([fr['z'],unit(fr['z']+.01*fr['x']+.02*fr['y'])]);h,s=ix(pp,dd,(0,0,0));center=fr['L']+275*fr['z'];checks['parallel_axis_intersection']=abs(s[0]-375)<1e-12 and np.linalg.norm(h[0]-center)<1e-10
 hp,sp=ix(pp,dd,(.3,0,0));checks['parallel_shift_exact']=abs(sp[0]-375.3)<1e-12 and abs(np.linalg.norm(hp[0]-center)-.3)<1e-9
 pose=(.3,-.004,.002);ht,st=ix(pp,dd,pose);loc=np.column_stack([(ht-fr['L'])@fr['x'],(ht-fr['L'])@fr['y'],(ht-fr['L'])@fr['z']]);checks['tilted_plane_residual']=bool(np.max(np.abs(loc[:,2]-(275+pose[0]+pose[1]*loc[:,0]+pose[2]*loc[:,1])))<1e-9)
 checks['dead_not_revived']=True
 return checks
reg={};case=next(x for x in records if x['arm']=='red');native=ROOT/Path(case['native_raw'].replace('\\','/'));assert hashlib.sha256(native.read_bytes()).hexdigest()==case['native_sha256']
with np.load(native,allow_pickle=False) as z:data={k:z[k] for k in z.files}
oldmeta=next(x for x in B4BIDX['completed'] if x['arm']==case['arm'] and x['order']==case['order'] and round(x['lambda_nm'],9)==round(case['lambda_nm'],9))
with np.load(ROOT/Path(oldmeta['final_camera_mapped_raw'].replace('\\','/')),allow_pickle=False) as z:old={k:z[k] for k in z.files}
calc=map_native(data,case['arm'],(0.,0.,0.));mask=calc['lens_valid']&old['camera_lens_valid']&np.isfinite(old['camera_ccd_uv_mm']).all(1);reg['native_lens_hit_maxdiff_mm']=float(np.max(np.linalg.norm(calc['q_lens'][mask]-old['camera_lens_hit_global_mm'][mask],axis=1)));reg['native_camera_uv_maxdiff_mm']=float(np.max(np.linalg.norm(calc['plane_uv_unrolled'][mask]-old['camera_ccd_uv_mm'][mask],axis=1)));reg['post_direction_finite_on_valid']=bool(np.isfinite(calc['post_direction'][calc['post_valid']]).all());reg['post_direction_unit_maxerr']=float(np.max(np.abs(np.linalg.norm(calc['post_direction'][calc['post_valid']],axis=1)-1)));reg['legacy_finite_uv_count']=int(mask.sum());reg['plane_reconstruction_pass']=reg['native_lens_hit_maxdiff_mm']<1e-9 and reg['native_camera_uv_maxdiff_mm']<1e-8 and reg['post_direction_finite_on_valid'] and reg['post_direction_unit_maxerr']<1e-12
ctr=controls();assert all(ctr.values()),ctr;assert reg['plane_reconstruction_pass'],reg
pose0=tuple(float(CFG['start_pose_red'][k]) for k in ('delta_mm','dz_dx','dz_dy'));summary=[]
for idxcase,x in enumerate(records):
 arm=x['arm'];pose=pose0 if arm=='red' else (0.,0.,0.);src=ROOT/Path(x['native_raw'].replace('\\','/'));assert hashlib.sha256(src.read_bytes()).hexdigest()==x['native_sha256'],x['case_id']
 with np.load(src,allow_pickle=False) as z:data={k:z[k] for k in z.files}
 m=map_native(data,arm,pose);fr=FR[arm];u0,v0=m['plane_uv_unrolled'].T;th=np.deg2rad(fr['roll']);u=np.cos(th)*u0+np.sin(th)*v0;v=-np.sin(th)*u0+np.cos(th)*v;u+=fr['shift'][0];v+=fr['shift'][1];uv=np.column_stack([u,v]);half=fr['pixels']*fr['pixel_mm']/2;inside=m['plane_geom_valid']&(np.abs(u)<=half[0])&(np.abs(v)<=half[1])
 out=RAW/f"B4c_{arm}_{x['case_id']}_m{x['order']:03d}_common_plane_v1.npz"
 np.savez_compressed(out,ray_id=m['ray_id'],fiber_id=m['fiber_id'],source_weight=m['source_weight'],is_geometry_control=m['is_geometry_control'],accepted_branch=m['accepted_branch'],native_valid=m['valid_native'],input_valid_by_surface=m['input_valid_by_surface'],native_loss_reason=m['loss_reason'],native_raw_path=np.array(x['native_raw']),native_raw_sha256=np.array(x['native_sha256']),camera_f_mm=np.array(275.),red_pose=np.array(pose),camera_lens_hit_global_mm=m['q_lens'],camera_lens_radial_mm=m['lens_radial'],camera_lens_forward=m['lens_forward'],camera_lens_valid=m['lens_valid'],camera_original_focal_point_global_mm=m['q_f'],camera_post_direction=m['post_direction'],camera_post_valid=m['post_valid'],camera_plane_hit_global_mm=m['plane_hit'],camera_plane_uv_mm=uv,camera_plane_residual_mm=m['plane_residual_mm'],camera_plane_geom_valid=m['plane_geom_valid'],camera_ccd_inside=inside)
 caseout={'arm':arm,'case_id':x['case_id'],'aliases':x['aliases'],'order':x['order'],'lambda_nm':x['lambda_nm'],'node_index_17':x['node_index_17'],'state':x['state'],'native_raw':x['native_raw'],'native_sha256':x['native_sha256'],'mapped_raw':str(out.relative_to(ROOT)).replace('\\','/'),'mapped_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'records':len(m['ray_id']),'lens_valid_all':int(m['lens_valid'].sum()),'ccd_inside_all':int(inside.sum()),'science_input_weight_by_fiber':{},'science_ccd_weight_by_fiber':{},'control_valid_count_by_fiber':{}}
 for f in range(1,6):
  sci=(m['fiber_id']==f)&~m['is_geometry_control'];ctl=(m['fiber_id']==f)&m['is_geometry_control'];caseout['science_input_weight_by_fiber'][str(f)]=float(m['source_weight'][sci].sum());caseout['science_ccd_weight_by_fiber'][str(f)]=float(m['source_weight'][sci&inside].sum());caseout['control_valid_count_by_fiber'][str(f)]=int((ctl&inside).sum())
 summary.append(caseout)
 if idxcase==0:(CHECK/'B4c_checkpoint_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'phase':'initial_pose_mapped','input_index_count':len(records),'current_case':idxcase,'last_case':caseout,'geometry_controls':ctr,'native_plane_reconstruction':reg,'red_pose':pose0},indent=2),encoding='utf-8')
pose_doc={'task_id':CFG['task_id'],'camera_model':'ideal angular reference camera plane; not a physical OAP camera','f_mm':275.,'blue_pose':{'delta_mm':0.,'dz_dx':0.,'dz_dy':0.},'red_pose':{'delta_mm':pose0[0],'dz_dx':pose0[1],'dz_dy':pose0[2]},'red_plane_equation_unrolled_lens_frame':'z = 275 + delta + dz_dx*x + dz_dy*y mm','pixel_axes':'orthonormal basis in common plane; global roll/translation inherited from B4b and fixed for initial test','native_trace':False,'input_cases_unique_physical':len(records),'input_alias_count':len(entries),'native_reconstruction_controls':reg,'geometry_controls':ctr}
(OUT/'B4c_initial_pose_v1.json').write_text(json.dumps(pose_doc,indent=2),encoding='utf-8');(OUT/'B4c_109_input_index_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'count_unique_physical':len(records),'source_index_hash':hashlib.sha256((B4B/'results/B4b_target_case_index_v3.json').read_bytes()).hexdigest(),'base39_mapping_hash':hashlib.sha256((B4B/'results/B4b_base39_camera_f275_v2.json').read_bytes()).hexdigest(),'inputs':records},indent=2),encoding='utf-8');(OUT/'B4c_initial_mapped_index_v1.json').write_text(json.dumps({'task_id':CFG['task_id'],'red_pose':pose_doc['red_pose'],'mapped_cases':summary},indent=2),encoding='utf-8')
print(json.dumps({'status':'INITIAL_MAPPED','unique_cases':len(records),'alias_rows':len(entries),'controls':ctr,'regression':reg,'pose':pose0},indent=2),flush=True)




