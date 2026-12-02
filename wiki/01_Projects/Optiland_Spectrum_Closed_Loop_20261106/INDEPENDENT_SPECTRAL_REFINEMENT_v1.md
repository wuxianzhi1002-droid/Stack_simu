# 光谱积分加密的独立比较

项目Python环境，只读三组实际CSV和已有逐线独立统计。

```python
from pathlib import Path
import json,re,csv
import numpy as np
repo=Path.cwd();f=repo/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';r=repo/'wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106'
cases=[('phys_v2step001_geometryonly',.01,32,'INDEPENDENT_SPECTRUM_REVIEW_v1.md'),('phys_v2step002_geometryonly_finalv4',.005,32,'INDEPENDENT_SPECTRUM_REVIEW_v2.md'),('phys_v2step002g64_geometryonly_finalv12',.005,64,'INDEPENDENT_SPECTRUM_REVIEW_v3.md')];results=[];arrays=[];mets=[]
for tag,step,nquad,audit in cases:
 rows=list(csv.DictReader((f/f'recovered_spectrum_{tag}.csv').open(encoding='utf-8-sig')));p=np.array([float(q['power_W_per_nm']) for q in rows]);arrays.append(p);j=json.loads(re.findall(r'```json\n(.*?)\n```',(r/audit).read_text(encoding='utf-8'),re.S)[-1]);mets.append(j)
 results.append({'tag':tag,'continuum_step_nm':step,'gaussian_line_quadrature_points':nquad,'recovered_total_power_W':float(p.sum()*.01),'continuum_relative_RMS':j['continuum_relative_error_rms'],'max_isolated_area_error_relative':j['max_isolated_line_area_relative_error'],'max_boundary_area_error_relative':j['max_boundary_line_area_relative_error'],'max_isolated_centroid_error_nm':j['max_isolated_centroid_error_nm']})
comparisons=[]
for i in [0,1]:
 p,q=arrays[i:i+2];a,b=mets[i:i+2];diff={'from_tag':cases[i][0],'to_tag':cases[i+1][0],'relative_total_power_change':float(q.sum()/p.sum()-1),'whole_spectrum_L1_change_relative_to_final_integral':float(np.sum(abs(q-p))/q.sum()),'maximum_feature_relative_area_error_change':max(abs(x['relative_area_error']-y['relative_area_error']) for x,y in zip(a['features'],b['features'])),'maximum_feature_centroid_change_nm':max(abs(x['recovered_centroid_nm']-y['recovered_centroid_nm']) for x,y in zip(a['features'],b['features']))};assert abs(diff['relative_total_power_change'])<.001;comparisons.append(diff)
report={'status':'SPECTRAL_INTEGRATION_REFINEMENT_PASS_FOR_REPORTED_METRICS','cases':results,'comparisons':comparisons,'scope':'Checks actual spectral integration refinements only. Native wavelength-interpolation and pixel-area checks are separate. Does not establish pupil/slit quadrature convergence or physical diffraction resolution; fixed 4704 rays per native wavelength.'}
print(json.dumps(report,indent=2))

```

## 实际执行输出

```json
{
  "status": "SPECTRAL_INTEGRATION_REFINEMENT_PASS_FOR_REPORTED_METRICS",
  "cases": [
    {
      "tag": "phys_v2step001_geometryonly",
      "continuum_step_nm": 0.01,
      "gaussian_line_quadrature_points": 32,
      "recovered_total_power_W": 4.807700095913099e-10,
      "continuum_relative_RMS": 2.622978592898112e-06,
      "max_isolated_area_error_relative": 0.0068576168849106,
      "max_boundary_area_error_relative": 0.004660504293245382,
      "max_isolated_centroid_error_nm": 0.0004241842169676602
    },
    {
      "tag": "phys_v2step002_geometryonly_finalv4",
      "continuum_step_nm": 0.005,
      "gaussian_line_quadrature_points": 32,
      "recovered_total_power_W": 4.807315823883031e-10,
      "continuum_relative_RMS": 2.4134230603770303e-06,
      "max_isolated_area_error_relative": 0.004196174965748645,
      "max_boundary_area_error_relative": 0.005548750676811043,
      "max_isolated_centroid_error_nm": 0.00042490313182952377
    },
    {
      "tag": "phys_v2step002g64_geometryonly_finalv12",
      "continuum_step_nm": 0.005,
      "gaussian_line_quadrature_points": 64,
      "recovered_total_power_W": 4.807323044441501e-10,
      "continuum_relative_RMS": 2.4134230603780916e-06,
      "max_isolated_area_error_relative": 0.004277383030783177,
      "max_boundary_area_error_relative": 0.00556706856194511,
      "max_isolated_centroid_error_nm": 0.0004323572406974563
    }
  ],
  "comparisons": [
    {
      "from_tag": "phys_v2step001_geometryonly",
      "to_tag": "phys_v2step002_geometryonly_finalv4",
      "relative_total_power_change": -7.992845277404736e-05,
      "whole_spectrum_L1_change_relative_to_final_integral": 0.0009022867763348315,
      "maximum_feature_relative_area_error_change": 0.008021040283100134,
      "maximum_feature_centroid_change_nm": 6.796432427336185e-05
    },
    {
      "from_tag": "phys_v2step002_geometryonly_finalv4",
      "to_tag": "phys_v2step002g64_geometryonly_finalv12",
      "relative_total_power_change": 1.5019937809057637e-06,
      "whole_spectrum_L1_change_relative_to_final_integral": 0.0007095873158044976,
      "maximum_feature_relative_area_error_change": 8.12080650345326e-05,
      "maximum_feature_centroid_change_nm": 0.00010035760635673796
    }
  ],
  "scope": "Checks actual spectral integration refinements only. Native wavelength-interpolation and pixel-area checks are separate. Does not establish pupil/slit quadrature convergence or physical diffraction resolution; fixed 4704 rays per native wavelength."
}
```
