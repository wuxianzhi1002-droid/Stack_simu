"""Create isolated mechanical copies; originals are never overwritten."""
from pathlib import Path
import hashlib
import json
import shutil
import numpy as np
from scipy.stats import qmc
HERE=Path(__file__).resolve().parent
ANALYSIS=HERE.parent
FREE=['gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
LO=np.array([95,-.05,-.05,20,1,30,30]);HI=np.array([105,.05,.05,40,20,50,50])
copies={
 'stable_backend.py':ANALYSIS/'multi_roi_stage3_stable_sampling_20261012/stable_backend.py',
 'baseline_manifest.json':ANALYSIS/'multi_roi_stage3_stable_sampling_20261012/baseline_manifest.json',
 'formal_noise_v10.py':HERE.parents[1]/'01_simulation_models/01_Lumerical_Workflow/main_v10.py',
}
for name,source in copies.items():
    if (HERE/name).exists(): raise RuntimeError('Preserve existing '+name)
    shutil.copyfile(source,HERE/name)
source=ANALYSIS/'multi_roi_unknown_film_20261011/unknown_backend.py'
s=source.read_text(encoding='utf-8').replace('-.005, -.005','-.05, -.05').replace('.005, .005','.05, .05')
(HERE/'seven_backend.py').write_text(s,encoding='utf-8',newline='\n')
source=ANALYSIS/'multi_roi_stage3_stable_sampling_20261012/invert_blind.py'
s=source.read_text(encoding='utf-8').replace('from unknown_backend import','from seven_backend import')
s=s.replace("g = UnknownFilm(backend='cuda')", "known=json.loads(args.instrument.read_text()) if args.instrument else {}\n        if set(known)&{'gap_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'}: raise ValueError('Unknown parameters forbidden in instrument input')\n        g = UnknownFilm(config=known,backend='cuda')")
s=s.replace("parser.add_argument('--observations'", "parser.add_argument('--instrument',type=Path)\n    parser.add_argument('--observations'")
# Device closure points additionally cover the newly requested tilt envelope.
s=s.replace('[100.24, .0013, -.0009,','[100.24, .043, -.039,').replace('[99.87, -.002, .003,','[99.87, -.049, .047,')
(HERE/'invert_blind.py').write_text(s,encoding='utf-8',newline='\n')
base=json.loads((HERE/'baseline_manifest.json').read_text())['configuration']
(HERE/'known_instrument.json').write_text(json.dumps({k:v for k,v in base.items() if k not in FREE},indent=2))
points=qmc.scale(qmc.LatinHypercube(d=7,seed=20261014).random(20),LO,HI)
cases=[dict(id=f'LHS_{i+1:02d}',kind='Latin_hypercube',parameters=u.tolist()) for i,u in enumerate(points)]
challenges=[('zero_tilt',[101.16,0,0,26,13,44,36]),('interior_A',[100.24,.0013,-.0009,23,17,47,33]),
 ('interior_B',[99.87,-.002,.003,37,4,32,48]),('near_lower',[95.01,-.049,.049,20.01,19.99,30.01,49.99]),
 ('near_upper',[104.99,.049,-.049,39.99,1.01,49.99,30.01]),('large_same',[100.37,.049,.049,34,6,46,32]),
 ('large_opposite',[100.37,.049,-.049,34,6,46,32]),('exact_boundary',[95,-.05,.05,20,20,30,50])]
cases += [dict(id=name,kind='challenge',parameters=u) for name,u in challenges]
manifest=dict(cases=cases,design_seed=20261014,search_seeds=[2026101401,2026101402],
 parameter_names=FREE,bounds=[LO.tolist(),HI.tolist()],points_per_ROI=20001,ROI_count=5,
 wavelength_nm=[200,600],output_step_nm=.02,first_batch_noise='none',
 source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')})
(HERE/'design.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Created 28 independent design configurations; no optical calculations performed')
