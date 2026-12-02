from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from collections import defaultdict
import numpy as np

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()

def positive_sq(z):return np.maximum(z,0.)**2

def cdf_centered_square_projection(x,a,b):
 t=np.asarray(x,dtype=np.float64)+(a+b)/2
 if min(a,b)<1e-12:return np.clip(t/max(a,b),0.,1.)
 return np.clip((positive_sq(t)-positive_sq(t-a)-positive_sq(t-b)+positive_sq(t-a-b))/(2*a*b),0.,1.)

def done_count(d):
 if d.get('n_completed') is not None:return int(d['n_completed'])
 v=d.get('completed_nodes',-1);return len(v) if isinstance(v,list) else int(v)

def read_response(rec):
 p=Path(rec['result_path']);h=sha(p)
 expected=rec.get('result_sha256')
 if expected and h!=expected:raise ValueError(f'result hash mismatch: {p}')
 d=json.loads(p.read_text(encoding='utf-8'));m=d['metadata'];n=done_count(d)
 if n!=37:raise ValueError(f'full-core response incomplete {n}/37: {p}')
 ident=(int(m['fiber']),int(m['order']),float(m['wavelength_nm']))
 want=(int(rec['fiber']),int(rec['order']),float(rec['wavelength_nm']))
 if ident!=want:raise ValueError(f'manifest/result identity mismatch: {want} vs {ident}')
 img=np.asarray(d['weighted_fullcore_pixel_map'],dtype=np.float64)
 if img.ndim!=2 or not np.all(np.isfinite(img)) or np.any(img<0):raise ValueError(f'invalid weighted map: {p}')
 pitch=float(m['pixel_pitch_um'])
 if abs(pitch-9.)>1e-12:raise ValueError(f'expected frozen 9um pitch: {p}')
 if 'coarse_detector_center_local_mm' not in m:raise ValueError(f'calibrated PCHIP centerline missing: {p}')
 c=np.asarray(m['coarse_detector_center_local_mm'],float);dh=np.asarray(m['dispersion_vector_local'],float);dh/=np.linalg.norm(dh)
 nh=np.asarray(m.get('cross_dispersion_vector_local',[-dh[1],dh[0]]),float);nh/=np.linalg.norm(nh)
 ix0=int(m['pixel_center_indices']['ix0']);iy0=int(m['pixel_center_indices']['iy0']);hh,ww=img.shape
 gix=ix0+(np.arange(ww)-(ww-1)/2);giy=iy0+(np.arange(hh)-(hh-1)/2)
 px=-36.864+(gix+.5)*.009;py=-36.864+(giy+.5)*.009
 X,Y=np.meshgrid(px,py);dx=(X-c[0])*1000.;dy=(Y-c[1])*1000.
 cross=dx*nh[0]+dy*nh[1];disp=dx*dh[0]+dy*dh[1]
 a=pitch*abs(nh[0]);b=pitch*abs(nh[1]);total=float(img.sum())
 if total<=0:raise ValueError(f'zero map power: {p}')
 def capture(radius):
  frac=cdf_centered_square_projection(radius-cross,a,b)-cdf_centered_square_projection(-radius-cross,a,b)
  return float(np.sum(img*np.clip(frac,0.,1.)))
 lo=0.;hi=float(np.max(np.abs(cross))+pitch)
 for _ in range(56):
  mid=(lo+hi)/2
  if capture(mid)>=.9*total:hi=mid
  else:lo=mid
 radius=(lo+hi)/2;w90=2*radius;ee90=capture(radius)/total
 dist=np.abs(cross).ravel();idx=np.argsort(dist);cum=np.cumsum(img.ravel()[idx]);k=int(np.searchsorted(cum,.9*total));w90_center=2*(float(dist[idx[min(k,len(idx)-1)]])+pitch/2)
 residual=m.get('calibration_center_holdout_residual_um'); sensitivity=None
 if rec.get('compute_centerline_sensitivity',False) and residual is not None:
  def shifted_w90(shift):
   cc=cross-shift; low=0.;high=float(np.max(np.abs(cc))+pitch)
   for _ in range(48):
    mid=(low+high)/2;ff=cdf_centered_square_projection(mid-cc,a,b)-cdf_centered_square_projection(-mid-cc,a,b)
    if float(np.sum(img*np.clip(ff,0.,1.)))>=.9*total:high=mid
    else:low=mid
   return 2*(low+high)/2
  sensitivity={'offset_test_um':float(residual),'W90_at_minus_residual_um':shifted_w90(-float(residual)),'W90_at_nominal_um':w90,'W90_at_plus_residual_um':shifted_w90(float(residual)),'interpretation':'sensitivity only; scalar holdout residual is not a certified centerline error bound'}
 edge=np.zeros_like(img,dtype=bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
 return {'rec':rec,'path':str(p),'sha256':h,'data':d,'meta':m,'img':img,'cross':cross,'disp':disp,'total':total,'W90_um':w90,'EE90':ee90,'W90_center_pixel_um':w90_center,'centerline_shift_sensitivity':sensitivity,'edge_perimeter_fraction':float(img[edge].sum()/total),'centerline_residual_um':m.get('calibration_center_holdout_residual_um'),'centerline_mm':c.tolist(),'tangent':dh.tolist(),'normal':nh.tolist(),'area_pixel_model':'pixel-integrated response; fractional aperture overlap assumes uniform power inside each square pixel'}

def fwhm(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float)
 if len(y)<3 or not np.all(np.isfinite(y)) or np.max(y)<=0:return {'fwhm_um':None,'left_um':None,'right_um':None,'reason':'invalid_profile'}
 p=int(np.argmax(y));hm=float(y[p]/2)
 l=next((i for i in range(p-1,-1,-1) if y[i]<hm<=y[i+1]),None);r=next((i for i in range(p,len(y)-1) if y[i]>=hm>y[i+1]),None)
 if l is None or r is None:return {'fwhm_um':None,'left_um':None,'right_um':None,'reason':'half_max_crossing_missing_window_censored'}
 xl=float(x[l]+(hm-y[l])*(x[l+1]-x[l])/(y[l+1]-y[l]));xr=float(x[r]+(y[r]-hm)*(x[r+1]-x[r])/(y[r+1]-y[r]))
 return {'fwhm_um':xr-xl,'left_um':xl,'right_um':xr,'peak_bin_um':float(x[p]),'reason':None}

def fixed_profile(item,width_um):
 img=item['img'];cross=item['cross'];disp=item['disp'];m=item['meta'];pitch=float(m['pixel_pitch_um']);radius=width_um/2;a=pitch*abs(item['normal'][0]);b=pitch*abs(item['normal'][1])
 frac=cdf_centered_square_projection(radius-cross,a,b)-cdf_centered_square_projection(-radius-cross,a,b);frac=np.clip(frac,0.,1.)
 bid=np.floor(disp/pitch+.5).astype(np.int64);lo=int(bid.min());hi=int(bid.max());profile=np.bincount((bid-lo).ravel(),weights=(img*frac).ravel(),minlength=hi-lo+1).astype(float);bins=np.arange(lo,hi+1,dtype=float)*pitch
 slope=float(m['dispersion_um_per_nm']);lam0=float(m['wavelength_nm']);lam=lam0+bins/slope
 fw=fwhm(bins,profile);fw['fwhm_nm']=None if fw['fwhm_um'] is None else fw['fwhm_um']/slope
 return {'profile_bin_s_um':bins.tolist(),'profile_lambda_nm_local_linear':lam.tolist(),'profile_pixel_power':profile.tolist(),'dispersion_um_per_nm':slope,'fwhm':fw,'captured_fraction_at_width':float(np.sum(img*frac)/item['total']),'width_um':width_um,'background':'none','normalization':'no ROI or aperture renormalization'}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--operator-manifest',type=Path,required=True);ap.add_argument('--response-manifest',type=Path,required=True);ap.add_argument('--output-dir',type=Path,required=True);ap.add_argument('--allow-incomplete-branch-pilot',action='store_true');z=ap.parse_args()
 op=json.loads(z.operator_manifest.read_text(encoding='utf-8'));opsha=sha(z.operator_manifest)
 manifest=[json.loads(x) for x in z.response_manifest.read_text(encoding='utf-8').splitlines() if x.strip()]
 if not manifest:raise ValueError('empty response manifest')
 expected={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['calibration_rows']}
 expected_hold={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['holdout_rows']}
 grouped=defaultdict(list)
 for rec in manifest:
  key=(int(rec['fiber']),int(rec['order']),float(rec['wavelength_nm']),rec['role'],rec.get('handoff_id'))
  if rec['role'].endswith('holdout'):
   if key not in expected_hold:raise ValueError(f'holdout key absent from operator manifest: {key}')
  elif key not in expected:raise ValueError(f'calibration key absent from operator manifest: {key}')
  grouped[(int(rec['fiber']),int(rec['order']))].append(rec)
 z.output_dir.mkdir(parents=True,exist_ok=True);outrows=[];branchrows=[]
 for branch,recs in sorted(grouped.items()):
  items=[read_response(r) for r in recs]
  cal=[i for i in items if not i['rec']['role'].endswith('holdout')]
  hold=[i for i in items if i['rec']['role'].endswith('holdout')]
  expected_branch={k for k in expected if k[:2]==branch};got={(int(i['rec']['fiber']),int(i['rec']['order']),float(i['rec']['wavelength_nm']),i['rec']['role'],i['rec'].get('handoff_id')) for i in cal}
  missing=sorted(expected_branch-got)
  if missing and not z.allow_incomplete_branch_pilot:width=None;mode='branch_incomplete_no_frozen_W'
  else:width=max((i['W90_um'] for i in cal),default=None);mode='pilot_max_observed_W90_not_frozen' if missing else 'frozen_calibration_max_W90'
  branchrows.append({'fiber':branch[0],'order':branch[1],'expected_calibration_count':len(expected_branch),'observed_calibration_count':len(cal),'missing_calibration_count':len(missing),'missing_keys_sample':[list(k) for k in missing[:8]],'W_branch_um':width,'width_status':mode,'operator_manifest_sha256':opsha})
  for i in items:
   usew=width if width is not None else i['W90_um'];prof=fixed_profile(i,usew)
   row={'fiber':branch[0],'order':branch[1],'wavelength_nm':i['rec']['wavelength_nm'],'role':i['rec']['role'],'handoff_id':i['rec'].get('handoff_id'),'result_path':i['path'],'result_sha256':i['sha256'],'operator_manifest_sha256':opsha,'map_shape':list(i['img'].shape),'completed_nodes':37,'W90_i_um':i['W90_um'],'EE90_at_W90_i':i['EE90'],'W90_full_pixel_center_inclusion_um':i['W90_center_pixel_um'],'W90_pixel_rule_delta_um':i['W90_center_pixel_um']-i['W90_um'],'centerline_shift_sensitivity':i['centerline_shift_sensitivity'],'W_branch_um_applied':usew,'width_status':mode,'roi_edge_perimeter_fraction':i['edge_perimeter_fraction'],'centerline_source':'independent chief-ray PCHIP center from response metadata','centerline_holdout_residual_um':i['centerline_residual_um'],'centerline_mm':i['centerline_mm'],'tangent':i['tangent'],'normal':i['normal'],'fixed_profile':prof,'not_acceptance':True}
   outrows.append(row)
 with (z.output_dir/'response_records.jsonl').open('w',encoding='utf-8',newline='\n') as f:
  for r in outrows:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
 branch_doc={'operator_manifest_path':str(z.operator_manifest),'operator_manifest_sha256':opsha,'response_manifest_path':str(z.response_manifest),'input_records':len(manifest),'branches':branchrows,'records_path':str(z.output_dir/'response_records.jsonl'),'status':'PILOT_ONLY' if any(b['missing_calibration_count'] for b in branchrows) else 'CALIBRATION_SET_COMPLETE_REQUIRES_HOLDOUT_AND_CONVERGENCE','limits':['only supplied response manifests are evaluated','finite ROI loss is not renormalized but cannot be inferred beyond response window without ROI growth','calibrated local linear wavelength map is used for profile coordinates; full-band fixed map must be supplied/validated separately','no physical obscuration or order-efficiency blend unless supplied','FWHM numeric closure and full-band convergence remain separate gates']}
 (z.output_dir/'summary.json').write_text(json.dumps(branch_doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'summary':str(z.output_dir/'summary.json'),'record_count':len(outrows),'branches':len(branchrows),'operator_sha256':opsha,'status':branch_doc['status']},ensure_ascii=False))
if __name__=='__main__':main()