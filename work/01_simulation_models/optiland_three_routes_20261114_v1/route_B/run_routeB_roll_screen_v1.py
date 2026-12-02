from __future__ import annotations
import argparse,csv,hashlib,json,math,sys,time
from scipy.spatial.transform import Rotation
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parents[4];TASK_ROOT=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1';HERE=TASK_ROOT/'route_B';BASE=TASK_ROOT/'mother/executor'
sys.path.insert(0,str(HERE));sys.path.insert(0,str(BASE))
import run_routeB_native_v3 as B
import global_path_audit_v2 as A
SHIFTS_MM={'UV':0.0,'MID':150.0,'RED':150.0}; LABEL='candidate'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 global SHIFTS_MM,LABEL
 ap=argparse.ArgumentParser();ap.add_argument('--label',required=True);ap.add_argument('--uv',type=float,required=True);ap.add_argument('--mid',type=float,required=True);ap.add_argument('--red',type=float,required=True);ap.add_argument('--roll-uv',type=float,default=0.0);ap.add_argument('--roll-mid',type=float,default=0.0);ap.add_argument('--roll-red',type=float,default=0.0);args=ap.parse_args();LABEL=args.label;SHIFTS_MM={'UV':args.uv,'MID':args.mid,'RED':args.red};ROLL_DEG={'UV':args.roll_uv,'MID':args.roll_mid,'RED':args.roll_red}
 ctx,scene=B.make_context_and_scene();base={ch:B.fixed_channel_transform(ctx,ch,'wide') for ch in ['UV','MID','RED']};trs={}
 for ch,tr in base.items():
  axis=np.asarray(tr['Q'])@np.asarray(ctx['si']);ang=np.deg2rad(ROLL_DEG[ch]);R=Rotation.from_rotvec(axis*ang).as_matrix();new=dict(tr);new['Q']=R@np.asarray(tr['Q']);sp0=B.splitter_specs(ctx,'wide');chief=B.chief_route_point(ctx,sp0,ch,400.0);new['t']=chief-new['Q']@np.asarray(tr['canonical'])+SHIFTS_MM[ch]*axis;new['added_fixed_axial_gap_mm']=SHIFTS_MM[ch];new['fixed_roll_about_chief_deg']=ROLL_DEG[ch];trs[ch]=new;B.TRANSFORM_CACHE[('wide',ch)]=new
 els=A.component_models(ctx,trs);items=[];outdir=HERE/'raw'/'translation_pilots_v1';outdir.mkdir(parents=True,exist_ok=True)
 picks=[('UV',131,200.0),('UV',92,285.0),('UV',89,300.0),('UV',88,310.0),('MID',88,300.0),('MID',65,400.0),('MID',58,450.0),('MID',57,458.5),('RED',57,458.5),('RED',56,467.0),('RED',50,520.0),('RED',44,599.9)]
 t0=time.time()
 with threadpool_limits(limits=1):
  for ch,m,wl in picks:
   rec=B.trace_split_route(ctx,scene,wl,ch,'wide');n=len(scene['fiber_id']);pos=np.asarray(rec['splitter_path_position_global_mm']);wg=np.asarray(rec['weight_by_surface']);alive=wg>0;loss=np.full(n,99,np.int8);reason=np.full(n,'none',dtype='U80');event_counts={};unique_masks={}
   # Pre-module shared paths; qualify only rays that would be accepted by the relevant splitter(s).
   pre=[('OAP_to_D1',np.asarray(scene['mirror_hit_design_mm']),np.asarray(rec['splitter_d1_position_global_mm']),np.asarray(rec['splitter_d1_alive'],bool))]
   if ch in ('MID','RED'):pre.append(('D1_to_D2',np.asarray(rec['splitter_d1_position_global_mm']),np.asarray(rec['splitter_d2_position_global_mm']),np.asarray(rec['splitter_d1_alive'],bool)&np.asarray(rec['splitter_d2_alive'],bool)))
   for name,a,b,live0 in pre:
    live=live0&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);best=np.full(n,np.inf);bestname=np.full(n,'',dtype='U80')
    for other in ['UV','MID','RED']:
     if other==ch:continue
     for el in els[other]:
      cand=live&A.closest_segment_sphere(a,b,el['center_global'],el['radius']);hit,frac=A.exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,cand);key=f'{name}->{other}:{el["name"]}';event_counts[key]=event_counts.get(key,0)+int(hit.sum());unique_masks[key]=unique_masks.get(key,np.zeros(n,bool))|hit;take=hit&(frac<best);best[take]=frac[take];bestname[take]='pre_'+key
    setnew=(loss==99)&np.isfinite(best);loss[setnew]=0;reason[setnew]=bestname[setnew]
   # Native module surfaces; OAP/D1/D2 and foreign modules checked only on live segments.
   for j in range(pos.shape[1]-1):
    a=pos[:,j];b=pos[:,j+1];live=alive[:,j]&np.isfinite(a).all(axis=1)&np.isfinite(b).all(axis=1);best=np.full(n,np.inf);bestname=np.full(n,'',dtype='U80')
    oh,ot=A.line_oap_hit(a,b,ctx);oh &= live;key=f'segment{j}:shared_OAP';event_counts[key]=event_counts.get(key,0)+int(oh.sum());unique_masks[key]=unique_masks.get(key,np.zeros(n,bool))|oh;take=oh&(ot<best);best[take]=ot[take];bestname[take]='shared_OAP'
    sp=B.splitter_specs(ctx,'wide')
    for sn,center,norm in [('D1',sp['center1'],sp['n1']),('D2',sp['center2'],sp['n2'])]:
     basis=B.frame_for_plane(norm,sp['d0'])
     for dz in (0.,1.05):
      ph,pt=A.plane_hit(a,b,center+dz*norm,norm,basis,17.8,12.6);ph &= live;key=f'segment{j}:{sn}_rehit';event_counts[key]=event_counts.get(key,0)+int(ph.sum());unique_masks[key]=unique_masks.get(key,np.zeros(n,bool))|ph;take=ph&(pt<best);best[take]=pt[take];bestname[take]=sn+'_rehit'
    for other in ['UV','MID','RED']:
     if other==ch:continue
     for el in els[other]:
      cand=live&A.closest_segment_sphere(a,b,el['center_global'],el['radius']);hit,frac=A.exact_surface_hit(el['surface'],a,b,trs[other]['Q'],trs[other]['t'],ctx['H'],wl,cand);key=f'segment{j}->{other}:{el["name"]}';event_counts[key]=event_counts.get(key,0)+int(hit.sum());unique_masks[key]=unique_masks.get(key,np.zeros(n,bool))|hit;take=hit&(frac<best);best[take]=frac[take];bestname[take]=f'foreign_{other}_{el["name"]}'
    setnew=(loss==99)&np.isfinite(best);loss[setnew]=j+1;reason[setnew]=bestname[setnew]
   wc=wg.copy()
   for k in range(6):wc[loss==k,k:]=0
   path=outdir/f'routeB_roll_{LABEL}_{ch}_m{m:03d}_{wl:.4f}nm_v1.npz';np.savez_compressed(path,task_id=np.asarray('TASK_OPTILAND_THREE_ROUTES_20261114_01_B'),channel=np.asarray(ch),order=np.int16(m),wavelength_nm=np.float64(wl),fiber_id=scene['fiber_id'],core_id=scene['core_id'],pupil_id=scene['mirror_id'],splitter_D1_alive=rec['splitter_d1_alive'],splitter_D2_alive=rec['splitter_d2_alive'],nominal_split_fraction=np.float64(rec['route_nominal_split_fraction']),source_weight_full_NA=rec['route_input_weight_full_NA'],branch_R=trs[ch]['Q'],branch_t_mm=trs[ch]['t'],added_axial_gap_mm=np.float64(SHIFTS_MM[ch]),position_global_mm=pos,weight_before=wg,weight_after=wc,first_loss_stage=loss,first_loss_reason=reason,ccd_uv_mm=rec['ccd_uv_mm'],ccd_inside=rec['ccd_inside'])
   row={'channel':ch,'order':m,'wavelength_nm':wl,'nominal_fraction_geometry_only':float(rec['route_nominal_split_fraction']),'D1_alive':int(np.sum(rec['splitter_d1_alive'])),'D2_alive':int(np.sum(rec['splitter_d2_alive'])),'first_loss_histories':int(np.sum(loss<99)),'first_loss_by_stage':{str(k):int(np.sum(loss==k)) for k in np.unique(loss) if k<99},'reasons':{str(r):int(np.sum(reason==r)) for r in np.unique(reason) if r!='none'},'CCD_before_overlay_weight':float(np.sum(wg[:,-1]*rec['ccd_inside'])),'CCD_after_overlay_weight':float(np.sum(wc[:,-1]*rec['ccd_inside'])),'CCD_rays_after_overlay':int(np.sum((wc[:,-1]>0)&rec['ccd_inside'])),'events':event_counts,'unique_ray_condition_hits':{k:int(v.sum()) for k,v in unique_masks.items()},'raw_file':path.name,'raw_sha256':sha(path)};items.append(row);print(json.dumps({'event':'pilot_done','channel':ch,'m':m,'wl':wl,'loss':row['first_loss_histories'],'ccd_after':row['CCD_after_overlay_weight']},separators=(',',':')),flush=True)
 # Clear-aperture envelope sphere search evidence for the chosen fixed shifts.
 clear={}
 for ia,a in enumerate(['UV','MID','RED']):
  for b in ['UV','MID','RED'][ia+1:]:
   pairs=[]
   for ea in els[a]:
    for eb in els[b]:pairs.append((float(np.linalg.norm(ea['center_global']-eb['center_global'])-ea['radius']-eb['radius']),ea['name'],eb['name']))
   q=min(pairs);clear[f'{a}__{b}']={'min_surface_sphere_clearance_mm':q[0],'limiting_pair':[q[1],q[2]]}
 result={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_B','candidate':f'fixed translations and rolls about fixed branch chief directions, {LABEL}','splitter_positions_unchanged':True,'optics_dimensions_or_poses_changed':False,'added_free_space_gaps_mm':SHIFTS_MM,'fixed_roll_deg':ROLL_DEG,'bounding_sphere_clearance':clear,'pilot_conditions':items,'elapsed_s':time.time()-t0,'scope':'Pilot only; native ray geometry for 12 sampled conditions, not full-band result.'}
 out=HERE/'results'/f'roll_screen_summary_{LABEL}_v1.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'event':'screen_complete','summary':str(out),'min_clearance':min(x['min_surface_sphere_clearance_mm'] for x in clear.values()),'max_loss_fraction':max(x['first_loss_histories']/7680 for x in items)},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
