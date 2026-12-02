import importlib.util, json, sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
p=ROOT/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py'
spec=importlib.util.spec_from_file_location('fixed_michelson',p); m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m)
out=ROOT/'work/04_results_and_datasets/michelson_five_roi_fringe_20261130_v1'; out.mkdir(parents=True,exist_ok=True)
g=m.read(ROOT/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json')
relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH)); sample=m.sample_geometry(g['case'],g['RF_lower_vertex_mm'][0])
for w in range(225,600,25):
 if w in (400,500): continue
 dest=out/f'broadband_ray_{w:03d}.json'
 if dest.exists():
  print('preserved',w,flush=True); continue
 rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']); fixed={n:m.arm(n,w,sample=sample) for n in ('prompt','cavity')}; ref=m.arm('reference',w,0); cases=[]
 for j,field in enumerate(g['object_roi_uv_mm']):
  for k,q in enumerate(g['p0_pupil_q']):
   p,v=m.launch_at(fixed['prompt'],sample,field,q,w); paths=[]
   for name,model in [*fixed.items(),('reference',ref)]:
    a=m.trace(model,p,v,w); b,xy,clear,blocked=relay.continue_trace(rel,a,w)
    paths.append(dict(path=name,shift_mm=0.,arm=a,relay=b,fiber_xy_mm=xy.tolist(),valid=not blocked and all(x['native_alive'] for x in a+b)))
   cases.append(dict(wavelength_nm=w,roi=j,pupil=k,paths=paths))
 assert all(p['valid'] for c in cases for p in c['paths'])
 dest.write_text(json.dumps(cases,ensure_ascii=False),encoding='utf8'); print('saved',w,flush=True)
