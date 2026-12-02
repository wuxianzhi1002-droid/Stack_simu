# 独立单线二维校正对照

用冻结相机已保存加密单线数据以及本轮独立标定点，独立检查二维像元重分配与原主轴积分。项目Python环境，仓库根目录，无随机数、无新光学追迹。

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
for nsub in [8,16,32]:
 off=((np.arange(nsub)+.5)/nsub-.5)*.0135;offsets=np.array([(a,b) for a in off for b in off]);pts=(centers[:,None,:]+offsets[None,:,:]).reshape(-1,2);lambdas=inverse(pts);ww=np.repeat(pixel_power/(nsub*nsub),nsub*nsub);edges=np.arange(truth-.3,truth+.3000001,.001);prof=np.histogram(lambdas,bins=edges,weights=ww)[0];bincent=(edges[:-1]+edges[1:])/2;half=prof.max()/2;above=np.where(prof>=half)[0];a,b=above[[0,-1]];left=(a-1)+(half-prof[a-1])/(prof[a]-prof[a-1]);right=b+(half-prof[b])/(prof[b+1]-prof[b]);fw=(right-left)*.001
 rows.append({'pixel_subdivision':nsub,'relative_integrated_signal':float(prof.sum()),'centroid_nm':float(np.sum(lambdas*ww)/ww.sum()),'centroid_bias_nm':float(np.sum(lambdas*ww)/ww.sum()-truth),'calibrated_profile_outermost_half_max_width_nm':float(fw),'above_half_contiguous':bool(np.all(np.diff(above)==1))})
report={'status':'INDEPENDENT_SINGLE_LINE_RECTIFICATION_CONTROL','order':44,'input_lambda_nm':truth,'original_refined_ray_count':len(weights),'occupied_CCD_pixels':len(unique),'raw_main_axis_geometric_slit_pixel_width_nm':.06708739261833864,'inverse_map_training':'Only current9node x5height native calibration centers, scaled totaldegree3 inverse lambda map','results':rows,'scope':'Root-only sparse-pixel control from previously frozen single-line CCD hit data, normalized integrated power1. Independent from the target closure implementation. Pixel-area redistribution is a documented assumed intra-pixel reconstruction, no deconvolution, no diffraction, and no full-band science acceptance. Low-subdivision histogram aliasing must not be misread as resolution gain.'}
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
      "pixel_subdivision": 8,
      "relative_integrated_signal": 0.9999999999999869,
      "centroid_nm": 588.3886467560976,
      "centroid_bias_nm": -5.341022415450425e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.06348284753720282,
      "above_half_contiguous": false
    },
    {
      "pixel_subdivision": 16,
      "relative_integrated_signal": 0.9999999999999811,
      "centroid_nm": 588.3886467548424,
      "centroid_bias_nm": -5.353574579203269e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.07445992516166638,
      "above_half_contiguous": false
    },
    {
      "pixel_subdivision": 32,
      "relative_integrated_signal": 1.0000000000000229,
      "centroid_nm": 588.3886467545286,
      "centroid_bias_nm": -5.356712335924385e-07,
      "calibrated_profile_outermost_half_max_width_nm": 0.06917555856800266,
      "above_half_contiguous": false
    }
  ],
  "scope": "Root-only sparse-pixel control from previously frozen single-line CCD hit data, normalized integrated power1. Independent from the target closure implementation. Pixel-area redistribution is a documented assumed intra-pixel reconstruction, no deconvolution, no diffraction, and no full-band science acceptance. Low-subdivision histogram aliasing must not be misread as resolution gain."
}
```
