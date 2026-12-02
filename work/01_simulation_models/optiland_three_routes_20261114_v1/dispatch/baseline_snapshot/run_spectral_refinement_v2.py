import sys,json,math,time,hashlib,csv,warnings
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
HERE=Path(__file__).resolve().parent;ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(HERE))
import build_entrance_native_v1 as N
def disk(nr,na,r):return np.asarray([(r*math.sqrt((i+.5)/nr)*math.cos(2*math.pi*j/na),r*math.sqrt((i+.5)/nr)*math.sin(2*math.pi*j/na)) for i in range(nr) for j in range(na)],float)
def prism_mask(ctx,A,Q):
 seg=Q-A;mask=np.zeros(len(A),bool);counts=[]
 for hn,c,e in ctx['faces']:
  hn=N.unit(hn);fu=N.unit(ctx['F']['main']-np.dot(ctx['F']['main'],hn)*hn);fv=N.unit(np.cross(hn,fu));den=seg@hn;tt=np.divide((c-A)@hn,den,out=np.full(len(A),np.inf),where=np.abs(den)>1e-14);p=A+tt[:,None]*seg;ok=(tt>1e-9)&(tt<1-1e-9)&(np.abs((p-c)@fu)<=25)&(np.abs((p-c)@fv)<=20);mask|=ok;counts.append(int(ok.sum()))
 return mask,counts
