from __future__ import annotations
import csv, hashlib, json, math, sys, time, warnings
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from optiland.rays import RealRays
ROOT=Path(__file__).resolve().parents[4]; TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1'; HERE=TASK_ROOT/'route_B'; BASE=TASK_ROOT/'mother/executor'
sys.path.insert(0,str(HERE)); sys.path.insert(0,str(BASE))
import run_routeB_native_v3 as B
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01_B'
SURFACE_NAMES=['branch_input','echelle','prism_entry','prism_exit','camera_OAP','CCD']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def unit(a):
 a=np.asarray(a,float); n=np.linalg.norm(a,axis=-1,keepdims=True); return np.divide(a,n,out=np.full_like(a,np.nan),where=n>0)
def line_oap_hit(a,b,ctx,include_endpoint=False):
 a=np.asarray(a,float); b=np.asarray(b,float); seg=b-a; Bm=np.asarray(ctx['B'],float); loc=(Bm.T@(a-np.asarray(ctx['vertex_design'],float)).T).T; dl=(Bm.T@seg.T).T; f=float(ctx['f'])
 aa=-(dl[:,0]**2+dl[:,1]**2)/(4*f); bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*f); cc=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*f)
 disc=bb*bb-4*aa*cc; sq=np.sqrt(np.maximum(disc,0)); r1=np.divide(-bb-sq,2*aa,out=np.full(len(a),np.nan),where=np.abs(aa)>1e-14); r2=np.divide(-bb+sq,2*aa,out=np.full(len(a),np.nan),where=np.abs(aa)>1e-14); lin=np.abs(aa)<=1e-14; rl=np.divide(-cc,bb,out=np.full(len(a),np.nan),where=np.abs(bb)>1e-14)
 eps=0.0 if include_endpoint else 1e-8; candidates=np.stack([r1,r2,rl],axis=1); valid=(disc>=0)[:,None]&np.isfinite(candidates)&(candidates>=eps)&(candidates<=1.0-eps); candidates[:,2]=np.where(lin,rl,np.nan); valid[:,2]=lin&np.isfinite(rl)&(rl>=eps)&(rl<=1.0-eps); candidates[:,:2]=np.where(lin[:,None],np.nan,candidates[:,:2]); valid[:,:2]&=~lin[:,None]
 t=np.min(np.where(valid,candidates,np.inf),axis=1); good=np.isfinite(t); t=np.where(good,t,np.nan); hit=loc+t[:,None]*dl; radial=(hit[:,0]-25.0)**2+hit[:,1]**2; good &= radial<=12.5**2+1e-10
 return good,t

def plane_hit(a,b,center,normal,basis,half_u,half_v):
 a=np.asarray(a,float);b=np.asarray(b,float);seg=b-a;den=seg@normal;t=np.divide((center-a)@normal,den,out=np.full(len(a),np.nan),where=np.abs(den)>1e-14);h=a+t[:,None]*seg;uv=(h-center)@basis[:,:2];ok=np.isfinite(t)&(t>1e-8)&(t<1-1e-8)&(np.abs(uv[:,0])<=half_u+1e-9)&(np.abs(uv[:,1])<=half_v+1e-9)
 return ok,t

def component_models(ctx,transforms):
 H=ctx['H']; model=B.N.screen.build_model(ctx['P'],ctx['F'],ctx['mat'],65,ctx['faces'],ctx['camera'],ctx['detector']); B.N.screen.add_detector(model,ctx['F'],ctx['detector']); names=['echelle','prism_entry','prism_exit','camera_OAP','CCD']; radii=[32.016,32.016,32.016,34.0,27.052];out={}
 for ch,tr in transforms.items():
  Q=np.asarray(tr['Q']);t=np.asarray(tr['t']);els=[]
  for idx,(name,rad) in enumerate(zip(names,radii),start=1):
   s=model.surfaces[idx]
   if name=='camera_OAP': center=np.asarray(ctx['camera']['patch_center_design_mm'],float)
   elif name=='CCD': center=np.asarray(ctx['detector']['center_design_mm'],float)
   else:
    tt,_=s.geometry.cs.get_effective_transform();center=H@np.asarray(tt,float)
   els.append({'name':name,'surface':s,'center_global':t+Q@center,'radius':float(rad),'surface_index':idx})
  out[ch]=els
 return out

