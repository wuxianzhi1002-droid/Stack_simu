import importlib.util,json,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('m',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));sample=m.sample_geometry(g['case'],g['RF_lower_vertex_mm'][0]);out=R/'work/04_results_and_datasets/michelson_five_roi_spectrum_20261130_v1'
for w in (200,400,600):
 dest=out/f'reference_pm2_{w}.json';rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);prompt=m.arm('prompt',w,sample=sample);refs={sh:m.arm('reference',w,sh) for sh in (-2.,2.)};rows=[]
 for j,field in enumerate(g['object_roi_uv_mm']):
  for k,q in enumerate(g['p0_pupil_q']):
   p,v=m.launch_at(prompt,sample,field,q,w)
   for sh,ref in refs.items():
    a=m.trace(ref,p,v,w);b,xy,clear,blocked=relay.continue_trace(rel,a,w);rows.append(dict(wavelength_nm=w,roi=j,pupil=k,shift_mm=sh,relay=b,fiber_xy_mm=xy.tolist(),valid=not blocked and all(x['native_alive'] for x in a+b)))
 assert all(r['valid'] for r in rows);dest.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8');print('saved',w,len(rows),flush=True)
