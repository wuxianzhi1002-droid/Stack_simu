from pathlib import Path
import json
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/results/stageA_shortlist_band_geometry_v1.json');d=json.loads(p.read_text(encoding='utf-8'))
for s in d['arm_summaries']:
 print('ARMS',s['arms'])
 for r in s['evaluations']:
  q=r['candidate'];g=r['common_x_gap_px'];print(r['rank'],q['cross_kind'],q['blaze_deg'],q['echelle_lines_mm'],q['entrance_F'],q['pupil_compression'],q['camera_F'],g)