def build_scene(ctx,cnr,cna,mnr,mna):
 core=disk(cnr,cna,.1);mp=disk(mnr,mna,12.5);mp[:,0]+=25.;ncore=len(core);nm=len(mp);center=np.array([-1.6,-.8,0,.8,1.6]);theta=math.radians(-15);rot=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
 allparts=[];collision_per_fiber=[]
 for f in range(1,6):
  uv=(core+np.array([center[f-1],0]))@rot.T;S0=ctx['source_center_design']+uv[:,0,None]*ctx['source_ex_design']+uv[:,1,None]*ctx['source_ey_design'];S=np.repeat(S0,nm,axis=0);cid=np.repeat(np.arange(ncore,dtype=np.int16),nm);mid=np.tile(np.arange(nm,dtype=np.int32),ncore)
  Q=np.tile(mp,(ncore,1));z=(Q[:,0]**2+Q[:,1]**2)/(4*ctx['f']);qparent=np.column_stack([Q,z]);target=ctx['vertex_design']+(ctx['B']@qparent.T).T
  vec=target-S;r=np.linalg.norm(vec,axis=1);k=vec/r[:,None];cos=k@ctx['source_normal_design'];qx=k@ctx['source_ex_design'];qy=k@ctx['source_ey_design'];inNA=(cos>0)&(qx*qx+qy*qy<=.22**2+1e-13)
  un=np.column_stack([-Q[:,0]/(2*ctx['f']),-Q[:,1]/(2*ctx['f']),np.ones(len(Q))]);sm=(ctx['B'].T@(S-target).T).T;w=np.maximum(cos,0)*np.abs(np.sum(un*sm,axis=1))/(r**3)*math.pi*12.5**2/(math.pi*.22**2*ncore*nm);w*=inNA
  front=N.trace_front(ctx,S,k);oap=front['accepted'];hit=front['mirror_hit_design_mm'];d=front['mirror_output_direction_design']
  b0,c0=prism_mask(ctx,S,hit)
  axis=ctx['si'];ta=np.divide(-hit@axis,d@axis,out=np.full(len(hit),np.nan),where=np.abs(d@axis)>1e-14);gaxis=hit+ta[:,None]*d;ba,c1=prism_mask(ctx,hit,gaxis)
  gn=N.unit(ctx['F']['N']);tg=np.divide(-hit@gn,d@gn,out=np.full(len(hit),np.nan),where=np.abs(d@gn)>1e-14);gactual=hit+tg[:,None]*d;bg,c2=prism_mask(ctx,hit,gactual)
  D=ctx['detector'];dn=N.unit(D['normal_design']);td=np.divide((np.asarray(D['center_design_mm'])-hit)@dn,d@dn,out=np.full(len(hit),np.inf),where=np.abs(d@dn)>1e-14);hd=hit+td[:,None]*d;u=(hd-D['center_design_mm'])@N.unit(D['main_axis_design']);v=(hd-D['center_design_mm'])@N.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.;early=(td>1e-9)&(td<tg-1e-9)&(abs(u)<=half[0])&(abs(v)<=half[1])
  nsrc=ctx['source_normal_design'];tf=np.divide((ctx['source_center_design']-hit)@nsrc,d@nsrc,out=np.full(len(hit),np.inf),where=np.abs(d@nsrc)>1e-14);fh=hit+tf[:,None]*d;du=(fh-ctx['source_center_design'])@ctx['source_ex_design'];dv=(fh-ctx['source_center_design'])@ctx['source_ey_design'];centUV=np.column_stack([center,np.zeros(5)])@rot.T;fiberblock=np.zeros(len(hit),bool)
  for uv0 in centUV:fiberblock|=(tf>1e-9)&(tf<ta-1e-9)&(((du-uv0[0])**2+(dv-uv0[1])**2)<=.2**2)
  block=b0|ba|bg|early|fiberblock|(~(ta>0))|(~(tg>0));after=w*oap*(~block)
  reason=np.full(len(w),'usable',dtype='U40');reason[~inNA]='outside_full_NA';reason[inNA&~oap]='native_OAP_aperture_loss';reason[oap&b0]='prism_source_to_OAP';reason[oap&~b0&ba]='prism_OAP_to_axis_ref';reason[oap&~b0&~ba&bg]='prism_before_grating';reason[oap&early]='early_CCD';reason[oap&fiberblock]='fiber_OD_return'
  allparts.append({'fiber_id':np.full(len(S),f,np.int8),'core_id':cid,'mirror_id':mid,'source_position_design_mm':S,'source_direction_design':k,'mirror_target_design_mm':target,'mirror_hit_design_mm':hit,'mirror_hit_parent_xyz_mm':front['mirror_hit_parent_xyz_mm'],'mirror_output_direction_design':d,'input_weight_full_source':w,'weight_after_oap':w*oap,'weight_after_front_mask':after,'native_oap_accepted':oap,'source_prism_mask':b0,'mirror_axis_prism_mask':ba,'mirror_actual_grating_prism_mask':bg,'early_ccd_mask':early,'fiber_OD_mask':fiberblock,'loss_reason':reason})
  collision_per_fiber.append({'fiber':f,'mirror_weight':float((w*oap).sum()),'usable_weight':float(after.sum()),'losses':{'source_prism':int(b0.sum()),'mirror_axis_prism':int(ba.sum()),'mirror_actual_grating_prism':int(bg.sum()),'early_CCD':int(early.sum()),'fiber_OD':int(fiberblock.sum())},'face_counts_source':c0,'face_counts_axis':c1,'face_counts_grating':c2})
 scene={k:np.concatenate([x[k] for x in allparts],axis=0) for k in allparts[0]}
 scene['core_uv_mm']=np.tile(np.repeat(core,nm,axis=0),(5,1));scene['mirror_xy_projected_mm']=np.tile(np.tile(mp,(ncore,1)),(5,1));scene['wavelength_nm']=np.full(len(scene['fiber_id']),400.,dtype=np.float64)
 scene['collision_per_fiber']=collision_per_fiber
 return scene
