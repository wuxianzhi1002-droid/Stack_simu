import json,sys,importlib.util
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1';p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';sp=importlib.util.spec_from_file_location('m',p);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m);g=json.loads((O/'geometry_alignment.json').read_text());res={}
for case in ['wedge','parallel_aligned','parallel_unaligned_control']:
 v=g['cases'][case];s=tuple(np.array(v[k]) for k in ['outer_vertex_mm','mouth_vertex_mm','rear_vertex_mm','outer_normal','mouth_normal','rear_normal','basis']);s=list(s);s[0]=np.array(g['cases']['wedge']['outer_vertex_mm']) if case=='parallel_unaligned_control' else s[0];s=tuple(s);arm=m.arm('prompt',400,sample=s);ref=m.arm('reference',400)
 def launch(z):return m.P0+np.array([z[0],z[1],0.])
 def f(z):
  row=m.trace(arm,launch(z),np.array([0.,0.,1.]),400);hit=np.array(next(t['xyz_mm'] for t in row if t['surface']=='RF lower prompt reflection'));return ((hit-s[1])@s[6].T)
 sol=least_squares(f,[0.,0.],xtol=1e-12,ftol=1e-12,gtol=1e-12);assert np.linalg.norm(f(sol.x))<1e-8;start=launch(sol.x);a=m.trace(arm,start,np.array([0.,0.,1.]),400);b=m.trace(ref,start,np.array([0.,0.,1.]),400);res[case]={'launch_xy_mm':sol.x.tolist(),'center_hit_residual_mm':f(sol.x).tolist(),'P1_position_difference_mm':(np.array(a[-1]['xyz_mm'])-b[-1]['xyz_mm']).tolist(),'P1_direction_difference':(np.array(a[-1]['direction'])-b[-1]['direction']).tolist(),'opl_difference_mm':a[-1]['opl_mm']-b[-1]['opl_mm']}
(O/'geometry_center_validation_outerpivot.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
