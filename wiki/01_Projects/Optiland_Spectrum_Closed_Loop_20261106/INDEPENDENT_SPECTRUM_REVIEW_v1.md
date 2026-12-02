# 独立恢复光谱CSV与谱线积分审查

从仓库根目录使用项目Python环境执行。仅在提取完成后用根线程事先固定的解析真值做后验验证；重叠邻近谱线统计窗以相邻特征的中点截断，避免把邻线功率反复算入。无执行端文件写入。

```python
from pathlib import Path
import csv,json,re,hashlib,math
import numpy as np
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';path=folder/'recovered_spectrum_phys_v2step001_geometryonly.csv';rows=list(csv.DictReader(path.open(encoding='utf-8-sig')));truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1])
x=np.array([float(r['lambda_nm']) for r in rows]);lo=np.array([float(r['bin_lo_nm']) for r in rows]);hi=np.array([float(r['bin_hi_nm']) for r in rows]);dl=hi-lo;p=np.array([float(r['power_W_per_nm']) for r in rows]);bp=np.array([float(r['power_bin_W']) for r in rows]);ne=np.array([float(r['science_electrons']) for r in rows]);flat=np.array([float(r['flat_electrons']) for r in rows]);R=np.array([float(r['response_e_per_J']) for r in rows]);valid=np.array([r['flags']=='OK' for r in rows]);assert len(rows)==40000 and valid.all() and np.isfinite(p).all() and (p>=0).all() and np.allclose(dl,.01,rtol=0,atol=1e-10) and np.max(np.abs(x-(lo+hi)/2))<1e-10
assert np.max(np.abs(bp-p*.01))<1e-24
assert np.max(np.abs(p-ne/(.1*R*.01)))<1e-24
assert np.max(np.abs(R-flat/(.1*1e-12*.01)))/R.max()<1e-14
continuum=lambda a:1e-12*(1+.25*np.sin(2*np.pi*(a-200)/160)+.15*(a-400)/200)
base=continuum(x);excess=p-base
features=[]
for i,line in enumerate(truth['line_truth']):
 if line['kind']=='doublet':continue
 features.append({'kind':line['kind'],'centers':[line['center_nm']],'power_W':line['power_W'],'name':('single_' if line['kind']=='isolated' else 'FSR_')+str(line['center_nm'])})
for name,centers in [('doublet_0p04',[588.60,588.64]),('doublet_0p10',[589.10,589.20])]:features.append({'kind':'doublet','centers':centers,'power_W':6e-12,'name':name})
features.sort(key=lambda q:min(q['centers']));metrics=[];feature_mask=np.zeros(len(x),bool)
for j,feat in enumerate(features):
 a=min(feat['centers'])-.2;b=max(feat['centers'])+.2
 if j>0:a=max(a,(max(features[j-1]['centers'])+min(feat['centers']))/2)
 if j+1<len(features):b=min(b,(max(feat['centers'])+min(features[j+1]['centers']))/2)
 a=max(a,200.);b=min(b,600.);overlap=np.maximum(0,np.minimum(hi,b)-np.maximum(lo,a));select=overlap>0;feature_mask|=select
 area=float(np.sum(excess*overlap));centroid=float(np.sum(excess*overlap*x)/area);expected_centroid=float(np.mean(feat['centers']));xx=x[select];yy=excess[select];half=yy.max()/2;above=np.flatnonzero(yy>=half);fwhm=None
 if len(above):
  ia,ib=above[[0,-1]]
  if ia>0 and ib+1<len(yy):
   left=xx[ia-1]+(half-yy[ia-1])/(yy[ia]-yy[ia-1])*(xx[ia]-xx[ia-1]);right=xx[ib]+(half-yy[ib])/(yy[ib+1]-yy[ib])*(xx[ib+1]-xx[ib]);fwhm=float(right-left)
 metrics.append({**feat,'window_nm':[a,b],'recovered_integrated_excess_power_W':area,'relative_area_error':area/feat['power_W']-1,'recovered_centroid_nm':centroid,'centroid_error_nm':centroid-expected_centroid,'FWHM_nm_including_0p01_output_bins':fwhm,'contiguous_above_half':bool(np.all(np.diff(above)==1))})
mask=(~feature_mask)&valid&(x>200.1)&(x<599.9);rel=(p-base)/base;crms=float(np.sqrt(np.mean(rel[mask]**2)));total=float(np.sum(bp));totalrel=total/truth['input_total_power_W']-1
isolated=[r for r in metrics if r['kind']=='isolated'];boundary=[r for r in metrics if r['kind']=='FSR_boundary'];assert crms<.02 and abs(totalrel)<.01
assert max(abs(r['relative_area_error']) for r in isolated)<.02
assert max(abs(r['relative_area_error']) for r in boundary)<.05
for r in isolated:
 assert abs(r['centroid_error_nm'])<=max(.002,.1*r['FWHM_nm_including_0p01_output_bins'])
report={'status':'INDEPENDENT_CSV_SPECTRUM_METRICS_PASS','spectrum_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'valid_bins':int(valid.sum()),'bin_width_nm':.01,'recovered_input_equivalent_total_power_W':total,'prescribed_total_input_power_W':truth['input_total_power_W'],'relative_total_power_error':totalrel,'continuum_relative_error_rms':crms,'continuum_relative_error_max':float(np.max(np.abs(rel[mask]))),'continuum_bins':int(mask.sum()),'excluded_fraction':float(1-mask.mean()),'max_isolated_line_area_relative_error':max(abs(r['relative_area_error']) for r in isolated),'max_boundary_line_area_relative_error':max(abs(r['relative_area_error']) for r in boundary),'max_isolated_centroid_error_nm':max(abs(r['centroid_error_nm']) for r in isolated),'feature_windows_disjoint':all(metrics[k]['window_nm'][1]<=metrics[k+1]['window_nm'][0]+1e-12 for k in range(len(metrics)-1)),'features':metrics,'scope':'Independent analysis of actual recovered CSV, analytic continuum and prescribed line powers. Validation uses truth after extraction only. Nearby features have non-overlapping midpoint-limited integration windows; no forward labels are used in the extractor. Does not prove blind extractor independence or radiometry by itself; separate checks cover those. Widths include the 0.01nm output bins, no diffraction acceptance.'}
print(json.dumps({k:v for k,v in report.items() if k!='features'},ensure_ascii=False,indent=2))
print(json.dumps([r for r in metrics if min(r['centers'])>580],ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "status": "INDEPENDENT_CSV_SPECTRUM_METRICS_PASS",
  "spectrum_sha256": "a208a31d7bd3939677572fab73e2d17c851a06658e65193bd5816422cd971b9e",
  "valid_bins": 40000,
  "bin_width_nm": 0.01,
  "recovered_input_equivalent_total_power_W": 4.807700095913099e-10,
  "prescribed_total_input_power_W": 4.807323954473517e-10,
  "relative_total_power_error": 7.824341424567116e-05,
  "continuum_relative_error_rms": 2.622978592898112e-06,
  "continuum_relative_error_max": 1.3465763182254535e-05,
  "continuum_bins": 39234,
  "excluded_fraction": 0.01915,
  "max_isolated_line_area_relative_error": 0.0068576168849106,
  "max_boundary_line_area_relative_error": 0.004660504293245382,
  "max_isolated_centroid_error_nm": 0.0004241842169676602,
  "feature_windows_disjoint": true,
  "features": [
    {
      "kind": "FSR_boundary",
      "centers": [
        200.5881774159183
      ],
      "power_W": 3e-12,
      "name": "FSR_200.5881774159183",
      "window_nm": [
        200.3881774159183,
        200.78817741591828
      ],
      "recovered_integrated_excess_power_W": 3.009243701940475e-12,
      "relative_area_error": 0.003081233980158249,
      "recovered_centroid_nm": 200.58808586400792,
      "centroid_error_nm": -9.15519103728002e-05,
      "FWHM_nm_including_0p01_output_bins": 0.017311349573532198,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        205.123
      ],
      "power_W": 2e-12,
      "name": "single_205.123",
      "window_nm": [
        204.923,
        205.32299999999998
      ],
      "recovered_integrated_excess_power_W": 2.0022170866806952e-12,
      "relative_area_error": 0.0011085433403477118,
      "recovered_centroid_nm": 205.12317987957434,
      "centroid_error_nm": 0.00017987957434684176,
      "FWHM_nm_including_0p01_output_bins": 0.014062631136113168,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        222.456
      ],
      "power_W": 3e-12,
      "name": "single_222.456",
      "window_nm": [
        222.256,
        222.65599999999998
      ],
      "recovered_integrated_excess_power_W": 3.0045456657123128e-12,
      "relative_area_error": 0.001515221904104136,
      "recovered_centroid_nm": 222.45605865330617,
      "centroid_error_nm": 5.8653306183487075e-05,
      "FWHM_nm_including_0p01_output_bins": 0.01300199182961137,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        253.652
      ],
      "power_W": 4e-12,
      "name": "single_253.652",
      "window_nm": [
        253.452,
        253.85199999999998
      ],
      "recovered_integrated_excess_power_W": 3.972569532460358e-12,
      "relative_area_error": -0.0068576168849106,
      "recovered_centroid_nm": 253.65190613443949,
      "centroid_error_nm": -9.386556050117179e-05,
      "FWHM_nm_including_0p01_output_bins": 0.014769808158007436,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        279.731
      ],
      "power_W": 5e-12,
      "name": "single_279.731",
      "window_nm": [
        279.531,
        279.931
      ],
      "recovered_integrated_excess_power_W": 5.002357362252066e-12,
      "relative_area_error": 0.00047147245041334607,
      "recovered_centroid_nm": 279.731060109116,
      "centroid_error_nm": 6.010911602061242e-05,
      "FWHM_nm_including_0p01_output_bins": 0.01825232680477029,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        313.157
      ],
      "power_W": 2e-12,
      "name": "single_313.157",
      "window_nm": [
        312.957,
        313.35699999999997
      ],
      "recovered_integrated_excess_power_W": 1.9947092958762414e-12,
      "relative_area_error": -0.0026453520618793247,
      "recovered_centroid_nm": 313.157345366689,
      "centroid_error_nm": 0.0003453666890322893,
      "FWHM_nm_including_0p01_output_bins": 0.01649547131211193,
      "contiguous_above_half": true
    },
    {
      "kind": "FSR_boundary",
      "centers": [
        325.1771074879172
      ],
      "power_W": 3e-12,
      "name": "FSR_325.1771074879172",
      "window_nm": [
        324.97710748791724,
        325.3771074879172
      ],
      "recovered_integrated_excess_power_W": 2.986018487120264e-12,
      "relative_area_error": -0.004660504293245382,
      "recovered_centroid_nm": 325.17728170066994,
      "centroid_error_nm": 0.00017421275271090053,
      "FWHM_nm_including_0p01_output_bins": 0.01865394344105198,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        334.149
      ],
      "power_W": 3e-12,
      "name": "single_334.149",
      "window_nm": [
        333.949,
        334.349
      ],
      "recovered_integrated_excess_power_W": 3.00203678269256e-12,
      "relative_area_error": 0.0006789275641867487,
      "recovered_centroid_nm": 334.14942418421697,
      "centroid_error_nm": 0.0004241842169676602,
      "FWHM_nm_including_0p01_output_bins": 0.020139761006532808,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        365.017
      ],
      "power_W": 4e-12,
      "name": "single_365.017",
      "window_nm": [
        364.817,
        365.217
      ],
      "recovered_integrated_excess_power_W": 4.0180525024377365e-12,
      "relative_area_error": 0.0045131256094341765,
      "recovered_centroid_nm": 365.01721372380916,
      "centroid_error_nm": 0.00021372380916773182,
      "FWHM_nm_including_0p01_output_bins": 0.020386693739794737,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        404.657
      ],
      "power_W": 5e-12,
      "name": "single_404.657",
      "window_nm": [
        404.457,
        404.85699999999997
      ],
      "recovered_integrated_excess_power_W": 5.009400399235947e-12,
      "relative_area_error": 0.0018800798471894087,
      "recovered_centroid_nm": 404.657004959926,
      "centroid_error_nm": 4.959926002356951e-06,
      "FWHM_nm_including_0p01_output_bins": 0.025363350347618052,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        435.833
      ],
      "power_W": 2e-12,
      "name": "single_435.833",
      "window_nm": [
        435.63300000000004,
        436.033
      ],
      "recovered_integrated_excess_power_W": 2.001938236041616e-12,
      "relative_area_error": 0.000969118020808013,
      "recovered_centroid_nm": 435.83295265327877,
      "centroid_error_nm": -4.734672126005535e-05,
      "FWHM_nm_including_0p01_output_bins": 0.0293291593631011,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        486.137
      ],
      "power_W": 3e-12,
      "name": "single_486.137",
      "window_nm": [
        485.937,
        486.337
      ],
      "recovered_integrated_excess_power_W": 3.012833568230723e-12,
      "relative_area_error": 0.004277856076907671,
      "recovered_centroid_nm": 486.1370733536055,
      "centroid_error_nm": 7.335360550086989e-05,
      "FWHM_nm_including_0p01_output_bins": 0.03521547200034547,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        546.079
      ],
      "power_W": 4e-12,
      "name": "single_546.079",
      "window_nm": [
        545.8789999999999,
        546.279
      ],
      "recovered_integrated_excess_power_W": 3.996117734621705e-12,
      "relative_area_error": -0.00097056634457382,
      "recovered_centroid_nm": 546.0789309888302,
      "centroid_error_nm": -6.901116978497157e-05,
      "FWHM_nm_including_0p01_output_bins": 0.04116245957891351,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        577.013
      ],
      "power_W": 5e-12,
      "name": "single_577.013",
      "window_nm": [
        576.813,
        577.2130000000001
      ],
      "recovered_integrated_excess_power_W": 5.007230418265244e-12,
      "relative_area_error": 0.0014460836530487686,
      "recovered_centroid_nm": 577.0129746861371,
      "centroid_error_nm": -2.5313862920484098e-05,
      "FWHM_nm_including_0p01_output_bins": 0.05667275825260276,
      "contiguous_above_half": true
    },
    {
      "kind": "FSR_boundary",
      "centers": [
        588.2417337702772
      ],
      "power_W": 3e-12,
      "name": "FSR_588.2417337702772",
      "window_nm": [
        588.0417337702771,
        588.3153668851386
      ],
      "recovered_integrated_excess_power_W": 3.0130998722540113e-12,
      "relative_area_error": 0.0043666240846704785,
      "recovered_centroid_nm": 588.2419343193847,
      "centroid_error_nm": 0.00020054910748967814,
      "FWHM_nm_including_0p01_output_bins": 0.06389564826497462,
      "contiguous_above_half": true
    },
    {
      "kind": "isolated",
      "centers": [
        588.389
      ],
      "power_W": 2e-12,
      "name": "single_588.389",
      "window_nm": [
        588.3153668851386,
        588.4945
      ],
      "recovered_integrated_excess_power_W": 1.9996711689208622e-12,
      "relative_area_error": -0.0001644155395688074,
      "recovered_centroid_nm": 588.3890769277385,
      "centroid_error_nm": 7.692773851886159e-05,
      "FWHM_nm_including_0p01_output_bins": 0.06802977385837039,
      "contiguous_above_half": true
    },
    {
      "kind": "doublet",
      "centers": [
        588.6,
        588.64
      ],
      "power_W": 6e-12,
      "name": "doublet_0p04",
      "window_nm": [
        588.4945,
        588.84
      ],
      "recovered_integrated_excess_power_W": 6.00124298383172e-12,
      "relative_area_error": 0.0002071639719531948,
      "recovered_centroid_nm": 588.6199010141157,
      "centroid_error_nm": -9.898588427859067e-05,
      "FWHM_nm_including_0p01_output_bins": 0.08061036549099754,
      "contiguous_above_half": true
    },
    {
      "kind": "doublet",
      "centers": [
        589.1,
        589.2
      ],
      "power_W": 6e-12,
      "name": "doublet_0p10",
      "window_nm": [
        588.9,
        589.4000000000001
      ],
      "recovered_integrated_excess_power_W": 6.004021062383268e-12,
      "relative_area_error": 0.0006701770638779525,
      "recovered_centroid_nm": 589.1500058838371,
      "centroid_error_nm": 5.883837047804263e-06,
      "FWHM_nm_including_0p01_output_bins": 0.16336425023257561,
      "contiguous_above_half": false
    },
    {
      "kind": "isolated",
      "centers": [
        599.271
      ],
      "power_W": 3e-12,
      "name": "single_599.271",
      "window_nm": [
        599.0709999999999,
        599.471
      ],
      "recovered_integrated_excess_power_W": 3.0003082767256647e-12,
      "relative_area_error": 0.00010275890855493408,
      "recovered_centroid_nm": 599.2710545005292,
      "centroid_error_nm": 5.450052924516058e-05,
      "FWHM_nm_including_0p01_output_bins": 0.05567026270330189,
      "contiguous_above_half": true
    }
  ],
  "scope": "Independent analysis of actual recovered CSV, analytic continuum and prescribed line powers. Validation uses truth after extraction only. Nearby features have non-overlapping midpoint-limited integration windows; no forward labels are used in the extractor. Does not prove blind extractor independence or radiometry by itself; separate checks cover those. Widths include the 0.01nm output bins, no diffraction acceptance."
}
```
