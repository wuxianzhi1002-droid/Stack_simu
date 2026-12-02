from __future__ import annotations
import csv,json,sys,time,hashlib
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[4];TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1';HERE=TASK_ROOT/'route_B';BASE=TASK_ROOT/'mother/executor'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE))
import run_routeB_native_v3 as B
from optiland.rays import RealRays
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01_B'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(a):
 a=np.asarray(a,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def line_oap_hit(a,b,ctx):
 seg=b-a;f=float(ctx['f']);BT=ctx['B'].T;loc=(BT@(a-ctx['vertex_design']).T).T;dl=(BT@seg.T).T
 aa=-(dl[:,0]**2+dl[:,1]**2)/(4*f);bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*f);cc=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*f)
 disc=bb*bb-4*aa*cc;valid=disc>=0;root=np.full(len(a),np.nan);sq=np.sqrt(np.maximum(disc,0));r1=np.divide(-bb-sq,2*aa,out=np.full(len(a),np.nan),where=np.abs(aa)>1e-14);r2=np.divide(-bb+sq,2*aa,out=np.full(len(a),np.nan),where=np.abs(aa)>1e-14)
 lin=np.abs(aa)<=1e-14;rlin=np.divide(-cc,bb,out=np.full(len(a),np.nan),where=np.abs(bb)>1e-14);r1=np.where(lin,r1,r1);r2=np.where(lin,r2,r2)
 root=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,rroot:=np.where((rlin>1e-8)&(rlin<1-1e-8),rlin,np.nan)))
 hit=loc+root[:,None]*dl;ap=((hit[:,0]-25.0)**2+hit[:,1]**2)<=12.5**2+1e-10
 return np.isfinite(root)&ap,root,hit

def plane_hit(a,b,center,normal,basis,half_u,half_v):
 seg=b-a;den=seg@normal;t=np.divide((center-a)@normal,den,out=np.full(len(a),np.nan),where=np.abs(den)>1e-14);h=a+t[:,None]*seg;uv=(h-center)@basis[:,:2];inside=(np.abs(uv[:,0])<=half_u+1e-9)&(np.abs(uv[:,1])<=half_v+1e-9);ok=np.isfinite(t)&(t>1e-8)&(t<1-1e-8)&inside
 return ok,t,uv

def component_models(ctx,transforms):
 H=ctx['H'];model=B.N.screen.build_model(ctx['P'],ctx['F'],ctx['mat'],65,ctx['faces'],ctx['camera'],ctx['detector']);B.N.screen.add_detector(model,ctx['F'],ctx['detector'])
 names=['echelle','prism_entry','prism_exit','camera_OAP','CCD'];radii=[32.016,32.016,32.016,34.0,27.052]
 out={}
 for ch,tr in transforms.items():
  Q=np.asarray(tr['Q']);t=np.asarray(tr['t']);els=[]
  for idx,(name,rad) in enumerate(zip(names,radii),start=1):
   s=model.surfaces[idx]
   if name=='camera_OAP': center=np.asarray(ctx['camera']['patch_center_design_mm'],float)
   elif name=='CCD': center=np.asarray(ctx['detector']['center_design_mm'],float)
   else:
    tt,rr=s.geometry.cs.get_effective_transform();center=H@np.asarray(tt,float)
   center_g=t+Q@center
   els.append({'name':name,'surface':s,'center_local_design':center,'center_global':center_g,'radius':float(rad),'surface_index':idx})
  out[ch]=els
 return out

def closest_segment_sphere(a,b,c,r):
 v=b-a;vv=np.sum(v*v,axis=1);t=np.divide(np.sum((c-a)*v,axis=1),vv,out=np.zeros(len(a)),where=vv>1e-18);t=np.clip(t,0,1);d=a+t[:,None]*v-c;return np.sum(d*d,axis=1)<=(r+1e-7)**2

def exact_surface_hit(surface,p0,p1,Q,t,H,wavelength_nm,candidate):
 inds=np.where(candidate)[0]
 if not len(inds):return np.zeros(len(p0),bool)
 v=p1[inds]-p0[inds];length=np.linalg.norm(v,axis=1);d=unit(v);pmod=(p0[inds]-t)@Q;dmod=d@Q;popt=pmod@H;dopt=dmod@H
 rays=RealRays(x=popt[:,0],y=popt[:,1],z=popt[:,2],L=dopt[:,0],M=dopt[:,1],N=dopt[:,2],intensity=np.ones(len(inds)),wavelength=np.full(len(inds),float(wavelength_nm)/1000.))
 surface.geometry.cs.localize(rays)
 dist=np.asarray(surface.geometry.distance(rays),float).reshape(-1)
 hitx=np.asarray(rays.x)+dist*np.asarray(rays.L);hity=np.asarray(rays.y)+dist*np.asarray(rays.M);hitz=np.asarray(rays.z)+dist*np.asarray(rays.N)
 test=RealRays(x=hitx,y=hity,z=hitz,L=np.asarray(rays.L),M=np.asarray(rays.M),N=np.asarray(rays.N),intensity=np.ones(len(inds)),wavelength=np.full(len(inds),float(wavelength_nm)/1000.))
 if surface.aperture is not None:surface.aperture.clip(test)
 hit=np.isfinite(dist)&(dist>1e-7)&(dist<length-1e-7)&(np.asarray(test.i)>0)
 out=np.zeros(len(p0),bool);out[inds]=hit;return out

