from pathlib import Path
import hashlib,json
import numpy as np
ROOT=Path.cwd(); RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
LOW=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3/node_19.npz'
HIGH=RES/'v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr64_np128_p401_s3_nodes19/node_19.npz'
OUT=RES/'v57_node19_pupil_grid_comparison.json'
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def fwhm(x,y):
 x=np.asarray(x,float);y=np.asarray(y,float);o=np.argsort(x);x=x[o];y=y[o];k=int(np.argmax(y));half=float(y[k]/2)
 li=next((i for i in range(k-1,-1,-1) if y[i]<half<=y[i+1]),None);ri=next((i for i in range(k,len(y)-1) if y[i]>=half>y[i+1]),None)
 interp=lambda i:None if i is None else float(x[i]+(half-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i]))
 left,right=interp(li),interp(ri)
 return {'peak_um':float(x[k]),'left_um':left,'right_um':right,'fwhm_um':None if left is None or right is None else right-left}
def edge(a):return float((a[0,:].sum()+a[-1,:].sum()+a[1:-1,0].sum()+a[1:-1,-1].sum())/a.sum())
lo=np.load(LOW);hi=np.load(HIGH)
for key in ('pixel_x_index','pixel_y_index','profile_x_um'):
 if not np.array_equal(lo[key],hi[key]):raise SystemExit('coordinate mismatch: '+key)
if not np.array_equal(lo['area_weight'],hi['area_weight']):raise SystemExit('area weight mismatch')
a=np.asarray(lo['pixel_map'],float);b=np.asarray(hi['pixel_map'],float);p=np.asarray(lo['profile'],float);q=np.asarray(hi['profile'],float);x=np.asarray(lo['profile_x_um'],float)
disp=5442.758637266451;fa=fwhm(x,p);fb=fwhm(x,q);na=a/a.sum();nb=b/b.sum();pn=p/p.max();qn=q/q.max()
change=(fb['fwhm_um']-fa['fwhm_um'])/disp;rel=abs(fb['fwhm_um']-fa['fwhm_um'])/fa['fwhm_um']
out={'identity':'paired node19 pupil-grid refinement; same p401 ROI, GL3 pixel integration and projection bins; selected-node diagnostic only','inputs_sha256':{'low_npz':sha(LOW),'high_npz':sha(HIGH),'low_result':sha(LOW.parent/'result.json'),'high_result':sha(HIGH.parent/'result.json')},'low_nr32_nphi64':{'fwhm_um':fa['fwhm_um'],'fwhm_nm':fa['fwhm_um']/disp,'crossings':fa,'roi_edge_fraction':edge(a)},'high_nr64_nphi128':{'fwhm_um':fb['fwhm_um'],'fwhm_nm':fb['fwhm_um']/disp,'crossings':fb,'roi_edge_fraction':edge(b)},'delta_high_minus_low_nm':change,'relative_fwhm_change':rel,'normalized_map_max_abs_delta':float(np.max(abs(nb-na))),'normalized_map_rmse':float(np.sqrt(np.mean((nb-na)**2))),'normalized_profile_max_abs_delta':float(np.max(abs(qn-pn))),'normalized_profile_l1_delta':float(np.sum(abs(qn-pn))/np.sum(abs(pn))),'edge_fraction_delta':edge(b)-edge(a),'gates':{'abs_nm_le_0.0005':abs(change)<=0.0005,'relative_le_3pct':rel<=0.03},'limits':['node19 only, not 37-node core','one wavelength/order/fiber','local square ROI with non-negligible edge power','candidate extraction, not frozen calibration operator','pupil grid only; no fullband conclusion']}
OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT.relative_to(ROOT)).replace('\\','/'),'sha256':sha(OUT),'low_fwhm_nm':out['low_nr32_nphi64']['fwhm_nm'],'high_fwhm_nm':out['high_nr64_nphi128']['fwhm_nm'],'delta_nm':change,'relative_change':rel,'edge_fractions':[out['low_nr32_nphi64']['roi_edge_fraction'],out['high_nr64_nphi128']['roi_edge_fraction']]},indent=2))
