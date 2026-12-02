import json,sys,ast,importlib.util
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1';p=R/'work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py';spec=importlib.util.spec_from_file_location('fixed',p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
g=m.read(R/'work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/geometry.json');relay=m.Relay(m.read(m.G_PATH),m.read(m.F_PATH),m.read(m.M_PATH));sample=m.sample_geometry(g['case'],g['RF_lower_vertex_mm'][0]);fn=ast.parse((R/'work/02_analysis_code/michelson_sample_arm_13paths_20261130_v1/trace_13.py').read_text());func=next(x for x in fn.body if isinstance(x,ast.FunctionDef) and x.name=='armN');env={'m':m,'sample':sample,'np':np};exec(compile(ast.fix_missing_locations(ast.Module(body=[func],type_ignores=[])),'trace_13.py','exec'),env);armN=env['armN']
w=400.;rel=relay.optic(w,g['new_primary_radius_mm'],g['new_fold_to_fiber_mm'],g['new_corrector_slopes']);results=[]
def rot(a,b):
 cross=np.cross(a,b);ss=np.linalg.norm(cross);cc=a@b
 if ss<1e-14:return np.eye(3)
 axis=cross/ss;K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
 return np.eye(3)+ss*K+(1-cc)*(K@K)
def transport(rows,v,E,path):
 for row in rows:
  out=np.array(row['direction']);name=row['surface'];ref=(name in ['scan mirror','BS front recombination','RF lower prompt reflection','primary spherical mirror','fold mirror'] or name.startswith('backplate hit') or name.startswith('inner reflection') or (name=='BS front input' and path!='reference'))
  if ref:
   n=v-out;n/=np.linalg.norm(n);E=(np.eye(3)-2*np.outer(n,n))@E
  else:E=rot(v,out)@E
  v=out
 return v,E
for name,arm in [('reference',m.arm('reference',w))]+[(f'path{j}',armN(w,j)) for j in range(13)]:
 v=m.direction([0,0]);p=m.P0.copy();a=m.trace(arm,p,v,w);b,xy,clear,blocked=relay.continue_trace(rel,a,w);E=np.array([[1.,0.],[0.,1.],[0.,0.]]);v,E=transport(a,v,E,name);v=v@m.P1_BASIS;E=m.P1_BASIS.T@E;v,E=transport(b,v,E,name);J=(relay.basis.T@E)[:2];results.append(dict(name=name,J=J.tolist(),orthogonality_error=float(np.linalg.norm(J.T@J-np.eye(2)))))
J0=np.array(results[0]['J']);
for r in results[1:]:r['reference_relative_J']=(J0.T@np.array(r['J'])).tolist()
(O/'polarization_geometry_400.json').write_text(json.dumps(results,indent=2));print(json.dumps(results[:3],indent=2))
