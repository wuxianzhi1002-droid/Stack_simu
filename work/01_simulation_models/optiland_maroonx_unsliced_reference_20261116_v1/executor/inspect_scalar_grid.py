from pathlib import Path
import gzip,csv
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/independent_scalar_full_grid_v1.csv.gz')
with gzip.open(p,'rt',encoding='utf-8',newline='') as f:
 rows=list(csv.DictReader(f))
print(len(rows),rows[0].keys())
for arms in ('1','2','3'):
 print('arms',arms,'passing',sum(r['necessary_strip_screen']=='True' for r in rows if r['arms']==arms))