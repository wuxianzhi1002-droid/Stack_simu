# 独立不确定度传播审查

读取实际转移表与CCD期望计数，独立按像元随机变量传播方差。与执行端程序无函数复用；无新随机模拟或执行端写入。项目Python环境、仓库根目录。

```python
from pathlib import Path
import numpy as np,csv,json
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';tag='phys_v2step002g64_geometryonly_finalv10';tr=np.load(folder/f'pixel_bin_transfer_{tag}.npz');pid=tr['pixel_id'].astype(np.int64);bid=tr['bin_id'].astype(np.int64);w=tr['fraction'].astype(float);nb=40000
key=pid*nb+bid;unique,inverse=np.unique(key,return_inverse=True);cw=np.bincount(inverse,weights=w);cp=unique//nb;cb=unique%nb
rows=list(csv.DictReader((folder/f'recovered_spectrum_{tag}.csv').open(encoding='utf-8-sig')));counts=np.array([float(r['science_electrons']) for r in rows]);fc=np.array([float(r['flat_electrons']) for r in rows]);R=np.array([float(r['response_e_per_J']) for r in rows]);P=np.array([float(r['power_W_per_nm']) for r in rows]);reported=np.array([float(r['uncertainty_detector_noise_approx_W_per_nm']) for r in rows])
vars=[]
for kind in ['science','flat']:
 frame=np.load(folder/f'{kind}_ccd_frame_phys_v2step002g64.npz')['expected_electrons'].ravel();base=np.maximum(frame,0)+.02*.1+3.**2
 naive=np.bincount(bid,weights=base[pid]*w*w,minlength=nb);correct=np.bincount(cb,weights=base[cp]*cw*cw,minlength=nb);vars.append((naive,correct))
naive_sigma=abs(P)*np.sqrt(vars[0][0]/counts**2+vars[1][0]/fc**2);correct_sigma=abs(P)*np.sqrt(vars[0][1]/counts**2+vars[1][1]/fc**2);rel=np.max(abs(naive_sigma-reported))/reported.max();assert rel<1e-12
ratio=correct_sigma/reported
report={'status':'UNCERTAINTY_VARIANCE_DUPLICATE_PIXEL_CONTRIBUTION_DEFECT_CONFIRMED','raw_triangle_transfer_records':len(pid),'unique_pixel_bin_pairs':len(unique),'duplicate_records':len(pid)-len(unique),'reported_sigma_matches_uncoalesced_formula':bool(rel<1e-12),'median_correct_to_reported_sigma_ratio':float(np.median(ratio)),'minimum_correct_to_reported_sigma_ratio':float(ratio.min()),'maximum_correct_to_reported_sigma_ratio':float(ratio.max()),'scope':'Exact algebra for independent CCD pixel noises under fixed fractional redistribution. Same pixel-bin triangle weights must be summed before squaring. Uses the declared Poisson+dark+readnoise model; ignores cross-bin covariance only after correctly calculating each diagonal variance. Mean spectrum is unchanged.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "UNCERTAINTY_VARIANCE_DUPLICATE_PIXEL_CONTRIBUTION_DEFECT_CONFIRMED",
  "raw_triangle_transfer_records": 1506808,
  "unique_pixel_bin_pairs": 753404,
  "duplicate_records": 753404,
  "reported_sigma_matches_uncoalesced_formula": true,
  "median_correct_to_reported_sigma_ratio": 1.3696389765660584,
  "minimum_correct_to_reported_sigma_ratio": 1.200340894553538,
  "maximum_correct_to_reported_sigma_ratio": 1.4142014416886215,
  "scope": "Exact algebra for independent CCD pixel noises under fixed fractional redistribution. Same pixel-bin triangle weights must be summed before squaring. Uses the declared Poisson+dark+readnoise model; ignores cross-bin covariance only after correctly calculating each diagonal variance. Mean spectrum is unchanged."
}
```
