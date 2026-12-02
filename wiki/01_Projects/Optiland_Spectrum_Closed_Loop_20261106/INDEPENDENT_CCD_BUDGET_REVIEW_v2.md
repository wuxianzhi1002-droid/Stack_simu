# 独立CCD辐射与单位审查 v2

使用明确修正后v2源代码生成的phys_v2step001帧；旧失败审查和帧保留。额外逐像元反算有效波长，拒绝统一400nm换算或只修总和的替代。项目环境，仓库根目录，只读执行端文件。

```python
from pathlib import Path
import json,csv,re,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1]);h=6.62607015e-34;c=299792458.
lines=list(csv.DictReader((folder/'truth_lines_phys_v2step001.csv').open(encoding='utf-8-sig')));actual_lines=sorted((float(r['center_nm']),float(r['power_W'])) for r in lines);expected_lines=sorted((r['center_nm'],r['power_W']) for r in truth['line_truth']);assert len(actual_lines)==len(expected_lines)==21
assert np.max(np.abs(np.array(actual_lines)[:,0]-np.array(expected_lines)[:,0]))<1e-9
assert np.allclose(np.array(actual_lines)[:,1],np.array(expected_lines)[:,1],rtol=1e-12,atol=1e-24)
tag='_phys_v2step001'
budget=json.loads((folder/('ccd_energy_budget'+tag+'.json')).read_text(encoding='utf-8'));frames={};metrics={}
for kind,name,p_expected,ne_expected in [('science','science_ccd_frame.npz',truth['power_after_assumed_optical_throughput_W_before_geometric_loss'],truth['expected_total_photoelectrons_before_geometric_loss']),('flat','flat_ccd_frame.npz',1e-10,.1*.8*(1e-10*400e-9)/(h*c))]:
 path=folder/(Path(name).stem+tag+'.npz');z=np.load(path);p=z['pixel_power_W'];ne=z['expected_electrons'];adu=z['expected_ADU'];exposure=float(z['exposure_s']);gain=float(z['gain_e_per_ADU']);bias=float(z['bias_ADU']);dark=float(z['dark_e_per_pixel_s']);assert p.shape==ne.shape==adu.shape==(2048,2048);assert np.isfinite(p).all() and np.isfinite(ne).all() and np.isfinite(adu).all() and p.min()>=0 and ne.min()>=0
 assert abs(exposure-.1)<1e-14 and gain==2 and bias==100 and abs(dark-.02)<1e-14
 relation=float(np.max(np.abs(adu-(ne+exposure*dark)/gain-bias)));assert relation<1e-8
 p_sum=float(p.sum());ne_sum=float(ne.sum());p_rel=(p_sum-p_expected)/p_expected;ne_rel=(ne_sum-ne_expected)/ne_expected
 assert abs(p_rel)<1e-3 and abs(ne_rel)<1e-3,{'frame':kind,'power_relative_error':p_rel,'electron_relative_error':ne_rel}
 active=p>0;lambda_effective_nm=ne[active]*h*c/(.8*exposure*p[active])*1e9;assert lambda_effective_nm.min()<210 and lambda_effective_nm.max()>590 and lambda_effective_nm.min()>=199.99 and lambda_effective_nm.max()<=600.01
 frames[kind]=(p,ne,adu);metrics[kind]={'pixel_power_sum_W':p_sum,'photoelectron_sum':ne_sum,'independent_power_relative_error':p_rel,'independent_photoelectron_relative_error':ne_rel,'max_ADU_relation_residual':relation,'effective_lambda_min_nm':float(lambda_effective_nm.min()),'effective_lambda_max_nm':float(lambda_effective_nm.max()),'occupied_power_pixels':int(np.count_nonzero(p)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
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

## 实际执行输出

```json
{
  "status": "INDEPENDENT_CCD_RADIOMETRY_ACCOUNTING_REVIEW",
  "truth_lines": 21,
  "metrics": {
    "science": {
      "pixel_power_sum_W": 1.2220390069244034e-10,
      "photoelectron_sum": 20420396.137514103,
      "independent_power_relative_error": 1.9998690967521026e-10,
      "independent_photoelectron_relative_error": 1.7827029066923928e-10,
      "max_ADU_relation_residual": 9.094947017729282e-13,
      "effective_lambda_min_nm": 200.0049845543716,
      "effective_lambda_max_nm": 599.9950007371473,
      "occupied_power_pixels": 306849,
      "sha256": "8cda292ecf519ea1cff907ea6ad0a40cbb622c7e3218df368bb06a378dd0f9c1"
    },
    "flat": {
      "pixel_power_sum_W": 9.999999999999411e-11,
      "photoelectron_sum": 16109173.016135808,
      "independent_power_relative_error": -5.893661864440322e-14,
      "independent_photoelectron_relative_error": -5.365063423041154e-14,
      "max_ADU_relation_residual": 2.842170943040401e-14,
      "effective_lambda_min_nm": 200.00498455437184,
      "effective_lambda_max_nm": 599.9950007371473,
      "occupied_power_pixels": 306815,
      "sha256": "ae3d81cab33c72a56e5d3623be2a0ff68b5b35ca81258298c3d149bfac2d1ca0"
    }
  },
  "energy_accounting_residual_relative": 1.6131257878209147e-15,
  "flat_zero_center_samples": 0,
  "flat_total_center_samples": 52712,
  "flat_center_diagnostic": [
    {
      "order": 44,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.0811447607155244e-15
    },
    {
      "order": 45,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.0142984104843105e-15
    },
    {
      "order": 46,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 9.538459239994452e-16
    },
    {
      "order": 47,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 9.699988233638835e-16
    },
    {
      "order": 48,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 7.906166847873572e-16
    },
    {
      "order": 49,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 8.913810979991187e-16
    },
    {
      "order": 50,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 8.225184711608506e-16
    },
    {
      "order": 51,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.176089646785126e-16
    },
    {
      "order": 52,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 7.798076173447717e-16
    },
    {
      "order": 53,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.622048968568709e-16
    },
    {
      "order": 54,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.676254935112446e-16
    },
    {
      "order": 55,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.730026677275062e-16
    },
    {
      "order": 56,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.679471437098813e-16
    },
    {
      "order": 57,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.321950741913441e-16
    },
    {
      "order": 58,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.213937412378514e-16
    },
    {
      "order": 59,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.836511764452914e-16
    },
    {
      "order": 60,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.570498578971723e-16
    },
    {
      "order": 61,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.515593328755921e-16
    },
    {
      "order": 62,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.281753218479439e-16
    },
    {
      "order": 63,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.204418230267212e-16
    },
    {
      "order": 64,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.241384967577275e-16
    },
    {
      "order": 65,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.353527006753208e-16
    },
    {
      "order": 66,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.9370203408064587e-16
    },
    {
      "order": 67,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.2288362508239984e-16
    },
    {
      "order": 68,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.657893721257837e-16
    },
    {
      "order": 69,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.663041586433786e-16
    },
    {
      "order": 70,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.025401762916962e-16
    },
    {
      "order": 71,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.349422533798416e-16
    },
    {
      "order": 72,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.33276887121237e-16
    },
    {
      "order": 73,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.126688573812475e-16
    },
    {
      "order": 74,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.125620577446253e-16
    },
    {
      "order": 75,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.904708943802458e-16
    },
    {
      "order": 76,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.091965931297155e-16
    },
    {
      "order": 77,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.2137843846942647e-16
    },
    {
      "order": 78,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.158552359355894e-16
    },
    {
      "order": 79,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.921913782025224e-16
    },
    {
      "order": 80,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.880979296499511e-16
    },
    {
      "order": 81,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.423841504082329e-16
    },
    {
      "order": 82,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.39019319801819e-16
    },
    {
      "order": 83,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.433710259115209e-16
    },
    {
      "order": 84,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.775427476712981e-16
    },
    {
      "order": 85,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.699010852014514e-16
    },
    {
      "order": 86,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.630752078064391e-16
    },
    {
      "order": 87,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.744578319612882e-16
    },
    {
      "order": 88,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.472030884263801e-16
    },
    {
      "order": 89,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.571619935786951e-16
    },
    {
      "order": 90,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.899435079965517e-16
    },
    {
      "order": 91,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.996357210794901e-16
    },
    {
      "order": 92,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.957576066729279e-16
    },
    {
      "order": 93,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.623212239498587e-16
    },
    {
      "order": 94,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.511145383745791e-16
    },
    {
      "order": 95,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.392872417494843e-16
    },
    {
      "order": 96,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.715088277504947e-16
    },
    {
      "order": 97,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.71232151274857e-16
    },
    {
      "order": 98,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.802745366713525e-16
    },
    {
      "order": 99,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.798022915271542e-16
    },
    {
      "order": 100,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.710638008560225e-16
    },
    {
      "order": 101,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.713607984594001e-16
    },
    {
      "order": 102,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.310938752927672e-16
    },
    {
      "order": 103,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.024984027755117e-16
    },
    {
      "order": 104,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.650716844161397e-16
    },
    {
      "order": 105,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.638486005490114e-16
    },
    {
      "order": 106,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.461925031395636e-16
    },
    {
      "order": 107,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.438215970988348e-16
    },
    {
      "order": 108,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.715522340719808e-16
    },
    {
      "order": 109,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.696813748575591e-16
    },
    {
      "order": 110,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.117391728004327e-16
    },
    {
      "order": 111,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.389057316897815e-16
    },
    {
      "order": 112,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.369053498047676e-16
    },
    {
      "order": 113,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.488059895630283e-16
    },
    {
      "order": 114,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.841020219810795e-16
    },
    {
      "order": 115,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.373138815437505e-16
    },
    {
      "order": 116,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.154366553525544e-16
    },
    {
      "order": 117,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.3657180649158213e-16
    },
    {
      "order": 118,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.798240621489002e-16
    },
    {
      "order": 119,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.9804877446338393e-16
    },
    {
      "order": 120,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.772732713313741e-16
    },
    {
      "order": 121,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.3812663547441064e-16
    },
    {
      "order": 122,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.1196974388199217e-16
    },
    {
      "order": 123,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.846380213695035e-16
    },
    {
      "order": 124,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.790910068361317e-16
    },
    {
      "order": 125,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.519012718087929e-16
    },
    {
      "order": 126,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.320280919051126e-16
    },
    {
      "order": 127,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.992109070137434e-16
    },
    {
      "order": 128,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.1740643926865111e-16
    },
    {
      "order": 129,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.7588208268567185e-16
    },
    {
      "order": 130,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.437256456665005e-16
    },
    {
      "order": 131,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.0008045659066991e-16
    }
  ],
  "render_budget_sha256": "a41bd53ae615b48827dc4a410bce218e53edb83da0f9493b63241c480f95bdf2",
  "scope": "Independent prescribed total optical power, photon energy, exposure/gain and image sum checks. Global energy conservation alone does not qualify wavelength sampling or recovered spectrum. Zero continuum pixels along native center paths are a diagnostic requiring examination/refinement."
}
```
