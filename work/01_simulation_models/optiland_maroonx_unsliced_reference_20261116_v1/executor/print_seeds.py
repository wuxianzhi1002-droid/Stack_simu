from pathlib import Path
import json
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/axis_seed_search_v1.json');d=json.loads(p.read_text(encoding='utf-8'))
print('seeds',len(d['seeds']),'calls',d['cross_model_calls'])
for s in d['seeds'][:20]:
 P=s['parameters'];a=s['arms'][0];m=a['model'];print('arms',s['arm_count'],'b',P['blaze'],'g',P['density'],'scale',P['focal_scale'],'fc',P['fcol'],'D',P['D'],'fca',P['fcam'],'band',a['band_nm'],'model',m,'gap',a['minimum_axis_gap_pixels'],'yspan',a['axis_span_y_mm'],'center orders',a['full_center_order_count'])