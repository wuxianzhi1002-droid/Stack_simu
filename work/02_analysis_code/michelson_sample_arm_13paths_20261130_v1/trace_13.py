import json,sys,importlib.util
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('fixed13',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
O=R/'work/04_results_and_datasets/michelson_sample_arm_13paths_20261130_v1';O.mkdir(parents=True,exist_ok=True);g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));sample=m.sample_geometry(g['case'],g['RF_lower_vertex_mm'][0]);basis=relay.basis

def armN(w,j):
 if j==0:return m.arm('prompt',w,sample=sample)
 outer,lower,rear,no,nl,nr,_=sample;window=lambda title,mat:m.tilted_face(title,outer,no,mat,m.RF_DIAMETER);mouth=lambda title,mat:m.tilted_face(title,lower,nl,mat,m.RF_DIAMETER)
 seq=[m.face('BS front input',(0,0,0),'mirror'),m.face('compensator front outbound',m.COMP_FRONT,'C79-80'),m.face('compensator rear outbound',m.COMP_BACK),window('RF outer outbound','C79-80'),mouth('RF lower into cavity','air')]
 for k in range(j):
  seq.append(m.tilted_face(f'backplate hit {k+1}',rear,nr,'mirror',m.RF_DIAMETER))
  if k<j-1:seq.append(mouth(f'inner reflection {k+1}','mirror'))
 seq += [mouth('RF lower out of cavity','C79-80'),window('RF outer return','air'),m.face('compensator rear return',m.COMP_BACK,'C79-80'),m.face('compensator front return',m.COMP_FRONT),m.face('BS front return',(0,0,0),'C79-80'),m.face('BS rear output',m.BS_BACK),m.face('P1',m.P1,ry=np.pi/2,diameter=200.)]
 return m.native(f'sample {j}',seq,m.P0,w)
for w in (200,400,500,600):
 target=O/f'ray_{w}.json';rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);models=[armN(w,j) for j in range(13)];ref=m.arm('reference',w);rows=[]
 for roi,field in enumerate(g['object_roi_uv_mm']):
  for z,q in enumerate(g['p0_pupil_q']):
   p,v=m.launch_at(models[0],sample,field,q,w);ra=m.trace(ref,p,v,w);rb,rxy,clear,block=relay.continue_trace(rel,ra,w);r=dict(xy=rxy.tolist(),opl=rb[-1]['opl_mm'],slope=(np.array(rb[-1]['direction'])@basis)[:2].tolist(),valid=not block and all(x['native_alive'] for x in ra+rb));paths=[]
   for j,model in enumerate(models):
    a=m.trace(model,p,v,w);b,xy,cl,blocked=relay.continue_trace(rel,a,w);valid=not blocked and all(x['native_alive'] for x in a+b);inside=float(np.linalg.norm(xy-np.array(g['fiber_centers_mm'][roi])))<=.1
    surfaces=[{'name':x['surface'],'xyz_mm':x['xyz_mm'],'local_radius_mm':x['local_radius_mm'],'clear_radius_mm':x['clear_radius_mm'],'alive':x['native_alive']} for x in a if 'backplate hit' in x['surface'] or 'inner reflection' in x['surface'] or 'RF lower out' in x['surface']]
    paths.append(dict(order=j,xy=xy.tolist(),opl=b[-1]['opl_mm'],slope=(np.array(b[-1]['direction'])@basis)[:2].tolist(),valid=valid,inside=inside,fold_clearance_mm=cl,surfaces=surfaces))
   rows.append(dict(wavelength_nm=w,roi=roi,source_mode=z,reference=r,paths=paths))
  print('wavelength',w,'ROI',roi,'done',flush=True)
 target.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8');print('saved',target,'valid',all(p['valid'] for x in rows for p in x['paths']),flush=True)