def closest_segment_sphere(a,b,c,r):
 a=np.asarray(a,float);b=np.asarray(b,float);finite=np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);v=b-a;vv=np.sum(v*v,axis=1);t=np.divide(np.sum((c-a)*v,axis=1),vv,out=np.zeros(len(a)),where=vv>1e-18);t=np.clip(t,0,1);d=a+t[:,None]*v-c;return finite&(np.sum(d*d,axis=1)<=(r+1e-7)**2)

def exact_surface_hit(surface,p0,p1,Q,t,H,wavelength_nm,candidate):
 p0=np.asarray(p0,float);p1=np.asarray(p1,float);candidate=np.asarray(candidate,bool);finite=np.isfinite(p0).all(axis=1)&np.isfinite(p1).all(axis=1);inds=np.where(candidate&finite)[0];out=np.zeros(len(p0),bool);frac=np.full(len(p0),np.nan)
 if not len(inds): return out,frac
 v=p1[inds]-p0[inds];length=np.linalg.norm(v,axis=1);oklen=length>1e-10;inds=inds[oklen];v=v[oklen];length=length[oklen]
 if not len(inds): return out,frac
 d=unit(v);pm=(p0[inds]-np.asarray(t))@np.asarray(Q);dm=d@np.asarray(Q);po=pm@np.asarray(H);do=dm@np.asarray(H)
 rays=RealRays(x=po[:,0].copy(),y=po[:,1].copy(),z=po[:,2].copy(),L=do[:,0].copy(),M=do[:,1].copy(),N=do[:,2].copy(),intensity=np.ones(len(inds)),wavelength=np.full(len(inds),float(wavelength_nm)/1000.0))
 surface.geometry.cs.localize(rays);dist=np.asarray(surface.geometry.distance(rays),float).reshape(-1);hx=np.asarray(rays.x)+dist*np.asarray(rays.L);hy=np.asarray(rays.y)+dist*np.asarray(rays.M);inside=np.isfinite(dist)&(dist>1e-7)&(dist<length-1e-7)
 if surface.aperture is not None:
  inside &= np.asarray(surface.aperture.contains(hx,hy),bool)
 out[inds]=inside;frac[inds]=np.divide(dist,length,out=np.full(len(inds),np.nan),where=length>0);return out,frac

def condition_controls(ctx,scene,files,transforms,els):
 # Control 1: known accepted mother OAP rays; extend past the real surface so its hit is interior.
 src=np.asarray(scene['source_position_design_mm']); mh=np.asarray(scene['mirror_hit_design_mm']); d=unit(mh-src); acc=np.asarray(scene['weight_after_oap'])>0; hit,t=line_oap_hit(src,mh+d*1.0,ctx)
 if int((hit&acc).sum())!=int(acc.sum()): raise RuntimeError(f'OAP positive control failed: {int((hit&acc).sum())}/{int(acc.sum())}')
 # Control 2: known native echelle segment; extend 1 mm beyond its true endpoint. Reverse direction must not count.
 z=np.load(files[0],allow_pickle=False); ch=str(z['channel'].item()); p=np.asarray(z['position_global_mm']); Q=np.asarray(z['branch_global_transform_R']); tr=transforms[ch]; t=np.asarray(z['branch_global_translation_mm']); seg=unit(p[:,1]-p[:,0]); alive=np.asarray(z['weight_by_surface'][:,0])>0; pext=p[:,1]+seg*1.0
 hf,ff=exact_surface_hit(els[ch][0]['surface'],p[:,0],pext,tr['Q'],t,ctx['H'],float(z['wavelength_nm']),alive)
 hr,fr=exact_surface_hit(els[ch][0]['surface'],p[:,1],p[:,0]-seg*1.0,tr['Q'],t,ctx['H'],float(z['wavelength_nm']),alive)
 expected=int(alive.sum())
 if int(hf.sum())!=expected or int(hr.sum())!=0: raise RuntimeError(f'cross-surface controls failed: forward {int(hf.sum())}/{expected}, reverse {int(hr.sum())}')
 return {'mother_OAP_known_segment_hits':int((hit&acc).sum()),'mother_OAP_accepted_rays':int(acc.sum()),'native_echelle_positive_control_hits':int(hf.sum()),'native_echelle_expected':expected,'reverse_negative_control_hits':int(hr.sum())}

