from pathlib import Path
import json,hashlib,time
import numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'mother/executor';O=T/'review'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cfg=json.loads((T/'dispatch/baseline_snapshot/candidate_entrance75_v1.json').read_text(encoding='utf8'))['unchanged_downstream']['detector'];nx,ny=map(int,cfg['pixels']);npix=nx*ny
owner=np.full(npix,-1,np.int16);owner_f=np.zeros(npix,np.int8);owner_w=np.full(npix,np.nan);cross=np.zeros(npix,bool);perorder=np.zeros(npix,np.uint8)
rows=[];witnesses=[];hist=0;nfiles=0;maxnorm=0.;maxgrow=0.;samesum=0;countzero=0;integration=np.zeros(5);t0=time.time()
with np.load(E/'raw/baseline_source_scene_32core_48mirror_v1.npz',allow_pickle=False) as z:
 fid=z['fiber_id'];cid=z['core_id'];pid=z['mirror_id'];src=z['source_position_design_mm'];sourcew=z['input_weight_full_source']
 assert len(fid)==7680 and len(np.unique(np.column_stack([fid,cid,pid]),axis=0))==7680
for m in range(44,132):
 perorder.fill(0);orderrows=[];localf=np.zeros(npix,np.int8);localw=np.full(npix,np.nan)
 for li in range(17):
  p=E/f'raw/baseline_m{m:03d}_wl{li:02d}_v1.npz';cp=E/f'checkpoints/baseline_m{m:03d}_wl{li:02d}_v1.json'
  c=json.loads(cp.read_text(encoding='utf8'));assert c['status']=='COMPLETE' and c['sha256']==sha(p)
  with np.load(p,allow_pickle=False) as a:
   assert str(a['task_id'])=='TASK_OPTILAND_THREE_ROUTES_20261114_01';assert int(a['order'])==m
   assert np.array_equal(a['fiber_id'],fid) and np.array_equal(a['core_id'],cid) and np.array_equal(a['mirror_id'],pid)
   assert np.array_equal(a['source_position_design_mm'],src) and np.array_equal(a['input_weight_full_source'],sourcew)
   ww=a['weight_by_surface'];dd=a['direction_design'];assert ww.shape==(7680,6) and dd.shape==(7680,6,3);assert np.isfinite(ww).all() and np.min(ww)>=0
   maxgrow=max(maxgrow,float(np.max(np.diff(ww,axis=1))));alive=ww>0;maxnorm=max(maxnorm,float(np.nanmax(abs(np.linalg.norm(dd,axis=-1)[alive]-1))))
   pix=a['pixel_index'];inside=a['ccd_inside'];fin=ww[:,-1]>0;reinside=fin&(pix[:,0]>=0)&(pix[:,0]<nx)&(pix[:,1]>=0)&(pix[:,1]<ny);assert np.array_equal(inside,reinside);assert np.all(~fin|inside)
   wl=float(a['wavelength_nm']);sums=[]
   for f in range(1,6):
    ss=fid==f;sums.append(float(ww[ss,-1].sum()));countzero+=int(not fin[ss].any());ii=np.unique(pix[ss&inside,1].astype(np.int64)*nx+pix[ss&inside,0])
    if not len(ii):continue
    bad=ii[(owner[ii]>=0)&(owner[ii]!=m)]
    if len(bad) and not any(x['type']=='different_orders' for x in witnesses):
     j=int(bad[0]);witnesses.append({'type':'different_orders','pixel_xy':[j%nx,j//nx],'order1':int(owner[j]),'fiber1':int(owner_f[j]),'lambda1_nm':float(owner_w[j]),'order2':m,'fiber2':f,'lambda2_nm':wl})
    cross[bad]=True;new=ii[owner[ii]<0];owner[new]=m;owner_f[new]=f;owner_w[new]=wl
    different=ii[(localf[ii]>0)&(localf[ii]!=f)]
    if len(different) and not any(x['type']=='same_order_different_fibers' for x in witnesses):
     j=int(different[0]);witnesses.append({'type':'same_order_different_fibers','pixel_xy':[j%nx,j//nx],'order':m,'fiber1':int(localf[j]),'lambda1_nm':float(localw[j]),'fiber2':f,'lambda2_nm':wl})
    perorder[ii]|=np.uint8(1<<(f-1));new=ii[localf[ii]==0];localf[new]=f;localw[new]=wl
   rows.append({'order':m,'lambda_nm':wl,'CCD_weight_full_NA_by_fiber':sums});orderrows.append((wl,sums));hist+=len(fid);nfiles+=1
 sm=int(np.count_nonzero((perorder>0)&((perorder&(perorder-1))!=0)));samesum+=sm
 xx=np.array([x[0] for x in orderrows]);yy=np.array([x[1] for x in orderrows]);integration+=np.trapz(yy,xx,axis=0)
 if (m-43)%10==0:print(json.dumps({'orders_checked':m-43,'files':nfiles,'seconds':time.time()-t0}),flush=True)
assert nfiles==1496 and hist==11489280 and maxgrow<1e-12 and maxnorm<1e-10
report={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','native_files_hash_checked':nfiles,'native_condition_population':hist,'orders':88,'wavelengths_per_order':17,'rays_per_condition':7680,'source_ID_and_weight_population_check':'pass','nonnegative_nongrowing_surface_weights':'pass','max_surface_weight_increase':maxgrow,'alive_direction_unit_max_error':maxnorm,'CCD_pixel_mask_reconstruction':'pass','positive_ray_hit_pixels':int(np.count_nonzero(owner>=0)),'observed_pixels_with_different_orders':int(np.count_nonzero(cross)),'same_order_multifiber_pixel_sum_over_orders':samesum,'witnesses':witnesses,'zero_CCD_fiber_wavelength_conditions_out_of_7480':countzero,'approx_uniform_bandmean_CCD_geometric_fraction_full_NA_by_fiber':(integration/400).tolist(),'limitations':'Positive-ray pixel occupancy overlap is a finite-sample geometric alias witness only, not a crosstalk power percentage, continuous wavelength proof, PSF or A4 resolution. Bandmean is 17-node/order trapezoid, no QE/Fresnel/grating efficiency. Zero-CCD conditions retain all original source rays. Not all acceptance gates audited.','elapsed_seconds':time.time()-t0}
(O/'full_native_population_audit_v1.json').write_text(json.dumps(report,indent=2),encoding='utf8');(O/'full_native_power_rows_audit_v1.json').write_text(json.dumps(rows),encoding='utf8');print(json.dumps(report),flush=True)
