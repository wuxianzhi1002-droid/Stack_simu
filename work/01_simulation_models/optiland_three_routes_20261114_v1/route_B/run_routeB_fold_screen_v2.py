from __future__ import annotations
import argparse,hashlib,json,math,sys,time
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[4];TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1';HERE=TASK_ROOT/'route_B';BASE=TASK_ROOT/'mother/executor';sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE))
import run_routeB_native_v3 as B;import global_path_audit_v2 as A
TASK='TASK_OPTILAND_THREE_ROUTES_20261114_01_B'
def unit(x):
 a=np.asarray(x,float);return a/np.linalg.norm(a,axis=-1,keepdims=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def trace_red_folded(ctx,scene,wl,fold_dir,fold_distance,red_shift,roll_deg,red_transform):
 sp=B.splitter_specs(ctx,'wide');p0=np.asarray(scene['mirror_hit_design_mm']);d0=np.asarray(scene['mirror_output_direction_design']);w0=np.asarray(scene['weight_after_oap'],float).copy()*~np.asarray(scene['fiber_facet_obstruction_mask'],bool)
 q1=B.native_plate(p0,d0,sp['center1'],sp['n1'],wl,'T',chief=sp['d0']);q2=B.native_plate(q1['position'],q1['direction'],sp['center2'],sp['n2'],wl,'T',chief=sp['d0']);fold_center=sp['center2']+fold_distance*sp['d0'];fold_normal=unit(sp['d0']-fold_dir);q3=B.native_plate(q2['position'],q2['direction'],fold_center,fold_normal,wl,'R',dimensions=(50.,40.),thickness=0.,chief=sp['d0']);alive=q1['alive']&q2['alive']&q3['alive'];nominal=B.route_fractions(wl)['RED'];geomw=w0*alive.astype(float);Q=np.asarray(red_transform['Q']);t=np.asarray(red_transform['t']);pc=(q3['position']-t)@Q;dc=q3['direction']@Q;scene2={'source_position_design_mm':(scene['source_position_design_mm']-t)@Q,'source_direction_design':scene['source_direction_design']@Q,'mirror_hit_design_mm':pc,'mirror_output_direction_design':dc,'weight_after_checked_front_obstructions':geomw*nominal,'fiber_id':scene['fiber_id'],'core_id':scene['core_id'],'mirror_id':scene['mirror_id'],'input_weight_full_source':scene['input_weight_full_source'],'weight_after_oap':scene['weight_after_oap']}
 ctx2=dict(ctx);ctx2['f']=float('nan');m=next(int(x['m']) for x in ctx['intervals'] if float(x['lo'])<=wl<float(x['hi']));rec=B.C.direct_scene_trace(ctx2,scene2,wl,m);D=ctx['detector'];end=rec['position_design_mm'][:,-1];delta=end-np.asarray(D['center_design_mm']);u=delta@B.N.unit(D['main_axis_design']);v=delta@B.N.unit(D['cross_axis_design']);half=np.asarray(D['pixels'])*D['pixel_um']/2000.;inside=(rec['weight_by_surface'][:,-1]>0)&(np.abs(u)<=half[0])&(np.abs(v)<=half[1]);posg=t+rec['position_design_mm']@Q.T;dirg=rec['direction_design']@Q.T
 rec.update({'splitter_d1_position_global_mm':q1['position'],'splitter_d1_alive':q1['alive'],'splitter_d2_position_global_mm':q2['position'],'splitter_d2_alive':q2['alive'],'fold_position_global_mm':q3['position'],'fold_alive':q3['alive'],'fold_direction_global':q3['direction'],'fold_center_global_mm':fold_center,'fold_normal_global':fold_normal,'splitter_path_position_global_mm':posg,'direction_global':dirg,'branch_global_transform_R':Q,'branch_global_translation_mm':t,'route_input_weight_full_NA':w0,'route_nominal_split_fraction':float(nominal),'route_geometry_input_weight':geomw*nominal,'ccd_uv_mm':np.column_stack([u,v]),'ccd_inside':inside,'alive_by_surface':rec['weight_by_surface']>0})
 return rec

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--label',required=True);ap.add_argument('--fold-axis',choices=['ai','minus_ai','ci','minus_ci'],default='ai');ap.add_argument('--fold-distance',type=float,default=100.);ap.add_argument('--red-shift',type=float,default=100.);ap.add_argument('--roll-red',type=float,default=0.);args=ap.parse_args();ctx,scene=B.make_context_and_scene();sp=B.splitter_specs(ctx,'wide');fold_axis={'ai':ctx['ai'],'minus_ai':-np.asarray(ctx['ai']),'ci':ctx['ci'],'minus_ci':-np.asarray(ctx['ci'])}[args.fold_axis];fold_axis=unit(fold_axis);base={ch:B.fixed_channel_transform(ctx,ch,'wide') for ch in ['UV','MID','RED']};trs={}
 # UV/MID are moved once along their fixed branch axes; splitter centers remain fixed.
 shifts={'UV':250.,'MID':250.,'RED':args.red_shift}
 for ch,tr in base.items():
  if ch!='RED':
   axis=np.asarray(tr['Q'])@np.asarray(ctx['si']);new=dict(tr);new['t']=np.asarray(tr['t'])+shifts[ch]*axis;new['added_fixed_axial_gap_mm']=shifts[ch];trs[ch]=new;B.TRANSFORM_CACHE[('wide',ch)]=new
 # A fixed fold flat redirects the RED branch; orient the complete native module once at 400 nm.
 transform=Rotation.align_vectors(fold_axis[None,:],np.asarray(ctx['si'])[None,:])[0].as_matrix();ang=np.deg2rad(args.roll_red);transform=Rotation.from_rotvec(fold_axis*ang).as_matrix()@transform
 chief=B.N.trace_front(ctx,np.asarray(ctx['source_center_design'])[None,:],np.asarray(ctx['source_normal_design'])[None,:],400.);pchief=chief['mirror_hit_design_mm'];dchief=chief['mirror_output_direction_design'];c1=B.native_plate(pchief,dchief,sp['center1'],sp['n1'],400.,'T',chief=sp['d0']);c2=B.native_plate(c1['position'],c1['direction'],sp['center2'],sp['n2'],400.,'T',chief=sp['d0']);fc=sp['center2']+args.fold_distance*sp['d0'];fn=unit(sp['d0']-fold_axis);c3=B.native_plate(c2['position'],c2['direction'],fc,fn,400.,'R',dimensions=(50.,40.),thickness=0.,chief=sp['d0']);canonical=np.asarray(sp['center2']);tred=np.asarray(c3['position'][0])-transform@canonical+shifts['RED']*fold_axis;trs['RED']={'Q':transform,'t':tred,'canonical':canonical,'reference_wavelength_nm':400.,'fixed_fold_axis_global':fold_axis,'fixed_fold_distance_mm':args.fold_distance,'fixed_roll_about_fold_axis_deg':args.roll_red,'added_axial_gap_mm':shifts['RED']};B.TRANSFORM_CACHE[('wide','RED')]=trs['RED']
 els=A.component_models(ctx,trs);picks=[('UV',131,200.),('UV',92,285.),('UV',89,300.),('UV',88,310.),('MID',88,300.),('MID',65,400.),('MID',58,450.),('MID',57,458.5),('RED',57,458.5),('RED',56,467.),('RED',50,520.),('RED',44,599.9)];outdir=HERE/'raw'/'fold_pilots_v1';outdir.mkdir(parents=True,exist_ok=True);rows=[];t0=time.time()
 with threadpool_limits(limits=1):
  for ch,m,wl in picks:
   if ch=='RED':rec=trace_red_folded(ctx,scene,wl,fold_axis,args.fold_distance,shifts['RED'],args.roll_red,trs['RED'])
   else:rec=B.trace_split_route(ctx,scene,wl,ch,'wide')
   n=len(scene['fiber_id']);pos=np.asarray(rec['splitter_path_position_global_mm']);wg=np.asarray(rec['weight_by_surface']);alive=wg>0;loss=np.full(n,99,np.int8);reason=np.full(n,'none',dtype='U80');events={}
   pre=[('OAP_to_D1',np.asarray(scene['mirror_hit_design_mm']),np.asarray(rec['splitter_d1_position_global_mm']),np.asarray(rec['splitter_d1_alive'],bool))]
   if ch in ('MID','RED'):pre.append(('D1_to_D2',np.asarray(rec['splitter_d1_position_global_mm']),np.asarray(rec['splitter_d2_position_global_mm']),np.asarray(rec['splitter_d1_alive'],bool)&np.asarray(rec['splitter_d2_alive'],bool)))
   if ch=='RED':pre.append(('D2_to_fold',np.asarray(rec['splitter_d2_position_global_mm']),np.asarray(rec['fold_position_global_mm']),np.asarray(rec['splitter_d2_alive'],bool)&np.asarray(rec['fold_alive'],bool)))
   for name,a,b,live0 in pre:
    live=live0&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);best=np.full(n,np.inf);who=np.full(n,'',dtype='U80')
    for other in ['UV','MID','RED']:
     if other==ch:continue
     for el in els[other]:
      h,fr=A.exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,live&A.closest_segment_sphere(a,b,el['center_global'],el['radius']));key=f'{name}->{other}:{el["name"]}';events[key]=events.get(key,0)+int(h.sum());use=h&(fr<best);best[use]=fr[use];who[use]='pre_'+key
    new=(loss==99)&np.isfinite(best);loss[new]=0;reason[new]=who[new]
   for j in range(pos.shape[1]-1):
    a=pos[:,j];b=pos[:,j+1];live=alive[:,j]&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);best=np.full(n,np.inf);who=np.full(n,'',dtype='U80');oh,ot=A.line_oap_hit(a,b,ctx);oh &= live;key=f'segment{j}:shared_OAP';events[key]=events.get(key,0)+int(oh.sum());use=oh&(ot<best);best[use]=ot[use];who[use]='shared_OAP'
    for sn,center,norm in [('D1',sp['center1'],sp['n1']),('D2',sp['center2'],sp['n2'])] + ([('fold', np.asarray(rec['fold_center_global_mm']), np.asarray(rec['fold_normal_global']))] if ch=='RED' else []):
     basis=B.frame_for_plane(norm,sp['d0'])
     for dz in ((0.,1.05) if sn!='fold' else (0.,)):
      halfw,halfh=((17.8,12.6) if sn!='fold' else (25.,20.))
      h,fr=A.plane_hit(a,b,center+dz*norm,norm,basis,halfw,halfh);h &= live;key=f'segment{j}:{sn}_rehit';events[key]=events.get(key,0)+int(h.sum());use=h&(fr<best);best[use]=fr[use];who[use]=sn+'_rehit'
    for other in ['UV','MID','RED']:
     if other==ch:continue
     for el in els[other]:
      h,fr=A.exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,live&A.closest_segment_sphere(a,b,el['center_global'],el['radius']));key=f'segment{j}->{other}:{el["name"]}';events[key]=events.get(key,0)+int(h.sum());use=h&(fr<best);best[use]=fr[use];who[use]=f'foreign_{other}_{el["name"]}'
    new=(loss==99)&np.isfinite(best);loss[new]=j+1;reason[new]=who[new]
   wc=wg.copy()
   for k in range(6):wc[loss==k,k:]=0
   path=outdir/f'routeB_fold_{args.label}_{ch}_m{m:03d}_{wl:.4f}nm_v2.npz';payload={'task_id':np.asarray(TASK),'channel':np.asarray(ch),'order':np.int16(m),'wavelength_nm':np.float64(wl),'fiber_id':scene['fiber_id'],'core_id':scene['core_id'],'pupil_id':scene['mirror_id'],'splitter_D1_alive':rec['splitter_d1_alive'],'splitter_D2_alive':rec['splitter_d2_alive'],'nominal_split_fraction':np.float64(rec['route_nominal_split_fraction']),'source_weight_full_NA':rec['route_input_weight_full_NA'],'branch_R':trs[ch]['Q'],'branch_t_mm':trs[ch]['t'],'added_axial_gap_mm':np.float64(shifts[ch]),'position_global_mm':pos,'weight_before':wg,'weight_after':wc,'first_loss_stage':loss,'first_loss_reason':reason,'ccd_uv_mm':rec['ccd_uv_mm'],'ccd_inside':rec['ccd_inside']};
   if ch=='RED':payload.update({'fold_position_global_mm':rec['fold_position_global_mm'],'fold_alive':rec['fold_alive'],'fold_center_global_mm':rec['fold_center_global_mm'],'fold_normal_global':rec['fold_normal_global'],'fold_direction_global':rec['fold_direction_global']})
   np.savez_compressed(path,**payload);row={'channel':ch,'order':m,'wavelength_nm':wl,'nominal_fraction_geometry_only':float(rec['route_nominal_split_fraction']),'D1_alive':int(np.sum(rec['splitter_d1_alive'])),'D2_alive':int(np.sum(rec['splitter_d2_alive'])),'fold_alive':int(np.sum(rec['fold_alive'])) if ch=='RED' else None,'first_loss_histories':int(np.sum(loss<99)),'first_loss_by_stage':{str(k):int(np.sum(loss==k)) for k in np.unique(loss) if k<99},'reasons_first_within_stage':{str(r):int(np.sum(reason==r)) for r in np.unique(reason) if r!='none'},'CCD_before_overlay_weight':float(np.sum(wg[:,-1]*rec['ccd_inside'])),'CCD_after_overlay_weight':float(np.sum(wc[:,-1]*rec['ccd_inside'])),'CCD_rays_after_overlay':int(np.sum((wc[:,-1]>0)&rec['ccd_inside'])),'hit_events':events,'raw_file':path.name,'raw_sha256':sha(path)};rows.append(row);print(json.dumps({'event':'fold_pilot','channel':ch,'wl':wl,'loss':row['first_loss_histories'],'ccd_after':row['CCD_after_overlay_weight']},separators=(',',':')),flush=True)
 clear={}
 for i,a in enumerate(['UV','MID','RED']):
  for b in ['UV','MID','RED'][i+1:]:
   q=min((float(np.linalg.norm(x['center_global']-y['center_global'])-x['radius']-y['radius']),x['name'],y['name']) for x in els[a] for y in els[b]);clear[f'{a}__{b}']={'min_clearance_mm':q[0],'pair':[q[1],q[2]]}
 result={'task_id':TASK,'candidate':args.label,'fixed_fold_added_after_D2':True,'fold_mirror_size_mm':[50,40],'fold_distance_after_D2_mm':args.fold_distance,'fold_axis_global':fold_axis.tolist(),'red_module_roll_deg':args.roll_red,'fixed_axial_shifts_mm':shifts,'bounding_sphere_clearance':clear,'pilot_conditions':rows,'elapsed_s':time.time()-t0,'scope':'12 native wavelength/channel pilots only; fold mirror geometry included and later fold re-hits checked; not full-band acceptance or coating-efficiency result.'};p=HERE/'results'/f'fold_screen_summary_{args.label}_v2.json';p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'event':'fold_screen_complete','summary':str(p),'min_clearance':min(x['min_clearance_mm'] for x in clear.values()),'max_loss':max(x['first_loss_histories']/7680 for x in rows)},ensure_ascii=False))
if __name__=='__main__':main()
