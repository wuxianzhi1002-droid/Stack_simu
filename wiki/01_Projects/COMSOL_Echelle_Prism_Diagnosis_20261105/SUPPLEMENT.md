# 补充量级与原清单复核

只读输入 CALCULATION_V2.md 的已完成输出和原模型清单；依赖与主核算相同，无随机数。源码如下，可直接在仓库根目录执行，输出仅到终端。

```python
from pathlib import Path
import json, math, hashlib
import numpy as np
base=Path('wiki/01_Projects/COMSOL_Echelle_Prism_Diagnosis_20261105')
output=(base/'CALCULATION_V2.md').read_text(encoding='utf-8').split('## 实际运行输出',1)[1]
items={}
for line in output.splitlines():
 if ' ' in line and line.split(' ',1)[0] in ['chief_centers','basis','projection_check']:
  key,value=line.split(' ',1);items[key]=json.loads(value)
r=items['chief_centers'][1];S=np.array(items['basis']['S']);pp=np.array(items['basis']['plane_point_mm'])
print('reference_free_propagation_mm',np.dot(pp-np.array(r['exit_mm']),S))
print('thin_prism_adjacent_urad',[math.atan(.21/6)*abs(items['chief_centers'][i]['n_relative']-items['chief_centers'][i+1]['n_relative'])*1e6 for i in [0,1]])
print('ideal_circular_pupil_rayleigh_urad_D1p5mm',1.22*526e-6/1.5*1e6)
print('aperture6mm_apex60_thickness_range_mm_if_min1',[1,1+6*math.tan(math.radians(60))])
P=Path('work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism')
man=json.loads((P/'three_orders_manifest_v1.json').read_text(encoding='utf-8'))
checks={n:(P/n).stat().st_size==v['bytes'] and hashlib.sha256((P/n).read_bytes()).hexdigest()==v['sha256'] for n,v in man.items()}
print('original_manifest_passed',sum(checks.values()),'of',len(checks));assert all(checks.values())

```

## 实际输出

```text
reference_free_propagation_mm 107.18508139526989
thin_prism_adjacent_urad [15.387169132220944, 15.596935564376011]
ideal_circular_pupil_rayleigh_urad_D1p5mm 427.81333333333333
aperture6mm_apex60_thickness_range_mm_if_min1 [1, 11.39230484541326]
original_manifest_passed 12 of 12
```
