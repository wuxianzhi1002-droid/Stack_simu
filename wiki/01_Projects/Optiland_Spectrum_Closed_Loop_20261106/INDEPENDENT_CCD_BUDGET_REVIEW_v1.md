# 独立CCD功率、电子数与探测器单位审查

实际帧落盘后，从仓库根目录以项目Python环境执行代码块；输入功率/光子基准独立来自根解析真值预算。仅只读执行端目录。

```python
from pathlib import Path
import json,csv,re,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1]);h=6.62607015e-34;c=299792458.
lines=list(csv.DictReader((folder/'truth_lines.csv').open(encoding='utf-8-sig')));actual_lines=sorted((float(r['center_nm']),float(r['power_W'])) for r in lines);expected_lines=sorted((r['center_nm'],r['power_W']) for r in truth['line_truth']);assert len(actual_lines)==len(expected_lines)==21
assert np.max(np.abs(np.array(actual_lines)[:,0]-np.array(expected_lines)[:,0]))<1e-9
assert np.allclose(np.array(actual_lines)[:,1],np.array(expected_lines)[:,1],rtol=1e-12,atol=1e-24)
tag='_step001'
budget=json.loads((folder/('ccd_energy_budget'+tag+'.json')).read_text(encoding='utf-8'));frames={};metrics={}
for kind,name,p_expected,ne_expected in [('science','science_ccd_frame.npz',truth['power_after_assumed_optical_throughput_W_before_geometric_loss'],truth['expected_total_photoelectrons_before_geometric_loss']),('flat','flat_ccd_frame.npz',1e-10,.1*.8*(1e-10*400e-9)/(h*c))]:
 path=folder/(Path(name).stem+tag+'.npz');z=np.load(path);p=z['pixel_power_W'];ne=z['expected_electrons'];adu=z['expected_ADU'];exposure=float(z['exposure_s']);gain=float(z['gain_e_per_ADU']);bias=float(z['bias_ADU']);dark=float(z['dark_e_per_pixel_s']);assert p.shape==ne.shape==adu.shape==(2048,2048);assert np.isfinite(p).all() and np.isfinite(ne).all() and np.isfinite(adu).all() and p.min()>=0 and ne.min()>=0
 assert abs(exposure-.1)<1e-14 and gain==2 and bias==100 and abs(dark-.02)<1e-14
 relation=float(np.max(np.abs(adu-(ne+exposure*dark)/gain-bias)));assert relation<1e-8
 p_sum=float(p.sum());ne_sum=float(ne.sum());p_rel=(p_sum-p_expected)/p_expected;ne_rel=(ne_sum-ne_expected)/ne_expected
 assert abs(p_rel)<1e-3 and abs(ne_rel)<1e-3,{'frame':kind,'power_relative_error':p_rel,'electron_relative_error':ne_rel}
 frames[kind]=(p,ne,adu);metrics[kind]={'pixel_power_sum_W':p_sum,'photoelectron_sum':ne_sum,'independent_power_relative_error':p_rel,'independent_photoelectron_relative_error':ne_rel,'max_ADU_relation_residual':relation,'occupied_power_pixels':int(np.count_nonzero(p)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
science_sum=metrics['science']['pixel_power_sum_W'];account=budget['input_W']-budget['eta_loss_W']-budget['optical_loss_W']-budget['geometric_clip_W']-science_sum;account_rel=account/budget['input_W'];assert abs(account_rel)<1e-8
assert abs(budget['science_deposited_W']-science_sum)/science_sum<1e-10
# Native weighted order-center paths should be sampled by a properly integrated continuum; exact zeros diagnose spectral rendering holes.
center_rows=[]
for path in sorted((folder/'native_anchors').glob('order_*_anchors.npz')):
 z=np.load(path);wl=z['wavelength_nm'];xy=z['coords_mm'];weights=z['ray_weights'].astype(float);weights/=weights.sum();centers=np.einsum('nrq,r->nq',xy,weights);q=np.linspace(wl.min(),wl.max(),601)[1:-1];uv=PchipInterpolator(wl,centers,axis=0)(q);ix=np.floor(uv[:,0]/.0135+1024).astype(int);iy=np.floor(uv[:,1]/.0135+1024).astype(int);values=frames['flat'][0][iy,ix]
 center_rows.append({'order':int(path.stem.split('_')[1]),'center_samples':len(q),'zero_center_samples':int(np.sum(values==0)),'minimum_center_pixel_power_W':float(values.min())})
report={'status':'INDEPENDENT_CCD_RADIOMETRY_ACCOUNTING_REVIEW','truth_lines':21,'metrics':metrics,'energy_accounting_residual_relative':account_rel,'flat_zero_center_samples':sum(r['zero_center_samples'] for r in center_rows),'flat_total_center_samples':sum(r['center_samples'] for r in center_rows),'flat_center_diagnostic':center_rows,'render_budget_sha256':hashlib.sha256((folder/('ccd_energy_budget'+tag+'.json')).read_bytes()).hexdigest(),'scope':'Independent prescribed total optical power, photon energy, exposure/gain and image sum checks. Global energy conservation alone does not qualify wavelength sampling or recovered spectrum. Zero continuum pixels along native center paths are a diagnostic requiring examination/refinement.'}
print(json.dumps({k:v for k,v in report.items() if k!='flat_center_diagnostic'},ensure_ascii=False,indent=2))

```

## 实际执行结果

```json
{
  "status": "FAILED_AS_EXPECTED_FOR_UNCORRECTED_ELECTRON_FRAME",
  "exception": "AssertionError",
  "detail": "{'frame': 'science', 'power_relative_error': 1.9998690967521026e-10, 'electron_relative_error': -0.03596200260006367}",
  "scope": "This is a real saved-array numerical rejection, not a successful closure. Target must remove the retained400nm overwrite and save corrected version."
}
```
