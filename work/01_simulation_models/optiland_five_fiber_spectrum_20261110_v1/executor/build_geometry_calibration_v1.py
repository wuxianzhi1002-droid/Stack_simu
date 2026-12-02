from __future__ import annotations
import csv,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('native_kernel_v2',OUT/'run_native_kernel_v2.py');k=importlib.util.module_from_spec(sp);sys.modules[sp.name]=k;sp.loader.exec_module(k)
def main():
 base,inputs,ac=k.load_frozen();D=base['detector'];nx,ny=map(int,D['pixels']);pitch=float(D['pixel_um'])/1000;rows=[];summ=[];owner=[];t0=time.time();hold=json.loads((OUT/'checkpoints'/'fsr0371_native_holdout_v1.json').read_text(encoding='utf-8'));hold_by={int(x['order']):x for x in hold['per_order']}
 for order in range(44,132):
  z=np.load(OUT/'raw'/f'native_kernel_m{order:03d}_v2.npz');lam=z['wavelength_nm'].astype(float);uv=z['ccd_uv_mm'];w=z['weight_by_surface'][:,:,-1];inside=z['ccd_inside'];pix=z['pixel_index'];fid=z['fiber_id'];alive=w>0
  for fi in range(1,6):
   sel=fid==fi;cent=[];width=[];sumw=[];cover=[]
   for j,wl in enumerate(lam):
    good=sel&alive[j]&inside[j];sw=float(w[j,good].sum());sumw.append(sw);cover.append(float(w[j,good].sum()/z['input_weight_per_ray'][sel].sum()))
    if sw>0:
     c=(uv[j,good]*w[j,good,None]).sum(0)/sw;d=uv[j,good]-c;sigma=np.sqrt((d*d*w[j,good,None]).sum(0)/sw)
    else:c=np.array([np.nan,np.nan]);sigma=np.array([np.nan,np.nan])
    cent.append(c);width.append(sigma)
   cent=np.asarray(cent);width=np.asarray(width);train=np.arange(0,17,2);test=np.arange(1,17,2);order_dir=0;err=[]
   u=cent[:,0];ut=u[train];lt=lam[train]
   if np.all(np.diff(ut)>0) or np.all(np.diff(ut)<0):
    sort=np.argsort(ut);inv=PchipInterpolator(ut[sort],lt[sort],extrapolate=False);pred=inv(u[test]);err=(pred-lam[test])*1000;order_dir=1 if np.all(np.diff(ut)>0) else -1
    fit_status='MONOTONIC_U'
   else:
    pred=np.full(len(test),np.nan);err=np.full(len(test),np.nan);fit_status='NONMONOTONIC_U'
   holdrow=hold_by[order];hraw=np.load(OUT/'raw'/'fsr0371_native_holdout_v1.npz'); mask=(hraw['order']==order)&(hraw['fiber_id']==fi);hu=hraw['exact_uv_mm'][mask,0]; hw=hraw['exact_weight_by_surface'][mask,-1];hgood=hw>0
   if hgood.any():hcent=float(np.average(hu[hgood],weights=hw[hgood]));hpred=float(inv(hcent)) if fit_status=='MONOTONIC_U' else float('nan');herr=(hpred-float(holdrow['test_wavelength_nm']))*1000 if np.isfinite(hpred) else float('nan')
   else:hcent=hpred=herr=float('nan')
   row={'order':order,'fiber_id':fi,'lambda_lo_nm':float(lam[0]),'lambda_hi_nm':float(lam[-1]),'u_monotonic_direction':order_dir,'calibration_status':fit_status,'train_nodes':len(train),'heldout_anchor_nodes':len(test),'heldout_anchor_lambda_rms_milli_nm':float(np.sqrt(np.nanmean(np.square(err)))) if len(err) else float('nan'),'heldout_anchor_lambda_max_abs_milli_nm':float(np.nanmax(np.abs(err))) if len(err) else float('nan'),'fsr0371_lambda_error_milli_nm':float(herr),'min_native_weight_at_ccd':float(min(sumw)),'min_inside_fraction_conditional':float(min(cover)),'max_rms_sigma_u_pixels':float(np.nanmax(width[:,0])/pitch),'max_rms_sigma_v_pixels':float(np.nanmax(width[:,1])/pitch)}
   rows.append(row)
   summ.append({'order':order,'fiber_id':fi,'lambda_nm':lam.tolist(),'centroid_uv_mm':cent.tolist(),'rms_sigma_uv_mm':width.tolist(),'weight_sum':sumw,'inside_fraction_conditional':cover,'calibration_row':row})
  valid=alive&inside
  if valid.any():
   pixflat=pix[:,:,1].astype(np.int64)*nx+pix[:,:,0].astype(np.int64);group=(order-44)*5+(fid.astype(np.int64)-1);owner.append((pixflat[valid]*440+np.broadcast_to(group,(17,len(fid)))[valid]).astype(np.int64))
  print(json.dumps({'order':order,'progress':order-43,'calibration_rows':len(rows)}),flush=True)
 csvpath=OUT/'calibration'/'wavelength_solution_9train_8holdout_v1.csv';csvpath.parent.mkdir(parents=True,exist_ok=True)
 with csvpath.open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
 keys=np.unique(np.concatenate(owner));opix=keys//440;grp=keys%440;uniqpix,count=np.unique(opix,return_counts=True);multi=uniqpix[count>1];gcounts=count[count>1]
 ownpath=OUT/'calibration'/'pixel_group_ownership_v1.npz';np.savez_compressed(ownpath,pixel_index=opix.astype(np.int32),group_id=grp.astype(np.int16),order_id=(grp//5+44).astype(np.int16),fiber_id=(grp%5+1).astype(np.int8))
 overlap={'unique_pixel_group_pairs':int(len(keys)),'unique_detector_pixels_touched':int(len(uniqpix)),'pixels_with_multiple_order_or_fiber_owners':int(len(multi)),'max_distinct_order_fiber_groups_per_pixel':int(gcounts.max()) if len(gcounts) else 1,'pixels_multi_owner_sample':multi[:1000].astype(int).tolist(),'classification':'Discrete native ray-hit ownership across all 88x17 wavelength anchors; geometrical overlap indicator, not PSF crosstalk.'}
 report={'task_id':base['task_id'],'status':'GEOMETRY_CALIBRATION_BUILT','method':'Per fiber/order weighted CCD centroid from current full-core native kernel. Fit inverse lambda(u) with PCHIP from 9 even-index nodes; 8 odd-index nodes and exact FSR fraction 0.371 remain held out. Pixel ownership stores multiple order/fiber labels per pixel rather than forcing one owner.','calibration_rows':rows,'summary':{'total_order_fiber_curves':len(rows),'nonmonotonic_curves':sum(x['calibration_status']!='MONOTONIC_U' for x in rows),'max_anchor_holdout_abs_milli_nm':max(x['heldout_anchor_lambda_max_abs_milli_nm'] for x in rows),'max_fsr0371_abs_milli_nm':max(abs(x['fsr0371_lambda_error_milli_nm']) for x in rows if np.isfinite(x['fsr0371_lambda_error_milli_nm'])),'min_conditional_inside_fraction':min(x['min_inside_fraction_conditional'] for x in rows),'max_conditional_weight_loss':1-min(x['min_inside_fraction_conditional'] for x in rows)},'overlap':overlap,'artifacts':{'wavelength_solution_csv':str(csvpath.relative_to(ROOT)).replace('\\','/'),'ownership_npz':str(ownpath.relative_to(ROOT)).replace('\\','/'),'ownership_sha256':k.sha(ownpath)},'elapsed_seconds':time.time()-t0,'limits':['Calibration uses geometric centroid and ray-hit support; no diffraction LSF.','Ownership is multi-label; a shared pixel is not itself a crosstalk amplitude.','Resolution and extraction are not validated by wavelength calibration alone.']}
 (OUT/'calibration'/'geometry_response_calibration_v1.json').write_text(json.dumps(report,indent=2,ensure_ascii=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist() if isinstance(x,np.ndarray) else str(x)),encoding='utf-8')
 print(json.dumps({'curves':len(rows),'nonmonotonic':report['summary']['nonmonotonic_curves'],'max_anchor_milli_nm':report['summary']['max_anchor_holdout_abs_milli_nm'],'max_0371_milli_nm':report['summary']['max_fsr0371_abs_milli_nm'],'min_coverage':report['summary']['min_conditional_inside_fraction'],'overlap':{k:v for k,v in overlap.items() if not k.endswith('sample')},'elapsed_s':report['elapsed_seconds']},indent=2),flush=True)
if __name__=='__main__':main()
