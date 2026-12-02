from pathlib import Path
import numpy as np,json,csv,sys,hashlib
from scipy.interpolate import PchipInterpolator
p=Path(__file__).resolve().parent;root=p.parents[3];m=int(sys.argv[1]);ver=sys.argv[2] if len(sys.argv)>2 else 'v2';tag=sys.argv[3] if len(sys.argv)>3 else ver+'p2';f=json.loads((p.parent/'frozen_prescription.json').read_text());plan=next(x for x in json.loads((p/'stage2_case_plan_v1.json').read_text()) if x['order']==m);D=f['detector']['geometry'];center=np.array(D['center_design_mm']);n=np.array(D['normal_design']);u=np.array(D['main_axis_design']);v=np.array(D['cross_axis_design']);source=np.genfromtxt(p.parent/'stage1/stage1_source_science_v1.csv',delimiter=',',skip_header=1);cal=np.genfromtxt(p/'stage2_calibration_source_v1.csv',delimiter=',',skip_header=1);raw=p/f'order_{m:03d}_{ver}_stdout.log';assert raw.exists();groups={};done=set();text=raw.read_text(encoding='utf8',errors='replace');assert f'ORDER_COMPLETE {m}' in text
for ln in text.splitlines():
 if ln.startswith('RAY,'):
  x=np.array(list(map(float,ln.split(',')[1:])));groups.setdefault(int(x[1]),[]).append(x)
 if ln.startswith('CASE_COMPLETE '):done.add(int(ln.split()[2]))
assert done==set(range(18)),done
coords=np.full((18,4704,2),np.nan);valid=np.zeros((18,4704),bool);path=np.full((18,4704),-1,np.int8);calcoords=np.full((18,480,2),np.nan);calvalid=np.zeros((18,480),bool);ccd_hit=np.zeros((18,4704),bool);status=np.full((18,4704),3,np.int8);initial=np.full((18,4704,3),np.nan);reused=[]
for k in range(18):
 a=np.array(groups[k]);reuse=m==44 and k in (0,16);expected=480 if reuse else 5184;assert a.shape[0]==expected and a.shape[1] in (13,14),(k,a.shape)
 assert np.array_equal(a[:,2].astype(int),np.arange(expected));wanted=plan['base_wavelength_nm'][k] if k<17 else plan['holdout_nm'];assert np.max(abs(a[:,3]-wanted))<1e-7
 src=cal[:,1:4] if reuse else np.vstack((source[:,1:4],cal[:,1:4]));assert np.max(np.linalg.norm(a[:,4:7]-src,axis=1))<2e-9
 last=a[:,10:13];prev=a[:,7:10];dp=last-center;uv=np.column_stack((dp@u,dp@v));ok=np.isfinite(last).all(axis=1)&(np.linalg.norm(last-prev,axis=1)<1e-8)&(abs(dp@n)<1e-5)&(np.max(abs(uv),axis=1)<=13.82401)
 if reuse:
  ci=3 if k==0 else 6;rows=list(csv.DictReader((p.parent/f'stage1/stage1_case{ci}_compare_v2.csv').open(encoding='utf8')));assert len(rows)==4704;coords[k]=np.array([[float(r['comsol_u_mm']),float(r['comsol_v_mm'])] for r in rows]);valid[k]=np.array([float(r['comsol_hit'])==1 for r in rows]);initial[k]=source[:,1:4];path[k]=2;ccd_hit[k]=valid[k];status[k]=np.where(valid[k],0,2);calcoords[k]=uv;calvalid[k]=ok & (a[:,13]==1) if a.shape[1]==14 else ok;reused.append({'case':k,'stage1_case':ci,'path':'../stage1/stage1_case'+str(ci)+'_compare_v2.csv','sha256':hashlib.sha256((p.parent/f'stage1/stage1_case{ci}_compare_v2.csv').read_bytes()).hexdigest()})
 else:
  coords[k]=uv[:4704];ccd_hit[k]=ok[:4704];initial[k]=a[:4704,4:7];calcoords[k]=uv[4704:];
  if a.shape[1]==14:path[k]=a[:4704,13].astype(np.int8)
  valid[k]=ccd_hit[k] & (path[k]==1);calvalid[k]=ok[4704:] & ((a[4704:,13]==1) if a.shape[1]==14 else False);status[k]=np.where(~np.isfinite(last[:4704]).all(axis=1),1,np.where(~ccd_hit[k],2,np.where(path[k]==1,0,np.where(path[k]==0,4,3))))
anchor=np.load(root/plan['anchor_path']);assert np.max(abs(anchor['base_wavelength_nm']-np.array(plan['base_wavelength_nm'])))<1e-10
ref=np.array(anchor['coords_mm'],dtype=float);rv=np.array(anchor['valid'],dtype=bool);e=np.linalg.norm(coords[:17]-ref,axis=2);mask=valid[:17]&rv;err=e[mask];worst=np.unravel_index(np.nanargmax(np.where(mask,e,np.nan)),e.shape)
if not np.all(valid[:17]==rv):print('WARNING valid mask mismatch')
# Do not interpolate across invalid rays.
eligible=valid[:17].all(axis=0)&valid[17];pred=np.full((4704,2),np.nan);pred[eligible]=PchipInterpolator(np.array(plan['base_wavelength_nm']),coords[:17,eligible],axis=0)(plan['holdout_nm']);he=np.linalg.norm(pred-coords[17],axis=1);h=he[eligible]
np.savez_compressed(p/f'order_{m:03d}_native_{tag}.npz',order=m,wavelength_nm=np.array(plan['base_wavelength_nm']),coords_mm=coords[:17],valid=valid[:17],path_status=path[:17],ccd_hit=ccd_hit[:17],loss_status=status[:17],source_position_mm=initial[:17],ray_id=np.arange(4704),ray_weights=source[:,-1],calibration_coords_mm=calcoords[:17],calibration_valid=calvalid[:17],calibration_pupil_weights=cal[:,-2],calibration_height_um=cal[:,-1],holdout_lambda_nm=plan['holdout_nm'],holdout_coords_mm=coords[17],holdout_valid=valid[17],holdout_path_status=path[17],holdout_predicted_mm=pred,holdout_error_mm=he)
status={'order':m,'version':tag,'raw_version':ver,'status_legend':{'0':'ccd_hit_and_sampled_oap_turn','1':'released_then_nonfinite','2':'not_ccd_freeze','3':'path_unverified','4':'oap_turn_not_observed'},'base_cases':17,'native_science_cases':18-len(reused),'reused_science_cases':reused,'science_count_per_case':4704,'calibration_count_per_case':480,'science_valid':int(valid.sum()),'calibration_valid':int(calvalid.sum()),'science_path_inferred':int((path==1).sum()),'science_path_stage1_stop_diagnostic':int((path==2).sum()),'science_path_unverified':int((path==-1).sum()),'anchor_valid_mask_match':bool(np.array_equal(valid[:17],rv)),'anchor_max_error_mm':float(err.max()),'anchor_rms_error_mm':float(np.sqrt(np.mean(err**2))),'anchor_worst_case':int(worst[0]),'anchor_worst_ray_id':int(worst[1]),'holdout_eligible_rays':int(eligible.sum()),'holdout_max_error_mm':float(h.max()),'holdout_worst_ray_id':int(np.nanargmax(he)),'holdout_limit_mm':.000675,'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'cache_sha256':hashlib.sha256((p/f'order_{m:03d}_native_{tag}.npz').read_bytes()).hexdigest()}
(p/f'order_{m:03d}_checkpoint_{tag}.json').write_text(json.dumps(status,indent=2));print(json.dumps(status,indent=2))
