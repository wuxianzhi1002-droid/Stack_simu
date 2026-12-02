# 独立单线二维校正对照 v2

v1少量子像元点直方图出现明显采样混叠，不能据其线宽判断性能。此版用分片线性波长映射下的均匀三角形面积CDF精确分配像元能量，逐级细分约束多项式曲率；保留原始版本。项目环境与冻结输入同代码块。

```python
from pathlib import Path
import csv,json,hashlib
import numpy as np
repo=Path.cwd();new=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';old=repo/'work/01_simulation_models/optiland_paper_camera_20261106_v1';rr=[r for r in csv.DictReader((new/'calibration_centroids_raw.csv').open(encoding='utf-8-sig')) if int(r['order_m'])==44 and int(r['fit_node'])==1]
xy=np.array([[float(r['u_mm']),float(r['v_mm'])] for r in rr]);lam=np.array([float(r['wavelength_nm']) for r in rr]);origin=xy.mean(axis=0);scale=np.ptp(xy,axis=0)/2;lc=(lam.min()+lam.max())/2;ls=(lam.max()-lam.min())/2;terms=[(i,j) for i in range(4) for j in range(4-i)]
def design(q):
 q=(q-origin)/scale;return np.column_stack([q[:,0]**i*q[:,1]**j for i,j in terms])
coeff=np.linalg.lstsq(design(xy),(lam-lc)/ls,rcond=None)[0]
def inverse(q):return design(q)@coeff*ls+lc
z=np.load(old/'line_profile_dense_44_588nm.npz');ix=z['refined_pixel_i'];iy=z['refined_pixel_j'];weights=z['refined_weights']*z['refined_intensity'];assert z['refined_valid'].all();assert abs(weights.sum()-1)<1e-12
ids=iy*2048+ix;unique,rev=np.unique(ids,return_inverse=True);pixel_power=np.bincount(rev,weights=weights);centers=np.column_stack([(unique%2048-1023.5)*.0135,(unique//2048-1023.5)*.0135]);truth=588.3886472901999
rows=[]
def tri_cdf(edges,values):
 aa,bb,cc=np.sort(values);out=np.zeros_like(edges);out[edges>=cc]=1.
 mid=(edges>=aa)&(edges<bb)
 if bb>aa and cc>aa:out[mid]=(edges[mid]-aa)**2/((bb-aa)*(cc-aa))
 mid=(edges>=bb)&(edges<cc)
 if cc>aa and cc>bb:out[mid]=1-(cc-edges[mid])**2/((cc-aa)*(cc-bb))
 return out
edges=np.arange(truth-.3,truth+.3000001,.001);bincent=(edges[:-1]+edges[1:])/2
for nsub in [1,2,4,8]:
 offsets=(np.arange(nsub+1)/nsub-.5)*.0135;offgrid=np.array([(a,b) for a in offsets for b in offsets]);mapped=inverse((centers[:,None,:]+offgrid[None,:,:]).reshape(-1,2)).reshape(len(centers),nsub+1,nsub+1);prof=np.zeros(len(edges)-1);centroid=0.
 for pixel_i,energy in enumerate(pixel_power):
  for ia in range(nsub):
   for ib in range(nsub):
    corners=[mapped[pixel_i,ia,ib],mapped[pixel_i,ia+1,ib],mapped[pixel_i,ia+1,ib+1],mapped[pixel_i,ia,ib+1]]
    for idx in [[0,1,2],[0,2,3]]:
     values=np.array([corners[q] for q in idx]);part=energy/(2*nsub*nsub);prof+=part*np.diff(tri_cdf(edges,values));centroid+=part*values.mean()
 half=prof.max()/2;above=np.where(prof>=half)[0];a,b=above[[0,-1]];left=(a-1)+(half-prof[a-1])/(prof[a]-prof[a-1]);right=b+(half-prof[b])/(prof[b+1]-prof[b]);fw=(right-left)*.001
 rows.append({'piecewise_affine_pixel_subdivision':nsub,'relative_integrated_signal':float(prof.sum()),'centroid_nm':float(centroid/pixel_power.sum()),'centroid_bias_nm':float(centroid/pixel_power.sum()-truth),'calibrated_profile_outermost_half_max_width_nm':float(fw),'above_half_contiguous':bool(np.all(np.diff(above)==1))})
report={'status':'INDEPENDENT_SINGLE_LINE_RECTIFICATION_CONTROL','order':44,'input_lambda_nm':truth,'original_refined_ray_count':len(weights),'occupied_CCD_pixels':len(unique),'raw_main_axis_geometric_slit_pixel_width_nm':.06708739261833864,'inverse_map_training':'Only current9node x5height native calibration centers, scaled totaldegree3 inverse lambda map','results':rows,'redistribution':'Exact uniform triangle-area CDF for a piecewise-affine wavelength map within each CCD pixel. Pixel-grid subdivision bounds the small inverse-polynomial curvature. Unlike discrete subpixel point histograms, this avoids subpixel aliasing.', 'scope':'Root-only sparse-pixel control from previously frozen single-line CCD hit data, normalized integrated power1. Independent from the target closure implementation. Pixel-area redistribution is a documented assumed intra-pixel reconstruction, no deconvolution, no diffraction, and no full-band science acceptance. Low-subdivision histogram aliasing must not be misread as resolution gain.'}
print(json.dumps(report,ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_SINGLE_LINE_RECTIFICATION_CONTROL",
  "order": 44,
  "input_lambda_nm": 588.3886472901999,
  "original_refined_ray_count": 108160,
  "occupied_CCD_pixels": 49,
  "raw_main_axis_geometric_slit_pixel_width_nm": 0.06708739261833864,
  "inverse_map_training": "Only current9node x5height native calibration centers, scaled totaldegree3 inverse lambda map",
  "results": [
    {
      "piecewise_affine_pixel_subdivision": 1,
      "relative_integrated_signal": 1.0000000000000036,
      "centroid_nm": 588.3886465436804,
      "centroid_bias_nm": -7.465195039912942e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.06621062012134946,
      "above_half_contiguous": true
    },
    {
      "piecewise_affine_pixel_subdivision": 2,
      "relative_integrated_signal": 1.0000000000000036,
      "centroid_nm": 588.3886467017384,
      "centroid_bias_nm": -5.884614893147955e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.06621090941140835,
      "above_half_contiguous": true
    },
    {
      "piecewise_affine_pixel_subdivision": 4,
      "relative_integrated_signal": 1.0000000000000036,
      "centroid_nm": 588.3886467412535,
      "centroid_bias_nm": -5.489463319463539e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.0662110236270426,
      "above_half_contiguous": true
    },
    {
      "piecewise_affine_pixel_subdivision": 8,
      "relative_integrated_signal": 1.0000000000000036,
      "centroid_nm": 588.3886467511312,
      "centroid_bias_nm": -5.390686510509113e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.06621106886082333,
      "above_half_contiguous": true
    }
  ],
  "redistribution": "Exact uniform triangle-area CDF for a piecewise-affine wavelength map within each CCD pixel. Pixel-grid subdivision bounds the small inverse-polynomial curvature. Unlike discrete subpixel point histograms, this avoids subpixel aliasing.",
  "scope": "Root-only sparse-pixel control from previously frozen single-line CCD hit data, normalized integrated power1. Independent from the target closure implementation. Pixel-area redistribution is a documented assumed intra-pixel reconstruction, no deconvolution, no diffraction, and no full-band science acceptance. Low-subdivision histogram aliasing must not be misread as resolution gain."
}
```