def robust_oap_hit(ctx,P0,P1):
 B=ctx['B'];v=ctx['vertex_design'];loc=(B.T@(P0-v).T).T;dl=(B.T@(P1-P0).T).T;f=ctx['f'];A=-(dl[:,0]**2+dl[:,1]**2)/(4*f);bb=dl[:,2]-(loc[:,0]*dl[:,0]+loc[:,1]*dl[:,1])/(2*f);cc=loc[:,2]-(loc[:,0]**2+loc[:,1]**2)/(4*f);disc=bb*bb-4*A*cc;lin=abs(A)<=1e-14;roots=np.full(len(A),np.nan);sq=np.sqrt(np.maximum(disc,0));ok=(disc>=0)&~lin;r1=np.divide(-bb-sq,2*A,out=np.full(len(A),np.nan),where=ok);r2=np.divide(-bb+sq,2*A,out=np.full(len(A),np.nan),where=ok);roots=np.where((r1>1e-8)&(r1<1-1e-8),r1,np.where((r2>1e-8)&(r2<1-1e-8),r2,np.nan));rl=np.divide(-cc,bb,out=np.full(len(A),np.nan),where=lin&(abs(bb)>1e-14));roots=np.where(np.isfinite(roots),roots,np.where((rl>1e-8)&(rl<1-1e-8),rl,np.nan));x=loc[:,0]+roots*dl[:,0];y=loc[:,1]+roots*dl[:,1];return np.isfinite(roots)&(((x-25)**2+y*y)<=12.5**2)
def trace_post(ctx,scene,m,wl):
 from optiland.rays import RealRays
 H=ctx['H'];hit=scene['mirror_hit_design_mm'];d=scene['mirror_output_direction_design'];weight=scene['weight_after_front_mask'];model=N.screen.build_model(ctx['P'],ctx['F'],ctx['mat'],int(m),ctx['faces'],ctx['camera'],ctx['detector']);N.screen.add_detector(model,ctx['F'],ctx['detector']);p=(H.T@hit.T).T;do=(H.T@d.T).T;r=RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=do[:,0],M=do[:,1],N=do[:,2],intensity=weight.copy(),wavelength=np.full(len(weight),wl/1000.));pos=[hit.copy()];dire=[d.copy()];weights=[np.asarray(r.i,float).copy()];early=np.zeros(len(weight),bool);retpr=np.zeros(len(weight),bool);retent=np.zeros(len(weight),bool);prev=hit.copy();labels=['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD'];D=ctx['detector'];cc=np.asarray(D['center_design_mm']);dn=N.unit(D['normal_design']);cu=N.unit(D['main_axis_design']);cv=N.unit(D['cross_axis_design']);half=np.array(D['pixels'])*D['pixel_um']/2000.
 for si,surf in enumerate(model.surfaces[1:],start=1):
  with warnings.catch_warnings():warnings.simplefilter('ignore',RuntimeWarning);surf.trace(r)
  now=(H@np.column_stack([r.x,r.y,r.z]).T).T;nd=N.unit((H@np.column_stack([r.L,r.M,r.N]).T).T);seg=now-prev;den=seg@dn;t=np.divide((cc-prev)@dn,den,out=np.full(len(den),np.inf),where=np.abs(den)>1e-14);q=prev+t[:,None]*seg;uu=(q-cc)@cu;vv=(q-cc)@cv;hitccd=(weights[-1]>0)&(t>1e-9)&(t<1-1e-9)&(abs(uu)<=half[0])&(abs(vv)<=half[1]);early|=hitccd
  if si==5:
   for hn,fc,e in ctx['faces']:
    hn=N.unit(hn);fu=N.unit(ctx['F']['main']-np.dot(ctx['F']['main'],hn)*hn);fv=N.unit(np.cross(hn,fu));tt=np.divide((fc-prev)@hn,seg@hn,out=np.full(len(seg),np.inf),where=np.abs(seg@hn)>1e-14);ph=prev+tt[:,None]*seg;retpr|=(weights[-1]>0)&(tt>1e-9)&(tt<1-1e-9)&(abs((ph-fc)@fu)<=25)&(abs((ph-fc)@fv)<=20)
  truehit=robust_oap_hit(ctx,prev,now);retent|=(weights[-1]>0)&truehit
  kill=early|retpr|retent
  if np.any(kill):r.i[kill]=0.
  w=np.asarray(r.i,float).copy();pos.append(now);dire.append(nd);weights.append(w);prev=now
 pix=float(D['pixel_um'])/1000;delta=pos[-1]-cc;u=delta@cu;v=delta@cv;nx,ny=map(int,D['pixels']);ix=np.floor(u/pix+nx/2).astype(np.int32);iy=np.floor(v/pix+ny/2).astype(np.int32);inside=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny)
 return {'position_design_mm':np.stack(pos,axis=1),'direction_design':np.stack(dire,axis=1),'weight_by_surface':np.stack(weights,axis=1),'early_CCD_intersection':early,'return_prism_intersection':retpr,'entrance_OAP_return_intersection':retent,'ccd_uv_mm':np.column_stack([u,v]),'pixel_index':np.column_stack([ix,iy]),'ccd_inside':inside,'wavelength_nm':wl,'order':m}