def run():
 ctx,scene=B.make_context_and_scene();sp=B.splitter_specs(ctx,'wide');trs={ch:B.fixed_channel_transform(ctx,ch,'wide') for ch in ['UV','MID','RED']};els=component_models(ctx,trs)
 files=sorted((HERE/'raw').glob('routeB_wide_*_m*_wl*_v2.npz'));assert len(files)==1628,f'expected 1628 raw, found {len(files)}'
 summary={'task_id':TASK,'status':'COMPLETE','layout':'wide','raw_files':len(files),'ray_histories':0,'input_hashes':{},'phantom_local_OAP_masks':0,'actual_shared_OAP_hits':0,'D1_rehits':0,'D2_rehits':0,'cross_channel_exact_hits':{},'cross_channel_broadphase_candidates':{},'first_loss_stage_counts':{},'by_channel':{},'component_pair_sphere_clearance_mm':{},'raw_condition_hashes':[]}
 # Compare aperture-bounded element envelopes across channels; overlapping bounding spheres are conservatively flagged for exact ray tests.
 for i,a in enumerate(['UV','MID','RED']):
  for b in ['UV','MID','RED'][i+1:]:
   pairs=[]
   for ea in els[a]:
    for eb in els[b]:pairs.append((np.linalg.norm(ea['center_global']-eb['center_global'])-ea['radius']-eb['radius'],ea['name'],eb['name']))
   q=min(pairs);summary['component_pair_sphere_clearance_mm'][f'{a}__{b}']={'minimum_surface_aperture_bounding_sphere_clearance_mm':float(q[0]),'pair':[q[1],q[2]],'interpretation':'Positive excludes intersection between the modeled clear-aperture envelopes; mechanical housings remain unsized.'}
 collision_rows=[];perfiber={};t0=time.time()
 with threadpool_limits(limits=1):
  for fi,path in enumerate(files,1):
   z=np.load(path,allow_pickle=False);ch=str(z['channel'].item());wl=float(z['wavelength_nm']);Q=np.asarray(z['branch_global_transform_R'],float);t=np.asarray(z['branch_global_translation_mm'],float);active=np.asarray(z['weight_by_surface'][:,0])>0;wg=np.asarray(z['weight_by_surface'],float);pos=np.asarray(z['position_global_mm'],float);split1=np.asarray(z['splitter_D1_position_global_mm'],float);split2=np.asarray(z['splitter_D2_position_global_mm'],float)
   summary['ray_histories']+=len(active);summary['phantom_local_OAP_masks']+=int(np.asarray(z['entrance_OAP_return_intersection']).sum());summary['raw_condition_hashes'].append({'file':path.name,'sha256':sha(path)})
   lossstage=np.full(len(active),99,dtype=np.int8);reason=np.full(len(active),'none',dtype='U24');perch=summary['by_channel'].setdefault(ch,{'conditions':0,'source_weight':np.zeros(5).tolist(),'D1_miss_rays':0,'D2_miss_rays':0,'inside_CCD':0,'out_of_CCD':0})
   perch['conditions']+=1;fid=np.asarray(z['fiber_id']);fraction=float(z['route_nominal_split_fraction']);
   # Actual shared entrance OAP, and both fixed dichroic plates, checked on every segment after the final splitter.
   for j in range(pos.shape[1]-1):
    a=pos[:,j];b=pos[:,j+1]
    ohit,ot,oloc=line_oap_hit(a,b,ctx);ohit&=active
    if np.any(ohit):summary['actual_shared_OAP_hits']+=int(ohit.sum());upd=ohit&(j+1<lossstage);lossstage[upd]=j+1;reason[upd]='shared_entrance_OAP'
    for sn,center,norm in [('D1',sp['center1'],sp['n1']),('D2',sp['center2'],sp['n2'])]:
     basis=B.frame_for_plane(norm,sp['d0'])
     for dz in [0.0,1.05]:
      ok,_,_=plane_hit(a,b,center+dz*norm,norm,basis,35.6/2,25.2/2);ok&=active
      if np.any(ok):
       summary[f'{sn}_rehits']+=int(ok.sum());upd=ok&(j+1<lossstage);lossstage[upd]=j+1;reason[upd]=f'{sn}_revisit'
   # Full source path between the three modules. Ray segments are tested against all foreign channel surfaces using a bounding-sphere broad phase then native geometry/aperture intersection.
   channel_hit_counts={};channel_candidate_counts={}
   # Check branch path and incoming common path to both splitters against every other module surface.
   path_segments=[]
   if ch in ['MID','RED']:
    path_segments.extend([(np.asarray(scene['mirror_hit_design_mm']),split1,'common_OAP_to_D1'),(split1,split2,'D1_to_D2')])
   else:
    path_segments.append((np.asarray(scene['mirror_hit_design_mm']),split1,'common_OAP_to_D1'))
   path_segments.extend([(pos[:,j],pos[:,j+1],f'module_{j}') for j in range(pos.shape[1]-1)])
   for other in ['UV','MID','RED']:
    if other==ch:continue
    for el in els[other]:
     ncan=0;nhit=0
     for si,(a,b,segname) in enumerate(path_segments):
      cand=closest_segment_sphere(a,b,el['center_global'],el['radius']);ncan+=int(cand.sum())
      if not np.any(cand):continue
      hit=exact_surface_hit(el['surface'],a,b,np.asarray(trs[other]['Q']),np.asarray(trs[other]['t']),ctx['H'],wl,cand);hit&=active;nhit+=int(hit.sum())
      if segname.startswith('module_'):
       j=int(segname.split('_')[-1]);upd=hit&(j+1<lossstage);lossstage[upd]=j+1;reason[upd]=f'foreign_{other}_{el["name"]}'
      elif np.any(hit):
       # Pre-branch obstruction prevents any route energy reaching its splitter.
       upd=hit&(lossstage==99);lossstage[upd]=0;reason[upd]=f'prebranch_{other}_{el["name"]}'
     key=f'{other}:{el["name"]}';channel_candidate_counts[key]=ncan;channel_hit_counts[key]=nhit
     summary['cross_channel_broadphase_candidates'][key]=summary['cross_channel_broadphase_candidates'].get(key,0)+ncan
     summary['cross_channel_exact_hits'][key]=summary['cross_channel_exact_hits'].get(key,0)+nhit
   # Apply only physical global blockers as an output overlay; preserve native raw rays and all v2 attempts.
   wc=wg.copy()
   for st in range(wg.shape[1]):wc[lossstage<=st,:] if False else None
   for k in range(1,wg.shape[1]):wc[lossstage<k,k:]=0.0
   # stage==0 is a prebranch blocker; stage k means after the prior surface and before surface k.
   if np.any(lossstage<99):
    mpath=HERE/'results'/'collision_overlays';mpath.mkdir(parents=True,exist_ok=True);mp=mpath/(path.stem+'_global_mask_v1.npz')
    np.savez_compressed(mp,task_id=np.asarray(TASK),raw_file=np.asarray(path.name),loss_stage=lossstage,loss_reason=reason,weight_by_surface_corrected=wc,raw_sha256=np.asarray(sha(path)))
   lost={str(st):int(np.sum(lossstage==st)) for st in np.unique(lossstage) if st<99}
   for st,n in lost.items():summary['first_loss_stage_counts'][st]=summary['first_loss_stage_counts'].get(st,0)+n
   ccd_inside=np.asarray(z['ccd_inside']);perch['inside_CCD']+=int(ccd_inside.sum());perch['out_of_CCD']+=int(np.sum((wg[:,-1]>0)&~ccd_inside));perch['D1_miss_rays']+=int(np.sum(~np.asarray(z['splitter_D1_alive'])));perch['D2_miss_rays']+=int(np.sum(~np.asarray(z['splitter_D2_alive'])))
   for f in range(1,6):perch['source_weight'][f-1]+=float(np.sum(z['route_input_weight_full_NA'][fid==f])*fraction)
   if np.any(lossstage<99):collision_rows.append({'raw_file':path.name,'channel':ch,'order':int(z['order']),'lambda_index':int(z['lambda_index']),'wavelength_nm':wl,'losses':lost,'loss_reasons':{r:int(np.sum(reason==r)) for r in np.unique(reason) if r!='none'},'mask_file':str(mp.relative_to(HERE))})
   if fi%100==0:print(json.dumps({'event':'audit_progress','files_done':fi,'files_total':len(files),'OAP_hits':summary['actual_shared_OAP_hits'],'cross_hits':sum(summary['cross_channel_exact_hits'].values()),'elapsed_s':time.time()-t0}),flush=True)
  summary['status']='COMPLETE';summary['elapsed_s']=time.time()-t0
  summary['per_channel']={k:{**v,'source_weight':v['source_weight']} for k,v in summary['by_channel'].items()}
  out=HERE/'results'/'global_path_audit_summary_v1.json';out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  with (HERE/'results'/'global_path_collision_conditions_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
   fields=['raw_file','channel','order','lambda_index','wavelength_nm','losses','loss_reasons','mask_file'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(collision_rows)
  print(json.dumps({'event':'audit_complete','files':len(files),'histories':summary['ray_histories'],'actual_shared_OAP_hits':summary['actual_shared_OAP_hits'],'D1_rehits':summary['D1_rehits'],'D2_rehits':summary['D2_rehits'],'cross_channel_hits':sum(summary['cross_channel_exact_hits'].values()),'clearance':summary['component_pair_sphere_clearance_mm'],'elapsed_s':summary['elapsed_s']},ensure_ascii=False,indent=2),flush=True)
 return summary
if __name__=='__main__':run()
