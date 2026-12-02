from pathlib import Path
import numpy as np,json,csv
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
cache={};cover=[];pixels=np.zeros((2048,2048),dtype=bool)
for m in range(44,132):
 choices=([p/'order_044_native_merged_v1.npz'] if m==44 else [])+[p/f'order_{m:03d}_native_v4p3.npz',p/f'order_{m:03d}_native_v2p3.npz']
 f=next(x for x in choices if x.exists()); z=np.load(f); cache[m]={k:z[k] for k in z.files}
 w=z['wavelength_nm']; xy=z['coords_mm']; valid=z['valid']; weights=z['ray_weights']; assert xy.shape==(17,4704,2)
 for i,lam in enumerate(w):
  ok=valid[i]&np.isfinite(xy[i]).all(axis=1); inside=ok&(np.max(np.abs(xy[i]),axis=1)<=13.824)
  uv=xy[i,inside]; ij=np.floor(uv/.0135+1024).astype(int);ij=np.clip(ij,0,2047);pixels[ij[:,1],ij[:,0]]=True
  cover.append({'order':m,'node':i,'wavelength_nm':float(lam),'count':len(ok),'valid':int(ok.sum()),'inside':int(inside.sum()),'invalid_weight':float(weights[~inside].sum()),'minimum_edge_margin_mm':float(np.min(13.824-np.max(np.abs(uv),axis=1))) if len(uv) else None,'u_min_mm':float(uv[:,0].min()) if len(uv) else None,'u_max_mm':float(uv[:,0].max()) if len(uv) else None,'v_min_mm':float(uv[:,1].min()) if len(uv) else None,'v_max_mm':float(uv[:,1].max()) if len(uv) else None})
def savecsv(name,rows):
 with (p/name).open('x',newline='',encoding='utf8') as h:
  wr=csv.DictWriter(h,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
savecsv('stage2_sampled_detector_coverage_v1.csv',cover)
pairs=[]
for m in range(44,131):
 a,b=cache[m],cache[m+1];wa,wb=a['wavelength_nm'],b['wavelength_nm'];assert a['valid'].all() and b['valid'].all()
 lo=max(m*wa[0],(m+1)*wb[0]);hi=min(m*wa[-1],(m+1)*wb[-1]);assert hi>lo
 fa=PchipInterpolator(wa,a['coords_mm'],axis=0,extrapolate=False);fb=PchipInterpolator(wb,b['coords_mm'],axis=0,extrapolate=False)
 for k,q in enumerate(np.linspace(lo,hi,5)):
  la=np.clip(q/m,wa[0],wa[-1]);lb=np.clip(q/(m+1),wb[0],wb[-1]);A=fa(la);B=fb(lb)
  u0=max(A[:,0].min(),B[:,0].min());u1=min(A[:,0].max(),B[:,0].max());gaps=[]
  if u1>u0:
   for u in np.linspace(u0,u1,81):
    du=max((u1-u0)/80*1.5,1e-7);va=A[np.abs(A[:,0]-u)<=du,1];vb=B[np.abs(B[:,0]-u)<=du,1]
    if len(va) and len(vb):gaps.append(float(max(va.min(),vb.min())-min(va.max(),vb.max())))
  observed_error=float(np.nanmax(a['holdout_error_mm'])+np.nanmax(b['holdout_error_mm']))
  pairs.append({'observed_holdout_error_sum_mm':observed_error,'observed_error_adjusted_gap_mm':min(gaps)-observed_error if gaps else None,'order':m,'next_order':m+1,'q_sample':k,'q_nm':float(q),'lambda_nm':float(la),'next_lambda_nm':float(lb),'common_u_width_mm':float(max(0,u1-u0)),'sampled_cross_gap_mm':min(gaps) if gaps else None,'sampled_u_comparisons':len(gaps)})
savecsv('stage2_adjacent_order_sampled_gaps_v1.csv',pairs)
fig,ax=plt.subplots(figsize=(10,9))
for m,z in cache.items():
 xy=z['coords_mm'];v=z['valid'];centers=np.array([np.average(xy[i,v[i]],axis=0,weights=z['ray_weights'][v[i]]) for i in range(17)])
 ax.plot(centers[:,0],centers[:,1],lw=.7);ax.text(*centers[8],str(m),fontsize=4)
ax.add_patch(plt.Rectangle((-13.824,-13.824),27.648,27.648,fill=False,color='black'));ax.set_aspect('equal');ax.set_xlabel('CCD u (mm)');ax.set_ylabel('CCD v (mm)');ax.set_title('Native 17-node weighted ray centroids per order; not PSF');fig.tight_layout();fig.savefig(p/'stage2_order_centroids_v1.png',dpi=200);plt.close(fig)
finite=[x for x in pairs if x['sampled_cross_gap_mm'] is not None]
summary={'scope':'17 discrete native wavelength nodes per order; matched-q positions interpolated from those nodes','orders':88,'science_cases':len(cover),'sampled_ray_records':sum(x['count'] for x in cover),'valid_inside_ray_records':sum(x['inside'] for x in cover),'occupied_pixels_at_sampled_nodes':int(pixels.sum()),'minimum_native_edge_margin_mm':min(x['minimum_edge_margin_mm'] for x in cover if x['minimum_edge_margin_mm'] is not None),'adjacent_order_pairs':87,'matched_q_samples':len(pairs),'pair_samples_without_comparable_u':len(pairs)-len(finite),'minimum_sampled_cross_gap':min(finite,key=lambda x:x['sampled_cross_gap_mm']) if finite else None,'minimum_observed_error_adjusted_gap':min(finite,key=lambda x:x['observed_error_adjusted_gap_mm']) if finite else None,'limitations':['Discrete source and wavelength samples only; not continuous coverage proof.','PCHIP holdout errors are observed at one independent point, not certified interpolation error bounds.','Geometric ray footprints are not diffraction PSFs, throughput, or extraction/crosstalk results.','OAP path status is inferred from sampled trajectory turns or separate stage1 stop diagnostics, not full interaction logs.']}
(p/'stage2_sampled_geometry_summary_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf8');print(json.dumps(summary,indent=2))
