# 最终Gauss64谱v12的独立数值审查

保留历史审查，只读读取执行端实际文件；项目Python环境，仓库根目录运行。

```python
from pathlib import Path
import csv,json,re,hashlib,math
import numpy as np
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';path=folder/'recovered_spectrum_phys_v2step002g64_geometryonly_finalv12.csv';rows=list(csv.DictReader(path.open(encoding='utf-8-sig')));truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1])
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
  "spectrum_sha256": "68ff1014c687743845ddb6d6aceb39d3d461dd0e9591ecc018e6a9a0745e0771",
  "valid_bins": 40000,
  "bin_width_nm": 0.01,
  "recovered_input_equivalent_total_power_W": 4.807323044441501e-10,
  "prescribed_total_input_power_W": 4.807323954473517e-10,
  "relative_total_power_error": -1.8930116296722588e-07,
  "continuum_relative_error_rms": 2.4134230603780916e-06,
  "continuum_relative_error_max": 1.2403931752654515e-05,
  "continuum_bins": 39234,
  "excluded_fraction": 0.01915,
  "max_isolated_line_area_relative_error": 0.004277383030783177,
  "max_boundary_line_area_relative_error": 0.00556706856194511,
  "max_isolated_centroid_error_nm": 0.0004323572406974563,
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
      "recovered_integrated_excess_power_W": 2.985205376499349e-12,
      "relative_area_error": -0.004931541166883768,
      "recovered_centroid_nm": 200.58807169686858,
      "centroid_error_nm": -0.00010571904971357071,
      "FWHM_nm_including_0p01_output_bins": 0.017307733652643265,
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
      "recovered_integrated_excess_power_W": 1.997244191794521e-12,
      "relative_area_error": -0.0013779041027394134,
      "recovered_centroid_nm": 205.1231428564645,
      "centroid_error_nm": 0.00014285646452094625,
      "FWHM_nm_including_0p01_output_bins": 0.014155792116525845,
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
      "recovered_integrated_excess_power_W": 2.9961763928410267e-12,
      "relative_area_error": -0.0012745357196578544,
      "recovered_centroid_nm": 222.45605675749619,
      "centroid_error_nm": 5.675749619626913e-05,
      "FWHM_nm_including_0p01_output_bins": 0.01302787661899174,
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
      "recovered_integrated_excess_power_W": 3.996559610533113e-12,
      "relative_area_error": -0.0008600973667217682,
      "recovered_centroid_nm": 253.6519190823531,
      "centroid_error_nm": -8.091764689766023e-05,
      "FWHM_nm_including_0p01_output_bins": 0.014707096820416155,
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
      "recovered_integrated_excess_power_W": 5.003459859703393e-12,
      "relative_area_error": 0.0006919719406788261,
      "recovered_centroid_nm": 279.7310735981613,
      "centroid_error_nm": 7.35981612933756e-05,
      "FWHM_nm_including_0p01_output_bins": 0.01816444750915025,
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
      "recovered_integrated_excess_power_W": 1.9988489306193092e-12,
      "relative_area_error": -0.0005755346903453251,
      "recovered_centroid_nm": 313.15732893996113,
      "centroid_error_nm": 0.00032893996115035407,
      "FWHM_nm_including_0p01_output_bins": 0.016307231697624047,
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
      "recovered_integrated_excess_power_W": 2.9866404986239315e-12,
      "relative_area_error": -0.004453167125356261,
      "recovered_centroid_nm": 325.17724694630357,
      "centroid_error_nm": 0.00013945838634299434,
      "FWHM_nm_including_0p01_output_bins": 0.018446799185312557,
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
      "recovered_integrated_excess_power_W": 3.0049060681300547e-12,
      "relative_area_error": 0.0016353560433515213,
      "recovered_centroid_nm": 334.1494323572407,
      "centroid_error_nm": 0.0004323572406974563,
      "FWHM_nm_including_0p01_output_bins": 0.020144933591609515,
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
      "recovered_integrated_excess_power_W": 4.017109532123132e-12,
      "relative_area_error": 0.004277383030783177,
      "recovered_centroid_nm": 365.01720619612547,
      "centroid_error_nm": 0.00020619612547534416,
      "FWHM_nm_including_0p01_output_bins": 0.01996441545554717,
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
      "recovered_integrated_excess_power_W": 4.9962617464556734e-12,
      "relative_area_error": -0.0007476507088652884,
      "recovered_centroid_nm": 404.6569804335608,
      "centroid_error_nm": -1.9566439164009353e-05,
      "FWHM_nm_including_0p01_output_bins": 0.025172582988091108,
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
      "recovered_integrated_excess_power_W": 2.0005128744015154e-12,
      "relative_area_error": 0.000256437200757631,
      "recovered_centroid_nm": 435.83291019627995,
      "centroid_error_nm": -8.980372007272308e-05,
      "FWHM_nm_including_0p01_output_bins": 0.029423411125719667,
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
      "recovered_integrated_excess_power_W": 3.000852176832672e-12,
      "relative_area_error": 0.0002840589442238972,
      "recovered_centroid_nm": 486.13712790846137,
      "centroid_error_nm": 0.0001279084613656778,
      "FWHM_nm_including_0p01_output_bins": 0.035373041514901615,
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
      "recovered_integrated_excess_power_W": 3.9995261063641986e-12,
      "relative_area_error": -0.00011847340895032588,
      "recovered_centroid_nm": 546.0788954375141,
      "centroid_error_nm": -0.00010456248583068373,
      "FWHM_nm_including_0p01_output_bins": 0.04166692213391343,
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
      "recovered_integrated_excess_power_W": 5.0020283877592005e-12,
      "relative_area_error": 0.00040567755184017784,
      "recovered_centroid_nm": 577.0129960329945,
      "centroid_error_nm": -3.967005568483728e-06,
      "FWHM_nm_including_0p01_output_bins": 0.05656469295695388,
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
      "recovered_integrated_excess_power_W": 3.0167012056858353e-12,
      "relative_area_error": 0.00556706856194511,
      "recovered_centroid_nm": 588.2419635280644,
      "centroid_error_nm": 0.00022975778722411633,
      "FWHM_nm_including_0p01_output_bins": 0.06433466340206451,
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
      "recovered_integrated_excess_power_W": 2.000319146405647e-12,
      "relative_area_error": 0.00015957320282344867,
      "recovered_centroid_nm": 588.3890202799953,
      "centroid_error_nm": 2.0279995283090102e-05,
      "FWHM_nm_including_0p01_output_bins": 0.0679353277781729,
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
      "recovered_integrated_excess_power_W": 6.000613370233497e-12,
      "relative_area_error": 0.00010222837224937997,
      "recovered_centroid_nm": 588.6200079940755,
      "centroid_error_nm": 7.994075531314593e-06,
      "FWHM_nm_including_0p01_output_bins": 0.0807689193426313,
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
      "recovered_integrated_excess_power_W": 5.9982875848596024e-12,
      "relative_area_error": -0.0002854025233995916,
      "recovered_centroid_nm": 589.1500339900209,
      "centroid_error_nm": 3.399002082460356e-05,
      "FWHM_nm_including_0p01_output_bins": 0.16325541229036844,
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
      "recovered_integrated_excess_power_W": 2.998654669313764e-12,
      "relative_area_error": -0.0004484435620787375,
      "recovered_centroid_nm": 599.2710402564169,
      "centroid_error_nm": 4.0256416923512006e-05,
      "FWHM_nm_including_0p01_output_bins": 0.05583112368890397,
      "contiguous_above_half": true
    }
  ],
  "scope": "Independent analysis of actual recovered CSV, analytic continuum and prescribed line powers. Validation uses truth after extraction only. Nearby features have non-overlapping midpoint-limited integration windows; no forward labels are used in the extractor. Does not prove blind extractor independence or radiometry by itself; separate checks cover those. Widths include the 0.01nm output bins, no diffraction acceptance."
}
```
