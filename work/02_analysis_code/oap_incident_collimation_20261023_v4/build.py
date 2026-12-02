"""Mechanical frozen dependency copies and independent v4 run settings."""
from pathlib import Path
import ast
import json

here = Path(__file__).resolve().parent
root = here.parents[2]
v3 = here.with_name(here.name[:-2]+'v3')
formal = root/'work/02_analysis_code/oap_corrected_fullband_inverse_20261021_v1'
for name, origin in [('diagnostic.py', v3), ('native_zbf_reader.py', formal), ('field_map.py', formal), ('geometry.py', formal)]:
    target = here/name
    assert not target.exists()
    target.write_bytes((origin/name).read_bytes())
launch = (v3/'launch.sh').read_text(encoding='utf-8').replace(v3.name, here.name).replace('code/diagnostic.py', 'code/map_and_refine.py')
(here/'launch.sh').write_text(launch, encoding='utf-8', newline='\n')
cfg = json.loads((v3/'config.json').read_text(encoding='utf-8'))
cfg.update(version=here.name, orders=[1, 5, 7, 11, 15], propagation_m=[0., .0001, .001, .01],
           padding=2, padding_check=2, RF_window_m=.0032, RF_grid=1024,
           source_refinement='GH21 additionally at 200 nm; same untruncated nominal Gaussian distribution')
(here/'config.json').write_text(json.dumps(cfg, indent=2), encoding='utf-8', newline='\n')
for path in here.glob('*.py'):
    ast.parse(path.read_text(encoding='utf-8'))
print('v4 copies and syntax passed')
