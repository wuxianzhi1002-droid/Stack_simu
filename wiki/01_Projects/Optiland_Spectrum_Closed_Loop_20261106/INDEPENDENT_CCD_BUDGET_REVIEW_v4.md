# 最终Gauss64帧CCD预算独立审查

保留历史审查，只读读取执行端实际文件；项目Python环境，仓库根目录运行。

```python
from pathlib import Path
import json,csv,re,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1]);h=6.62607015e-34;c=299792458.
lines=list(csv.DictReader((folder/'truth_lines_phys_v2step002g64.csv').open(encoding='utf-8-sig')));actual_lines=sorted((float(r['center_nm']),float(r['power_W'])) for r in lines);expected_lines=sorted((r['center_nm'],r['power_W']) for r in truth['line_truth']);assert len(actual_lines)==len(expected_lines)==21
assert np.max(np.abs(np.array(actual_lines)[:,0]-np.array(expected_lines)[:,0]))<1e-9
assert np.allclose(np.array(actual_lines)[:,1],np.array(expected_lines)[:,1],rtol=1e-12,atol=1e-24)
tag='_phys_v2step002g64'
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
      "pixel_power_sum_W": 1.2220390067412315e-10,
      "photoelectron_sum": 20420396.134785205,
      "independent_power_relative_error": 5.009651516387423e-11,
      "independent_photoelectron_relative_error": 4.463438760874714e-11,
      "max_ADU_relation_residual": 9.094947017729282e-13,
      "effective_lambda_min_nm": 200.00249227718598,
      "effective_lambda_max_nm": 599.9970815951846,
      "occupied_power_pixels": 309730,
      "sha256": "52907bc6ced4750d70c17b8546bf529e1aa63a4a716899c7e5aed29b57519211"
    },
    "flat": {
      "pixel_power_sum_W": 9.999999999999918e-11,
      "photoelectron_sum": 16109173.016136575,
      "independent_power_relative_error": -8.271806125530277e-15,
      "independent_photoelectron_relative_error": -6.012571077546121e-15,
      "max_ADU_relation_residual": 2.842170943040401e-14,
      "effective_lambda_min_nm": 200.00249227718604,
      "effective_lambda_max_nm": 599.9970816103084,
      "occupied_power_pixels": 309712,
      "sha256": "6c51ac452a198704c9565abfc9263e424c6c5b00a86872d9badff94ff44d1ddc"
    }
  },
  "energy_accounting_residual_relative": -4.19412704886713e-15,
  "flat_zero_center_samples": 0,
  "flat_total_center_samples": 52712,
  "flat_center_diagnostic": [
    {
      "order": 44,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.066947027625822e-15
    },
    {
      "order": 45,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.0215439401302653e-15
    },
    {
      "order": 46,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 9.661100226279838e-16
    },
    {
      "order": 47,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 9.742901417220848e-16
    },
    {
      "order": 48,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 7.823187427248782e-16
    },
    {
      "order": 49,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 8.941311711575045e-16
    },
    {
      "order": 50,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 8.327710900280309e-16
    },
    {
      "order": 51,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.307566670750375e-16
    },
    {
      "order": 52,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 7.80228133394998e-16
    },
    {
      "order": 53,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.703894864256158e-16
    },
    {
      "order": 54,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.581515588907424e-16
    },
    {
      "order": 55,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.781639398972939e-16
    },
    {
      "order": 56,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.61505641095795e-16
    },
    {
      "order": 57,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.317197556371399e-16
    },
    {
      "order": 58,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.245417756683563e-16
    },
    {
      "order": 59,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.907799542871135e-16
    },
    {
      "order": 60,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.462554609916374e-16
    },
    {
      "order": 61,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.422004067064797e-16
    },
    {
      "order": 62,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.327524186009691e-16
    },
    {
      "order": 63,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.233386408553928e-16
    },
    {
      "order": 64,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.21465605570997e-16
    },
    {
      "order": 65,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.3143128142217393e-16
    },
    {
      "order": 66,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.93138265454251e-16
    },
    {
      "order": 67,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.2799848006626494e-16
    },
    {
      "order": 68,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.566801911275213e-16
    },
    {
      "order": 69,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.601584346891718e-16
    },
    {
      "order": 70,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.059659075495934e-16
    },
    {
      "order": 71,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.226174004233742e-16
    },
    {
      "order": 72,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.342454351111254e-16
    },
    {
      "order": 73,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.0957846845093e-16
    },
    {
      "order": 74,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.105503329632019e-16
    },
    {
      "order": 75,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.837256452794552e-16
    },
    {
      "order": 76,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.899529397227037e-16
    },
    {
      "order": 77,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.2696632203393224e-16
    },
    {
      "order": 78,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.918661515241955e-16
    },
    {
      "order": 79,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.769913478874844e-16
    },
    {
      "order": 80,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.698615776696089e-16
    },
    {
      "order": 81,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.209873964132641e-16
    },
    {
      "order": 82,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.431911287667133e-16
    },
    {
      "order": 83,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.192889489047813e-16
    },
    {
      "order": 84,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.502927578298856e-16
    },
    {
      "order": 85,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.638947027506837e-16
    },
    {
      "order": 86,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.627516399576961e-16
    },
    {
      "order": 87,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.588117143005921e-16
    },
    {
      "order": 88,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.305773226400712e-16
    },
    {
      "order": 89,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.140725894908028e-16
    },
    {
      "order": 90,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.883674542790679e-16
    },
    {
      "order": 91,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.025108746579927e-16
    },
    {
      "order": 92,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.083893832336216e-16
    },
    {
      "order": 93,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.017783904602483e-16
    },
    {
      "order": 94,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.148947099811104e-16
    },
    {
      "order": 95,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.865666792132289e-16
    },
    {
      "order": 96,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.297622454620278e-16
    },
    {
      "order": 97,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.29731842186559e-16
    },
    {
      "order": 98,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.23393787720517e-16
    },
    {
      "order": 99,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 6.314680157154032e-16
    },
    {
      "order": 100,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.885706610469503e-16
    },
    {
      "order": 101,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.606588546958223e-16
    },
    {
      "order": 102,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.815290129409054e-16
    },
    {
      "order": 103,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.649977136903725e-16
    },
    {
      "order": 104,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.990553301816533e-16
    },
    {
      "order": 105,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.927119560109627e-16
    },
    {
      "order": 106,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.652168579743688e-16
    },
    {
      "order": 107,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.238060387692838e-16
    },
    {
      "order": 108,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.489508822241081e-16
    },
    {
      "order": 109,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.640550712294541e-16
    },
    {
      "order": 110,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.561892493507674e-16
    },
    {
      "order": 111,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.404186684707328e-16
    },
    {
      "order": 112,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.250742872291749e-16
    },
    {
      "order": 113,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 5.267133218149674e-16
    },
    {
      "order": 114,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.7639032145164895e-16
    },
    {
      "order": 115,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.274218979880419e-16
    },
    {
      "order": 116,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 4.655086658839121e-16
    },
    {
      "order": 117,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.4039752115632195e-16
    },
    {
      "order": 118,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.5726235023621777e-16
    },
    {
      "order": 119,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.661770444170964e-16
    },
    {
      "order": 120,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.5222330276262775e-16
    },
    {
      "order": 121,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 3.156906511974392e-16
    },
    {
      "order": 122,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.823297498783647e-16
    },
    {
      "order": 123,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.758722075139118e-16
    },
    {
      "order": 124,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.668520635800895e-16
    },
    {
      "order": 125,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.2887116260585655e-16
    },
    {
      "order": 126,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.0724211965718866e-16
    },
    {
      "order": 127,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.8154471112082768e-16
    },
    {
      "order": 128,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 2.0494611145911906e-16
    },
    {
      "order": 129,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.5922548682408317e-16
    },
    {
      "order": 130,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 1.388336546222696e-16
    },
    {
      "order": 131,
      "center_samples": 599,
      "zero_center_samples": 0,
      "minimum_center_pixel_power_W": 9.889633602045727e-17
    }
  ],
  "render_budget_sha256": "1ec4ee74f1784f8c2ce198ba62b673ec912bb7fd6c830f6d280c7f0eb6e08aa2",
  "scope": "Independent prescribed total optical power, photon energy, exposure/gain and image sum checks. Global energy conservation alone does not qualify wavelength sampling or recovered spectrum. Zero continuum pixels along native center paths are a diagnostic requiring examination/refinement."
}
```
