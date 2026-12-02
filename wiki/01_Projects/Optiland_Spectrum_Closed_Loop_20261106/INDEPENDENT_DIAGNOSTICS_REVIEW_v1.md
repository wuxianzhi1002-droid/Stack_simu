# 最终诊断图数值与离线页面静态审查

实际图像由view_image查看；本代码独立核对原始CSV数值。项目Python环境，仓库根目录。

```python
from pathlib import Path
import json,csv,re,hashlib
import numpy as np
from scipy.signal import find_peaks
repo=Path.cwd();f=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';r=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106';tag='phys_v2step002g64_geometryonly_finalv12'
base=lambda w:1e-12*(1+.25*np.sin(2*np.pi*(w-200)/160)+.15*(w-400)/200)
rows=list(csv.DictReader((f/f'recovered_spectrum_{tag}.csv').open(encoding='utf-8-sig')));x=np.array([float(z['lambda_nm']) for z in rows]);y=np.array([float(z['power_W_per_nm']) for z in rows]);lo=np.array([float(z['bin_lo_nm']) for z in rows]);hi=np.array([float(z['bin_hi_nm']) for z in rows]);res=y-base(x)
sm=json.loads(re.findall(r'```json\n(.*?)\n```',(r/'INDEPENDENT_SPECTRUM_REVIEW_v3.md').read_text(encoding='utf-8'),re.S)[-1]);feature=np.zeros(len(x),bool)
for feat in sm['features']:
 a,b=feat['window_nm'];feature|=np.minimum(hi,b)>np.maximum(lo,a)
usable=(~feature)&(x>200.1)&(x<599.9);interval=list(csv.DictReader((repo/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv').open(encoding='utf-8-sig')));by=[]
for z in interval:
 m=int(z['order']);a=float(z['lambda_min_nm']);b=float(z['lambda_max_nm']);q=usable&(x>=a)&(x<b);rel=res[q]/base(x[q]);by.append({'order':m,'bins':int(q.sum()),'relative_RMS':float(np.sqrt(np.mean(rel**2)))})
assert sum(z['bins'] for z in by)==int(usable.sum())
doublets=[]
for sep,a,b in [(.04,588.4945,588.84),(.1,588.9,589.4)]:
 q=(x>=a)&(x<=b);xx=x[q];yy=res[q];peaks,_=find_peaks(yy,prominence=.05*yy.max());contrast=None
 if len(peaks)==2:
  p1,p2=np.sort(peaks);valley=yy[p1:p2+1].min();contrast=float(1-valley/min(yy[p1],yy[p2]))
 doublets.append({'input_separation_nm':sep,'detected_peaks':len(peaks),'peak_lambda_nm':xx[peaks].tolist(),'valley_drop_fraction_of_lower_peak':contrast})
assert doublets[0]['detected_peaks']==1 and doublets[1]['detected_peaks']==2
pr=list(csv.DictReader((f/f'raw_axis_vs_2d_profile_{tag}.csv').open(encoding='utf-8-sig')));xx=np.array([float(z['lambda_nm']) for z in pr]);profiles={k:np.array([float(z[k]) for z in pr])-base(xx) for k in ['raw_axis_power_W_per_nm','calibrated_2d_power_W_per_nm']};profilemetrics={}
for k,yy in profiles.items():
 area=float(yy.sum()*.01);cent=float(np.sum(xx*yy)*.01/area);h=yy.max()/2;above=np.flatnonzero(yy>=h);i,j=above[[0,-1]];left=xx[i-1]+(h-yy[i-1])/(yy[i]-yy[i-1])*(xx[i]-xx[i-1]);right=xx[j]+(h-yy[j])/(yy[j+1]-yy[j])*(xx[j+1]-xx[j]);profilemetrics[k]={'integrated_line_power_W':area,'area_error_relative_to_4pW':area/4e-12-1,'centroid_nm':cent,'FWHM_nm':float(right-left)}
html=(f/f'closed_loop_diagnostics_{tag}.html').read_text(encoding='utf-8');external_scripts=re.findall(r'<script[^>]+src=["\']([^"\']+)',html,re.I);assert not external_scripts
report={'status':'FINAL_DIAGNOSTICS_INDEPENDENT_NUMERICAL_REVIEW','continuum_usable_bins':int(usable.sum()),'continuum_excluded_fraction':float(1-usable.mean()),'worst_order_continuum':max(by,key=lambda z:z['relative_RMS']),'doublets':doublets,'raw_vs_2d_control':profilemetrics,'offline_HTML_no_external_script_tags':True,'HTML_sha256':hashlib.sha256((f/f'closed_loop_diagnostics_{tag}.html').read_bytes()).hexdigest(),'scope':'Independent saved-CSV diagnostics; no optical forward rerun. Raw 1D point assignment differs from 2D area redistribution, so narrower raw FWHM does not establish superior resolution. Doublet contrast is for this deterministic geometric/slit/pixel output. HTML statically inspected, not browser-runtime tested.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "FINAL_DIAGNOSTICS_INDEPENDENT_NUMERICAL_REVIEW",
  "continuum_usable_bins": 39234,
  "continuum_excluded_fraction": 0.01915,
  "worst_order_continuum": {
    "order": 44,
    "bins": 1014,
    "relative_RMS": 6.406747895942621e-06
  },
  "doublets": [
    {
      "input_separation_nm": 0.04,
      "detected_peaks": 1,
      "peak_lambda_nm": [
        588.625
      ],
      "valley_drop_fraction_of_lower_peak": null
    },
    {
      "input_separation_nm": 0.1,
      "detected_peaks": 2,
      "peak_lambda_nm": [
        589.105,
        589.205
      ],
      "valley_drop_fraction_of_lower_peak": 0.9059318281055101
    }
  ],
  "raw_vs_2d_control": {
    "raw_axis_power_W_per_nm": {
      "integrated_line_power_W": 3.5722425657201665e-12,
      "area_error_relative_to_4pW": -0.1069393585699584,
      "centroid_nm": 253.65319310416788,
      "FWHM_nm": 0.011781603237039917
    },
    "calibrated_2d_power_W_per_nm": {
      "integrated_line_power_W": 3.996559606652462e-12,
      "area_error_relative_to_4pW": -0.0008600983368843851,
      "centroid_nm": 253.6519190821958,
      "FWHM_nm": 0.014707096820359311
    }
  },
  "offline_HTML_no_external_script_tags": true,
  "HTML_sha256": "a5fcf3afafe480cdcfa6aa3f2f396968477a79a9c1b55d70f4ec50a2f47258dc",
  "scope": "Independent saved-CSV diagnostics; no optical forward rerun. Raw 1D point assignment differs from 2D area redistribution, so narrower raw FWHM does not establish superior resolution. Doublet contrast is for this deterministic geometric/slit/pixel output. HTML statically inspected, not browser-runtime tested."
}
```
