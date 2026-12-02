# 更细连续谱帧与float64算子的恢复谱独立审查

保留旧基线审查；本次对新帧/新算子实际运行，记录准确输入版本。项目Python环境，仓库根目录，只读执行端目录。

```python
from pathlib import Path
import csv,json,re,hashlib,math
import numpy as np
repo=Path.cwd();folder=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';review=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';path=folder/'recovered_spectrum_phys_v2step002_geometryonly_finalv4.csv';rows=list(csv.DictReader(path.open(encoding='utf-8-sig')));truth=json.loads(re.findall(r'```json\n(.*?)\n```',(review/'INDEPENDENT_TRUTH_BUDGET_v1.md').read_text(encoding='utf-8'),re.S)[-1])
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
  "spectrum_sha256": "8480407df25583b339c05b10ed41f0437181d4b4b6d3e4a011bfa7f9e7134b81",
  "valid_bins": 40000,
  "bin_width_nm": 0.01,
  "recovered_input_equivalent_total_power_W": 4.80731582388303e-10,
  "prescribed_total_input_power_W": 4.807323954473517e-10,
  "relative_total_power_error": -1.6912924036827093e-06,
  "continuum_relative_error_rms": 2.4134230603770303e-06,
  "continuum_relative_error_max": 1.2403931752485781e-05,
  "continuum_bins": 39234,
  "excluded_fraction": 0.01915,
  "max_isolated_line_area_relative_error": 0.004196174965748645,
  "max_boundary_line_area_relative_error": 0.005548750676811043,
  "max_isolated_centroid_error_nm": 0.00042490313182952377,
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
      "recovered_integrated_excess_power_W": 2.9851805810911746e-12,
      "relative_area_error": -0.004939806302941885,
      "recovered_centroid_nm": 200.58808844972592,
      "centroid_error_nm": -8.896619237930281e-05,
      "FWHM_nm_including_0p01_output_bins": 0.017321186115452747,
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
      "recovered_integrated_excess_power_W": 1.9972699200810037e-12,
      "relative_area_error": -0.0013650399594981044,
      "recovered_centroid_nm": 205.12316446160585,
      "centroid_error_nm": 0.00016446160586269798,
      "FWHM_nm_including_0p01_output_bins": 0.014126910488073463,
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
      "recovered_integrated_excess_power_W": 2.9961719585241762e-12,
      "relative_area_error": -0.0012760138252746467,
      "recovered_centroid_nm": 222.45605778428674,
      "centroid_error_nm": 5.778428675284886e-05,
      "FWHM_nm_including_0p01_output_bins": 0.013021129239973561,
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
      "recovered_integrated_excess_power_W": 3.996533955678297e-12,
      "relative_area_error": -0.0008665110804257914,
      "recovered_centroid_nm": 253.6519392878947,
      "centroid_error_nm": -6.0712105295124275e-05,
      "FWHM_nm_including_0p01_output_bins": 0.014643832273748103,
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
      "recovered_integrated_excess_power_W": 5.00344206476731e-12,
      "relative_area_error": 0.0006884129534621142,
      "recovered_centroid_nm": 279.7311021844602,
      "centroid_error_nm": 0.00010218446021781347,
      "FWHM_nm_including_0p01_output_bins": 0.01813182278408476,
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
      "recovered_integrated_excess_power_W": 1.9988503036069492e-12,
      "relative_area_error": -0.0005748481965254237,
      "recovered_centroid_nm": 313.15731497233065,
      "centroid_error_nm": 0.00031497233067057095,
      "FWHM_nm_including_0p01_output_bins": 0.01634338809452629,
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
      "recovered_integrated_excess_power_W": 2.9867511975150156e-12,
      "relative_area_error": -0.004416267494994797,
      "recovered_centroid_nm": 325.17727766111994,
      "centroid_error_nm": 0.00017017320271861536,
      "FWHM_nm_including_0p01_output_bins": 0.01864710180069551,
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
      "recovered_integrated_excess_power_W": 3.004913708299465e-12,
      "relative_area_error": 0.0016379027664883417,
      "recovered_centroid_nm": 334.14942490313183,
      "centroid_error_nm": 0.00042490313182952377,
      "FWHM_nm_including_0p01_output_bins": 0.020172899215310736,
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
      "recovered_integrated_excess_power_W": 4.016784699862995e-12,
      "relative_area_error": 0.004196174965748645,
      "recovered_centroid_nm": 365.0171950567477,
      "centroid_error_nm": 0.00019505674771380654,
      "FWHM_nm_including_0p01_output_bins": 0.020281442860493826,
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
      "recovered_integrated_excess_power_W": 4.996063192231248e-12,
      "relative_area_error": -0.0007873615537502543,
      "recovered_centroid_nm": 404.6569846831179,
      "centroid_error_nm": -1.5316882070237625e-05,
      "FWHM_nm_including_0p01_output_bins": 0.025493949804626936,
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
      "recovered_integrated_excess_power_W": 2.000516380181603e-12,
      "relative_area_error": 0.00025819009080163546,
      "recovered_centroid_nm": 435.832914218709,
      "centroid_error_nm": -8.578129103398169e-05,
      "FWHM_nm_including_0p01_output_bins": 0.029485509973369517,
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
      "recovered_integrated_excess_power_W": 3.0007855927743714e-12,
      "relative_area_error": 0.00026186425812380065,
      "recovered_centroid_nm": 486.1371413179298,
      "centroid_error_nm": 0.00014131792977423174,
      "FWHM_nm_including_0p01_output_bins": 0.03544384585376292,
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
      "recovered_integrated_excess_power_W": 3.9995052092321364e-12,
      "relative_area_error": -0.00012369769196585167,
      "recovered_centroid_nm": 546.0788957401136,
      "centroid_error_nm": -0.00010425988637052797,
      "FWHM_nm_including_0p01_output_bins": 0.04163697006652001,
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
      "recovered_integrated_excess_power_W": 5.002006738995697e-12,
      "relative_area_error": 0.00040134779913936214,
      "recovered_centroid_nm": 577.0130027692563,
      "centroid_error_nm": 2.769256298051914e-06,
      "FWHM_nm_including_0p01_output_bins": 0.05660003027219318,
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
      "recovered_integrated_excess_power_W": 3.0166462520304335e-12,
      "relative_area_error": 0.005548750676811043,
      "recovered_centroid_nm": 588.241949201035,
      "centroid_error_nm": 0.00021543075786212285,
      "FWHM_nm_including_0p01_output_bins": 0.06402320242057158,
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
      "recovered_integrated_excess_power_W": 2.0003049566171697e-12,
      "relative_area_error": 0.0001524783085848913,
      "recovered_centroid_nm": 588.38907953332,
      "centroid_error_nm": 7.953331999033253e-05,
      "FWHM_nm_including_0p01_output_bins": 0.06818636401158074,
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
      "recovered_integrated_excess_power_W": 6.000586819902642e-12,
      "relative_area_error": 9.780331710707024e-05,
      "recovered_centroid_nm": 588.6199076364692,
      "centroid_error_nm": -9.236353082542337e-05,
      "FWHM_nm_including_0p01_output_bins": 0.08081678272537829,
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
      "recovered_integrated_excess_power_W": 5.998275502065934e-12,
      "relative_area_error": -0.0002874163223444137,
      "recovered_centroid_nm": 589.150020687352,
      "centroid_error_nm": 2.0687351934611797e-05,
      "FWHM_nm_including_0p01_output_bins": 0.16307963238648426,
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
      "recovered_integrated_excess_power_W": 2.998596639874726e-12,
      "relative_area_error": -0.00046778670842473336,
      "recovered_centroid_nm": 599.2710992666372,
      "centroid_error_nm": 9.92666372212625e-05,
      "FWHM_nm_including_0p01_output_bins": 0.05577390812663907,
      "contiguous_above_half": true
    }
  ],
  "scope": "Independent analysis of actual recovered CSV, analytic continuum and prescribed line powers. Validation uses truth after extraction only. Nearby features have non-overlapping midpoint-limited integration windows; no forward labels are used in the extractor. Does not prove blind extractor independence or radiometry by itself; separate checks cover those. Widths include the 0.01nm output bins, no diffraction acceptance."
}
```