def record_scene(scene,path):
 fields=['fiber_id','core_id','mirror_id','source_position_design_mm','source_direction_design','mirror_target_design_mm','mirror_hit_design_mm','mirror_hit_parent_xyz_mm','mirror_output_direction_design','input_weight_full_source','weight_after_oap','weight_after_front_mask','native_oap_accepted','source_prism_mask','mirror_axis_prism_mask','mirror_actual_grating_prism_mask','early_ccd_mask','fiber_OD_mask','loss_reason','core_uv_mm','mirror_xy_projected_mm','wavelength_nm']
 np.savez_compressed(path,**{k:scene[k] for k in fields})
def condition_trace(ctx,scene,condition,level):
 m=int(condition['order']);wl=float(condition['lambda_nm']);res=trace_post(ctx,scene,m,wl);name=condition['id'];p=HERE/'raw'/f'refine_{level}_{name}_v1.npz';np.savez_compressed(p,task_id=np.asarray('TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01'),condition_id=np.asarray(name),order=m,wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],mirror_id=scene['mirror_id'],source_position_design_mm=scene['source_position_design_mm'],source_direction_design=scene['source_direction_design'],mirror_hit_design_mm=scene['mirror_hit_design_mm'],mirror_output_direction_design=scene['mirror_output_direction_design'],input_weight_full_source=scene['input_weight_full_source'],weight_after_oap=scene['weight_after_oap'],weight_after_front_mask=scene['weight_after_front_mask'],position_design_mm=res['position_design_mm'],direction_design=res['direction_design'],weight_by_surface=res['weight_by_surface'],early_CCD_intersection=res['early_CCD_intersection'],return_prism_intersection=res['return_prism_intersection'],entrance_OAP_return_intersection=res['entrance_OAP_return_intersection'],ccd_uv_mm=res['ccd_uv_mm'],pixel_index=res['pixel_index'],ccd_inside=res['ccd_inside'])
 # Store per fiber support and power
 rows=[];labels=['entrance_OAP','echelle','prism_entry','prism_exit','camera_OAP','fixed_CCD'];W=res['weight_by_surface'];P=res['position_design_mm']
 for f in range(1,6):
  sel=scene['fiber_id']==f;mirror=float(scene['weight_after_oap'][sel].sum());usable=float(scene['weight_after_front_mask'][sel].sum())
  for si,lbl in enumerate(labels):
   live=(W[sel,si]>0);pos=P[sel,si];bbox=np.ptp(pos[live],axis=0).tolist() if live.any() else [None,None,None]
   rows.append({'condition_id':name,'level':level,'order':m,'lambda_nm':wl,'fiber_id':f,'surface':lbl,'full_NA_source_fraction':float(W[sel,si].sum()),'mirror_fraction':mirror,'front_valid_fraction':usable,'conditional_to_mirror':float(W[sel,si].sum()/mirror) if mirror else 0.,'conditional_to_valid_front':float(W[sel,si].sum()/usable) if usable else 0.,'positive_rays':int(live.sum()),'sampled_xyz_span_mm':bbox})
 return rows,res,p
