from pathlib import Path
import json,sys,itertools,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s

def main():
 P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);c1,c2,n400,_=s.cm.upstream.prism_pose(P,F,mat);D=s.cm.candidate_detector();cam=s.cm.camera_design(Dp,F,c2,D);core=s.nodes(4,24,.1);pupil=s.nodes(2,24,12.5);nc=len(core);npup=len(pupil);reports=[]
 for label,mu,mv,p in [('iso_M01_p08',.1,.1,.8),('aniso_M01_0025_p04',.1,.025,.4)]:
  centers=np.column_stack([np.arange(-2,3)*p,np.zeros(5)]);physical=core[None,:,:]+centers[:,None,:];image=physical*np.array([mu,mv]);groups={};cached={};nall=0
  for m in [45,46]:
   b=next(x for x in iv if int(x['m'])==m);lams=np.linspace(b['lo'],b['hi'],9);fields=np.tile(image[None],(9,1,1,1)).reshape(9,5*nc,2);z=s.trace(P,F,mat,m,lams,fields,pupil,c1,c2,n400,D,cam);n=len(z['u']);nall+=n;rid=np.arange(n);li=rid//(5*nc*npup);fi=(rid//(nc*npup))%5;ci=(rid//npup)%nc;pi=rid%npup;valid=z['inside']&z['alive'][:,-1];pix=np.where(valid,z['iy'].astype(np.int64)*2048+z['ix'],-1)
   dst=OUT/f'{label}_order_{m:03d}_raw.npz';np.savez_compressed(dst,ray_id=rid,lambda_index=li,fiber_id=fi+1,core_index=ci,pupil_index=pi,wavelengths_nm=lams,physical_fiber_centers_duv_mm=centers,core_unique_duv_mm=core,pupil_unique_xy_mm=pupil,source_image_duv_unique_mm=image,source_transform_diagonal=np.array([mu,mv]),source_lmn=z['src'],ccd_uv_mm=np.column_stack([z['u'],z['v']]),ix=z['ix'],iy=z['iy'],inside=z['inside'],stage_alive=z['alive'],input_weights=z['weights'])
   cached[m]=(z,pix,li,fi,ci,pi,lams,dst)
   for f in range(5):groups[(f+1,m)]=np.unique(pix[(fi==f)&valid])
  pairs=[];witness=None
  for ga,gb in itertools.combinations(groups,2):
   shared=np.intersect1d(groups[ga],groups[gb])
   if len(shared):
    pairs.append({'a':list(ga),'b':list(gb),'shared_sampled_pixels':len(shared)})
    if witness is None:
     pp=int(shared[len(shared)//2]);w=[]
     for g in [ga,gb]:
      z,pix,li,fi,ci,pi,lams,dst=cached[g[1]];i=int(np.flatnonzero((fi==g[0]-1)&(pix==pp))[0]);w.append({'fiber_id':g[0],'order':g[1],'ray_id':i,'lambda_nm':float(lams[li[i]]),'core_index':int(ci[i]),'pupil_index':int(pi[i]),'source_image_duv_mm':image[g[0]-1,ci[i]].tolist(),'ccd_uv_mm':[float(z['u'][i]),float(z['v'][i])],'raw_npz':dst.name})
     witness={'pixel_id':pp,'ix':pp%2048,'iy':pp//2048,'rays':w}
  reports.append({'label':label,'Mdu':mu,'Mdv':mv,'physical_pitch_mm':p,'native_rays':nall,'group_pairs_overlapping':len(pairs),'pairs':pairs,'witness':witness,'raw_files':[{'path':q[-1].name,'sha256':hashlib.sha256(q[-1].read_bytes()).hexdigest()} for q in cached.values()],'all_sampled_native_alive':all(bool(np.all(q[0]['alive'])) for q in cached.values()),'all_sampled_at_CCD':all(bool(np.all(q[0]['inside'])) for q in cached.values())})
 result={'task_id':'TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A','scope':'Independent negative-witness check in frozen single55 prism/OAP; ideal entrance source transform only. Nine wavelength samples in two orders, finite core/pupil; no full-band acceptance or convergence. Same-group wavelength blur not counted as cross-group overlap.','core_diameter_um':200,'fiber_NA':.22,'single_source_rotation_deg':-15,'core_sampling':'4x24 equal-area','pupil_sampling':'2x24 equal-area','reports':reports}
 (OUT/'critical_relay_native_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({'scope':result['scope'],'reports':[{k:v for k,v in z.items() if k not in ['pairs','raw_files']} for z in reports]},indent=2))
if __name__=='__main__':main()