def run():
 ctx,scene=B.make_context_and_scene(); sp=B.splitter_specs(ctx,'wide'); trs={ch:B.fixed_channel_transform(ctx,ch,'wide') for ch in ['UV','MID','RED']}; els=component_models(ctx,trs); files=sorted((HERE/'raw').glob('routeB_wide_*_m*_wl*_v2.npz'))
 if len(files)!=1628: raise RuntimeError(f'expected 1628 v2 native raws, found {len(files)}')
 controls=condition_controls(ctx,scene,files,trs,els); outdir=HERE/'results'/'collision_overlays_v2';outdir.mkdir(parents=True,exist_ok=True)
 summary={'task_id':TASK,'version':'global_path_audit_v2','layout':'wide','status':'RUNNING','raw_files':len(files),'ray_condition_histories':0,'surface_hit_events':{},'unique_ray_condition_hits_by_obstruction':{},'first_loss_ray_conditions_by_stage':{},'first_loss_reasons':{},'alive_segment_tests':0,'dead_or_nonfinite_segment_excluded':0,'overlay_checks':{'lossstage_column_errors':0,'previous_stage_changed_entries':0},'native_surface_controls':controls,'d1_d2_nominal_response':'geometry bookkeeping only; actual coatings unmodeled','by_channel':{},'raw_condition_hashes':[],'weight_identity_max_abs_error':0.0}
 rows=[];powerrows=[];t0=time.time()
 def record_hit(key,mask,first,stage,reason,distfrac=None):
  n=int(mask.sum());summary['surface_hit_events'][key]=summary['surface_hit_events'].get(key,0)+n
  if key not in unique_masks: unique_masks[key]=np.zeros(nr,bool)
  unique_masks[key]|=mask
  fresh=mask&(first==99)
  if np.any(fresh): first[fresh]=stage;first_reason[fresh]=reason
 with threadpool_limits(limits=1):
  for file_index,path in enumerate(files,1):
   z=np.load(path,allow_pickle=False);ch=str(z['channel'].item());wl=float(z['wavelength_nm']);m=int(z['order']);li=int(z['lambda_index']);Q=np.asarray(z['branch_global_transform_R']);t=np.asarray(z['branch_global_translation_mm']);wg=np.asarray(z['weight_by_surface'],float);pos=np.asarray(z['position_global_mm'],float);fid=np.asarray(z['fiber_id']);nr=len(fid);alive=np.asarray(z['alive_by_surface'],bool);frac=float(z['route_nominal_split_fraction']);w0=np.asarray(z['route_input_weight_full_NA'],float);d1=np.asarray(z['splitter_D1_alive'],bool);d2=np.asarray(z['splitter_D2_alive'],bool);stage_first=np.full(nr,99,np.int8);first_reason=np.full(nr,'none',dtype='U64');unique_masks={}
   summary['ray_condition_histories']+=nr;summary['raw_condition_hashes'].append({'file':path.name,'sha256':sha(path)}); summary['weight_identity_max_abs_error']=max(summary['weight_identity_max_abs_error'],float(np.max(np.abs(wg[:,0]-w0*frac*d1*(d2 if ch in ('MID','RED') else 1)))))
   channel=summary['by_channel'].setdefault(ch,{'conditions':0,'live_source_weight_by_fiber':[0.0]*5,'D1_alive_hits':0,'D2_alive_hits':0,'CCD_before_overlay_weight_by_fiber':[0.0]*5,'CCD_after_overlay_weight_by_fiber':[0.0]*5,'CCD_inside_before_overlay_by_fiber':[0.0]*5,'CCD_inside_after_overlay_by_fiber':[0.0]*5,'d2_corrected_weight_by_fiber':[0.0]*5})
   channel['conditions']+=1
   # Stage 0 consists of real global path from the common OAP exit to each finite splitter.
   split1=np.asarray(z['splitter_D1_position_global_mm'],float);split2=np.asarray(z['splitter_D2_position_global_mm'],float);mirror=np.asarray(scene['mirror_hit_design_mm'],float)
   pre_segments=[('common_OAP_to_D1',mirror,split1,(w0>0)&d1)]
   if ch in ('MID','RED'): pre_segments.append(('D1_to_D2',split1,split2,d1&d2))
   mod_in=pos[:,0]
   post_split=split1 if ch=='UV' else split2
   if np.isfinite(post_split).all() and np.isfinite(mod_in).all() and np.max(np.linalg.norm(post_split-mod_in,axis=1))>1e-6:
    pre_segments.append(('splitter_to_module_input',post_split,mod_in,(w0>0)&d1&(d2 if ch in ('MID','RED') else True)))
   for segname,a,b,live0 in pre_segments:
    finite=np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);live=live0&finite;summary['alive_segment_tests']+=int(live.sum());summary['dead_or_nonfinite_segment_excluded']+=int((~live).sum())
    if not np.any(live): continue
    for other in ['UV','MID','RED']:
     if other==ch: continue
     for el in els[other]:
      cand=live&closest_segment_sphere(a,b,el['center_global'],el['radius'])
      h,tf=exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,cand)
      key=f'{ch}_path_before_module->{other}:{el["name"]}';record_hit(key,h,stage_first,0,'prebranch_'+key,tf)
   # Count real D1/D2 plate re-hits, shared entrance OAP intersections, and cross-channel objects on live module segments.
   for j in range(pos.shape[1]-1):
    a=pos[:,j];b=pos[:,j+1];finite=np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);live=alive[:,j]&finite;summary['alive_segment_tests']+=int(live.sum());summary['dead_or_nonfinite_segment_excluded']+=int((~live).sum())
    if not np.any(live): continue
    oh,ot=line_oap_hit(a,b,ctx);oh&=live;record_hit(f'{ch}:shared_entrance_OAP',oh,stage_first,j+1,'shared_entrance_OAP',ot)
    for name,center,norm in [('D1',sp['center1'],sp['n1']),('D2',sp['center2'],sp['n2'])]:
     basis=B.frame_for_plane(norm,sp['d0'])
     for dz in (0.0,1.05):
      ph,pt=plane_hit(a,b,center+dz*norm,norm,basis,35.6/2,25.2/2);ph&=live;record_hit(f'{ch}:{name}_rehit',ph,stage_first,j+1,f'{name}_revisit',pt)
    for other in ['UV','MID','RED']:
     if other==ch: continue
     for el in els[other]:
      cand=live&closest_segment_sphere(a,b,el['center_global'],el['radius'])
      h,tf=exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,cand)
      record_hit(f'{ch}_path->{other}:{el["name"]}',h,stage_first,j+1,f'foreign_{other}_{el["name"]}',tf)
   # Correct overlay: loss_stage=k is before module surface k, hence zero stage columns k..end.
   wc=wg.copy();original=wg.copy()
   for k in range(6): wc[stage_first==k,k:]=0.0
   for k in range(6):
    bad= (stage_first==k)
    if np.any(bad):
     summary['overlay_checks']['lossstage_column_errors']+=int(np.count_nonzero(wc[bad,k:]!=0))
     summary['overlay_checks']['previous_stage_changed_entries']+=int(np.count_nonzero(wc[bad,:k]!=original[bad,:k]))
   if np.any(stage_first<99): np.savez_compressed(outdir/(path.stem+'_overlay_v2.npz'),task_id=np.asarray(TASK),raw_file=np.asarray(path.name),raw_sha256=np.asarray(sha(path)),first_loss_stage=stage_first,first_loss_reason=first_reason,weight_by_surface_before=wg,weight_by_surface_after=wc)
   for st in np.unique(stage_first):
    if st<99: summary['first_loss_ray_conditions_by_stage'][str(int(st))]=summary['first_loss_ray_conditions_by_stage'].get(str(int(st)),0)+int(np.sum(stage_first==st))
   for r in np.unique(first_reason):
    if r!='none': summary['first_loss_reasons'][str(r)]=summary['first_loss_reasons'].get(str(r),0)+int(np.sum(first_reason==r))
   d2_eff=w0*frac*d1*(d2 if ch in ('MID','RED') else 1); channel['D1_alive_hits']+=int(d1.sum());channel['D2_alive_hits']+=int(d2.sum());channel['d2_corrected_weight_by_fiber']=[channel['d2_corrected_weight_by_fiber'][i]+float(d2_eff[fid==i+1].sum()) for i in range(5)]
   ins=np.asarray(z['ccd_inside'],bool); posccd=(wg[:,-1]>0)&ins; posccd2=(wc[:,-1]>0)&ins
   for fi in range(1,6):
    sel=fid==fi;channel['live_source_weight_by_fiber'][fi-1]+=float(w0[sel].sum()*frac);channel['CCD_before_overlay_weight_by_fiber'][fi-1]+=float(np.sum(wg[sel,-1]*ins[sel]));channel['CCD_after_overlay_weight_by_fiber'][fi-1]+=float(np.sum(wc[sel,-1]*ins[sel]));channel['CCD_inside_before_overlay_by_fiber'][fi-1]+=int(posccd[sel].sum());channel['CCD_inside_after_overlay_by_fiber'][fi-1]+=int(posccd2[sel].sum())
    # Per-condition stage rows preserve the complete-NA denominator and corrected D2 gate.
    for fi in range(1,6):
     sel=fid==fi
     for si,name in enumerate(SURFACE_NAMES): powerrows.append({'raw_file':path.name,'channel':ch,'order':m,'lambda_index':li,'wavelength_nm':wl,'fiber_id':fi,'surface_index':si,'surface':name,'nominal_fraction_geometry_only':frac,'full_NA_source_weight':float(np.sum(z['input_weight_full_NA'][sel])),'D1_alive':int(d1[sel].sum()),'D2_alive':int(d2[sel].sum()) if ch in ('MID','RED') else 'not_used','D2_corrected_routed_weight':float(d2_eff[sel].sum()),'native_weight_before_global_overlay':float(np.sum(wg[sel,si])),'weight_after_global_overlay':float(np.sum(wc[sel,si])),'inside_CCD_weight_after_overlay':float(np.sum(wc[sel,-1]*ins[sel])) if si==5 else ''})
   if file_index%100==0: print(json.dumps({'event':'audit_progress','files_done':file_index,'files_total':len(files),'elapsed_s':time.time()-t0,'first_losses':sum(summary['first_loss_ray_conditions_by_stage'].values())}),flush=True)
   del z
  for key,mask in unique_masks.items(): summary['unique_ray_condition_hits_by_obstruction'][key]=int(mask.sum())
  summary['status']='COMPLETE';summary['elapsed_s']=time.time()-t0;summary['overlay_checks']['passed']=summary['overlay_checks']['lossstage_column_errors']==0 and summary['overlay_checks']['previous_stage_changed_entries']==0
  summary['cross_channel_hit_events']=sum(v for k,v in summary['surface_hit_events'].items() if 'foreign_' in k or '->' in k)
  summary['first_loss_ray_condition_total']=sum(summary['first_loss_ray_conditions_by_stage'].values())
  summary['route_power_scope']='Geometric split fractions only; coatings/material response absent. D1/D2 aperture and native module stops plus audited global geometric blockers applied. Fractions are not coating efficiency.'
  (HERE/'results'/'global_path_audit_summary_v2.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
  with (HERE/'results'/'global_path_collision_conditions_v2.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=['raw_file','channel','order','lambda_index','wavelength_nm','first_loss_stage','first_loss_reason','ray_condition_count']);w.writeheader()
   for path in files:
    mp=outdir/(path.stem+'_overlay_v2.npz')
    if mp.exists():
     q=np.load(mp,allow_pickle=False);st=q['first_loss_stage'];rs=q['first_loss_reason'];z=np.load(path,allow_pickle=False);ch=str(z['channel'].item())
     for stage in np.unique(st):
      for reason in np.unique(rs[st==stage]):
       if stage<99 and reason!='none':w.writerow({'raw_file':path.name,'channel':ch,'order':int(z['order']),'lambda_index':int(z['lambda_index']),'wavelength_nm':float(z['wavelength_nm']),'first_loss_stage':int(stage),'first_loss_reason':str(reason),'ray_condition_count':int(np.sum((st==stage)&(rs==reason)))})
  with (HERE/'results'/'surface_power_global_audit_v2.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(powerrows[0]));w.writeheader();w.writerows(powerrows)
  print(json.dumps({'event':'audit_complete','raw_files':len(files),'histories':summary['ray_condition_histories'],'controls':controls,'surface_hit_events':summary['surface_hit_events'],'unique_ray_condition_hits':summary['unique_ray_condition_hits_by_obstruction'],'first_loss_by_stage':summary['first_loss_ray_conditions_by_stage'],'overlay_checks':summary['overlay_checks'],'weight_identity_max_abs_error':summary['weight_identity_max_abs_error'],'elapsed_s':summary['elapsed_s']},ensure_ascii=False),flush=True)
 return summary
if __name__=='__main__': run()