def select_conditions(ctx):
 # User-mandated anchors and one worst zero/low CCD row from full coarse sweep.
 out=[{'id':'UV_m131_200','order':131,'lambda_nm':200.},{'id':'middle_m65_400','order':65,'lambda_nm':400.},{'id':'red_m44_599p9','order':44,'lambda_nm':599.9}]
 m130=next(x for x in ctx['intervals'] if int(x['m'])==130);out.append({'id':'worst_m130_low','order':130,'lambda_nm':float(m130['lo'])})
 m44=next(x for x in ctx['intervals'] if int(x['m'])==44);out.append({'id':'outer_longwave_m44_high','order':44,'lambda_nm':float(__import__('numpy').nextafter(float(m44['hi']),float(m44['lo'])))})
 rows=list(csv.DictReader((HERE/'results_per_surface_power_v1.csv').open(encoding='utf-8-sig')));cc=[x for x in rows if x['surface']=='fixed_CCD'];w=min(cc,key=lambda x:float(x['conditional_to_oap_mirror']));worst={'id':f"coarse_min_m{int(w['order'])}_{w['lambda_nm']}_f{int(w['fiber_id'])}",'order':int(w['order']),'lambda_nm':float(w['lambda_nm']),'fiber_id':int(w['fiber_id']),'coarse_conditional_CCD':float(w['conditional_to_oap_mirror'])}
 if not any(x['order']==worst['order'] and abs(x['lambda_nm']-worst['lambda_nm'])<1e-10 for x in out):out.append(worst)
 return out,worst
def main():
 ctx=N.make_context();conditions,worst=select_conditions(ctx);allrows=[];allout={'task_id':'TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01','conditions':conditions,'worst_condition_selected_from_coarse_minimum_CCD_node':worst,'levels':{},'scene_convergence_note':'Full spectral sweep was 32x48 mirror quadrature and missed entrance prism clipping; it remains coarse geometry/power diagnosis only.'}
 with threadpool_limits(limits=4):
  for name,cnr,cna,mnr,mna in [('32x48',4,8,2,24),('32x1024',4,8,16,64),('32x4096',4,8,32,128),('96x96',3,32,4,24)]:
   print(json.dumps({'event':'scene_start','level':name,'rays':5*cnr*cna*mnr*mna},separators=(',',':')),flush=True)
   scene=build_scene(ctx,cnr,cna,mnr,mna);scene_path=HERE/'raw'/f'scene_{name}_v1.npz';record_scene(scene,scene_path)
   meta={'ray_count':len(scene['fiber_id']),'mirror_sample_count_per_core':mnr*mna,'core_points_per_fiber':cnr*cna,'scene_file':scene_path.name,'scene_sha256':hashlib.sha256(scene_path.read_bytes()).hexdigest(),'per_fiber_entrance':scene['collision_per_fiber']}
   levelrows=[];levelfiles=[]
   for cond in conditions:
    rr,res,path=condition_trace(ctx,scene,cond,name);levelrows.extend(rr);levelfiles.append({'condition':cond,'raw_file':path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    print(json.dumps({'event':'condition_done','level':name,'condition':cond['id'],'ccd_full_source_by_fiber':[next(x['full_NA_source_fraction'] for x in rr if x['fiber_id']==f and x['surface']=='fixed_CCD') for f in range(1,6)],'front_valid_by_fiber':[next(x['front_valid_fraction'] for x in rr if x['fiber_id']==f and x['surface']=='fixed_CCD') for f in range(1,6)]},separators=(',',':')),flush=True)
   allout['levels'][name]={'scene':meta,'runs':levelfiles};allrows.extend(levelrows)
 (HERE/'results_refinement_per_surface_v1.csv').write_text('',encoding='utf-8')
 with (HERE/'results_refinement_per_surface_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
 N.dump(HERE/'results_refinement_v1.json',allout)
 print(json.dumps({'event':'refinement_complete','levels':{k:v['scene']['ray_count'] for k,v in allout['levels'].items()},'conditions':[x['id'] for x in conditions]},indent=2),flush=True)
if __name__=='__main__':main()
