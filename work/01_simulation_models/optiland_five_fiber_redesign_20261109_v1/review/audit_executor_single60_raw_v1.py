from pathlib import Path
import sys,json,hashlib,importlib.util,itertools
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[3];E=R.parent/'stage2a'
sys.path.insert(0,str(R));import audit_physical_prism_preflight_v1 as shared
spec=importlib.util.spec_from_file_location('executor_snapshot',R/'executor_first_native_producer_snapshot.py');ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(ex)

def main():
 faces,cam,D,Q,out,newref=ex.variant('single60',None);F=ex.F;core=np.vstack([ex.CORE96,.1*np.column_stack([np.cos(np.arange(16)*2*np.pi/16),np.sin(np.arange(16)*2*np.pi/16)])]);pupil=np.vstack([ex.s.nodes(2,12,12.5),12.5*np.column_stack([np.cos(np.arange(16)*2*np.pi/16),np.sin(np.arange(16)*2*np.pi/16)])]);rows=[];groups={};cache={};hashes={}
 for m in ex.ORDERS:
  p=E/'raw'/f'single60_m{m:03d}_native.npz';hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest();z=np.load(p);a=z['stage_alive'];pos=z['stage_position_design_mm'];dire=z['stage_direction_design_lmn'];rid=z['ray_id'].astype(np.int64);n=len(rid);li=rid//(5*112*40);fi=(rid//(112*40))%5;ci=(rid//40)%112;pi=rid%40;iv=next(x for x in ex.IV if x['m']==m);wls=iv['lo']+(iv['hi']-iv['lo'])*np.arange(9)/9
  expected_field=.1*(core[ci]+np.column_stack([ex.CENTERS[fi],np.zeros(n)]));field_error=float(abs(expected_field-z['source_field_scaled_duv_mm']).max());b=shared.cm.make_rays(F,D,ex.P,wls[0],np.zeros((1,2)),expected_field[:5*112*40:40]);source_unique=(F['H']@np.column_stack([b.L,b.M,b.N]).T).T;source_error=float(abs(np.tile(np.repeat(source_unique,40,axis=0),(9,1))-z['source_lmn_design']).max())
  uv=np.column_stack([(pos[:,-1]-D['center_design_mm'])@np.array(D['main_axis_design']),(pos[:,-1]-D['center_design_mm'])@np.array(D['cross_axis_design'])]);ix=np.floor(uv[:,0]/.0135+2048).astype(int);iy=np.floor(uv[:,1]/.0135+2048).astype(int);inside=(ix>=0)&(ix<4096)&(iy>=0)&(iy<4096);obs={2048:np.zeros(n,bool),4096:np.zeros(n,bool)};center=np.array(D['center_design_mm']);normal=np.array(D['normal_design']);U=np.array(D['main_axis_design']);V=np.array(D['cross_axis_design']);negative=0
  for seg in range(pos.shape[1]-2):
   length=np.sum((pos[:,seg+1]-pos[:,seg])*dire[:,seg],axis=1);negative+=int(np.sum(a[:,seg]&(length< -1e-7)));den=dire[:,seg]@normal;t=np.divide((center-pos[:,seg])@normal,den,out=np.full(n,np.inf),where=abs(den)>1e-12);delta=pos[:,seg]+t[:,None]*dire[:,seg]-center;x=delta@U;y=delta@V
   for nn in obs:obs[nn]|=a[:,seg]&(t>1e-6)&(t<length-1e-6)&(abs(x)<=nn*.0135/2)&(abs(y)<=nn*.0135/2)
  snell=[]
  for k,(h,c,entry) in enumerate(faces):
   si=k+2;nref=np.array([ex.mindex(w) for w in wls])[li];ratio=1/nref if entry else nref;di=dire[:,si-1];dot=di@h;tan=(di-dot[:,None]*h)*ratio[:,None];q=1-np.sum(tan*tan,axis=1);pred=tan+np.sqrt(np.maximum(0,q))[:,None]*h;valid=a[:,si-1]&a[:,si];snell.append({'surface':si,'max_direction_error':float(np.max(np.linalg.norm(pred[valid]-dire[valid,si],axis=1))) if np.any(valid) else None,'plane_max_error_mm':float(np.max(abs((pos[valid,si]-c)@h))) if np.any(valid) else None,'new_loss':int(np.sum(a[:,si-1]&~a[:,si])),'TIR_incoming_live':int(np.sum(a[:,si-1]&(q< -2e-12)))})
  weight=((ci<96)&(pi<24)).astype(float)/(5*96*24);assert np.max(abs(weight-z['conditional_ray_weight']))<1e-16;valid=a[:,-1]&inside&~obs[4096]&(weight>0);pix=ix.astype(np.int64)+4096*iy;cache[m]=(p,z,li,fi,ci,pi,valid,pix,wls)
  for f in range(5):groups[(f+1,m)]=np.unique(pix[valid&(fi==f)])
  row={'order':m,'rays':n,'ray_id_ok':bool(np.array_equal(rid,np.arange(n))),'lambda_index_ok':bool(np.array_equal(li,z['lambda_index'])),'fiber_index_ok':bool(np.array_equal(fi+1,z['fiber_id'])),'pupil_index_ok':bool(np.array_equal(pi,z['pupil_index'])),'exact_lambda_max_error_nm':float(abs(wls[li]-z['ray_wavelength_nm']).max()),'source_field_max_error_mm':field_error,'source_direction_max_error':source_error,'malformed_legacy_core_xy_shape':list(z['core_xy_source_mm'].shape),'source_guard_index_deprecated':bool(np.all(z['core_index'][ci>=96]==65534)),'CCD_uv_max_error_mm':float(abs(uv-z['ccd_uv_mm']).max()),'pixel_indices_equal':bool(np.array_equal(ix,z['ccd_ix4096']) and np.array_equal(iy,z['ccd_iy4096'])),'weight_total_over_nine_wavelengths':float(weight.sum()),'corrected_obstruction_count4096':int(obs[4096].sum()),'corrected_obstruction_mean_fraction4096':float(np.sum(weight*obs[4096])/9),'raw_obstruction_flag_mismatch4096':int(np.sum(obs[4096]!=z['unexpected_ccd_intersection4096'])),'corrected_obstruction_count2048':int(obs[2048].sum()),'corrected_conditional_detected_mean4096':float(np.sum(weight*(a[:,-1]&inside&~obs[4096]))/9),'forward_segment_negative_live':negative,'snell':snell};rows.append(row)
 pairs=[];witness=None
 for ga,gb in itertools.combinations(groups,2):
  intersect=np.intersect1d(groups[ga],groups[gb])
  if len(intersect):
   pairs.append({'a':list(ga),'b':list(gb),'positive_weight_shared_pixels':len(intersect)})
   if witness is None:
    pp=int(intersect[len(intersect)//2]);rays=[]
    for f,m in [ga,gb]:
     p,z,li,fi,ci,pi,valid,pix,wls=cache[m];i=int(np.flatnonzero(valid&(fi==f-1)&(pix==pp))[0]);rays.append({'order':m,'fiber_id':f,'raw_file':p.name,'ray_id':i,'lambda_nm':float(wls[li[i]]),'core_unique_index':int(ci[i]),'pupil_unique_index':int(pi[i]),'source_image_duv_mm':z['source_field_scaled_duv_mm'][i].tolist(),'ccd_uv_mm':z['ccd_uv_mm'][i].tolist()})
    witness={'pixel_id4096':pp,'ix4096':pp%4096,'iy4096':pp//4096,'rays':rays}
 result={'task_id':'TASK_OPTILAND_FIVE_FIBER_REDESIGN_20261109_02A','scope':'Independent audit of actual executor single60 first native raw; no full-band or convergence pass. Occupancy uses positive conditional weights only and correct physical CCD early-blocker filter.','raw_ray_count':sum(z['rays'] for z in rows),'raw_hashes':hashes,'producer_snapshot_sha256':hashlib.sha256((R/'executor_first_native_producer_snapshot.py').read_bytes()).hexdigest(),'rows':rows,'sampled_overlap_group_pair_count_positive_weights':len(pairs),'pairs':pairs,'witness':witness};(R/'executor_single60_raw_audit_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({'raw_ray_count':result['raw_ray_count'],'pair_count':len(pairs),'witness':witness,'row_diagnostics':[{k:v for k,v in q.items() if k not in ['snell']} for q in rows]},indent=2))
if __name__=='__main__':main()
