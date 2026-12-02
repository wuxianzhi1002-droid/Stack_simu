# 最终v7/v12不确定度传播独立审查

项目Python环境，只读实际转移表、CCD期望值与最终CSV；不进行随机重采样。

```python
from pathlib import Path
import numpy as np,csv,json
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';tag='phys_v2step002g64_geometryonly_finalv12';tr=np.load(folder/f'pixel_bin_transfer_{tag}.npz');pid=tr['pixel_id'].astype(np.int64);bid=tr['bin_id'].astype(np.int64);w=tr['fraction'].astype(float);nb=40000
key=pid*nb+bid;unique,inverse=np.unique(key,return_inverse=True);cw=np.bincount(inverse,weights=w);cp=unique//nb;cb=unique%nb
rows=list(csv.DictReader((folder/f'recovered_spectrum_{tag}.csv').open(encoding='utf-8-sig')));counts=np.array([float(r['science_electrons']) for r in rows]);fc=np.array([float(r['flat_electrons']) for r in rows]);R=np.array([float(r['response_e_per_J']) for r in rows]);P=np.array([float(r['power_W_per_nm']) for r in rows]);reported=np.array([float(r['uncertainty_detector_noise_approx_W_per_nm']) for r in rows])
vars=[]
for kind in ['science','flat']:
 frame=np.load(folder/f'{kind}_ccd_frame_phys_v2step002g64.npz')['expected_electrons'].ravel();base=np.maximum(frame,0)+.02*.1+3.**2
 naive=np.bincount(bid,weights=base[pid]*w*w,minlength=nb);correct=np.bincount(cb,weights=base[cp]*cw*cw,minlength=nb);vars.append((naive,correct))
naive_sigma=abs(P)*np.sqrt(vars[0][0]/counts**2+vars[1][0]/fc**2);correct_sigma=abs(P)*np.sqrt(vars[0][1]/counts**2+vars[1][1]/fc**2);rel=float(np.max(abs(correct_sigma-reported))/reported.max());assert rel<1e-12
import importlib.util,sys,hashlib
sys.dont_write_bytecode=True
source=folder/'extract_spectrum_v7.py';spec=importlib.util.spec_from_file_location('independent_uncertainty_core',source);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
settings={'n_lambda_bins':1,'science_exposure_s':.1,'dark_e_per_pixel_s':.02,'read_noise_e_rms':3.}
cal={'orders':np.array([44]),'pixel_id':np.array([0,0]),'bin_id':np.array([0,0]),'order_row':np.array([0,0]),'fraction':np.array([.5,.5])}
v=float(mod.variance_by_order(np.array([1.]),cal,settings)[0,0]);assert abs(v-10.002)<1e-12
vn=float(mod.variance_by_order(np.array([-1.]),cal,settings)[0,0]);assert abs(vn-9.002)<1e-12
report={'status':'INDEPENDENT_DIAGONAL_NOISE_VARIANCE_PASS','spectrum_sha256':hashlib.sha256((folder/f'recovered_spectrum_{tag}.csv').read_bytes()).hexdigest(),'extractor_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'raw_transfer_records':len(pid),'unique_pixel_bin_pairs':len(unique),'duplicate_records':len(pid)-len(unique),'relative_max_reported_sigma_residual':rel,'duplicate_weight_unit_case_expected_variance':10.002,'duplicate_weight_unit_case_actual_variance':v,'negative_measured_signal_case_expected_variance':9.002,'negative_measured_signal_case_actual_variance':vn,'sigma_relative_to_mean_median':float(np.median(reported/P)),'scope':'Independent diagonal per-bin noise variance under prescribed independent photon+dark+read noise for science and flat. Same-pixel contributions coalesced before squaring. Cross-bin resampling covariance and optical/flat-source systematic calibration uncertainty are not included; no noisy-frame measurement validation.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_DIAGONAL_NOISE_VARIANCE_PASS",
  "spectrum_sha256": "68ff1014c687743845ddb6d6aceb39d3d461dd0e9591ecc018e6a9a0745e0771",
  "extractor_sha256": "a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f",
  "raw_transfer_records": 753404,
  "unique_pixel_bin_pairs": 753404,
  "duplicate_records": 0,
  "relative_max_reported_sigma_residual": 4.586166416146829e-16,
  "duplicate_weight_unit_case_expected_variance": 10.002,
  "duplicate_weight_unit_case_actual_variance": 10.002,
  "negative_measured_signal_case_expected_variance": 9.002,
  "negative_measured_signal_case_actual_variance": 9.002,
  "sigma_relative_to_mean_median": 0.07312783296752134,
  "scope": "Independent diagonal per-bin noise variance under prescribed independent photon+dark+read noise for science and flat. Same-pixel contributions coalesced before squaring. Cross-bin resampling covariance and optical/flat-source systematic calibration uncertainty are not included; no noisy-frame measurement validation."
}
```
