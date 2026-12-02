from pathlib import Path
import numpy as np,json,importlib.util
T=Path(__file__).resolve().parents[1];s=importlib.util.spec_from_file_location('diag',T/'review/probe_red_edge_fold_collision_v1.py');# Reuse only slab function via AST, never re-run native probes.
import ast
ns={'np':np};tree=ast.parse((T/'review/probe_red_edge_fold_collision_v1.py').read_text());code=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef)],type_ignores=[]);exec(compile(code,'slab_function_only','exec'),ns)
rows=[]
for raw in sorted((T/'review/red_edge_upstream_probe_v1').glob('*.npz')):
 D=np.load(raw);M=json.loads(raw.with_suffix('.json').read_text());C=np.array(M['fold']['center_mm']);B=np.array(M['fold']['frame_global']);alive=D['valid'][:,-1];w=D['source_weight'];local=(D['positions'][:,4]-C)@B;needed=np.max(np.abs(local[D['accepted_branch'],:2]),axis=0);a=(D['positions'][:,-1]-C)@B;delta=(D['white_pupil_reference_positions']-D['positions'][:,-1])@B
 for hu in [200.,190.,180.,170.,160.,150.,140.,130.,120.]:
  lo=np.array([-hu,-10.,0.]);hi=np.array([hu,10.,30.]);enter=np.zeros(len(a));leave=np.ones(len(a));ok=alive.copy()
  for j in range(3):
   z=np.abs(delta[:,j])<1e-14;ok&=(~z)|((a[:,j]>=lo[j])&(a[:,j]<=hi[j]));den=np.where(z,1,delta[:,j]);v1=(lo[j]-a[:,j])/den;v2=(hi[j]-a[:,j])/den;enter=np.maximum(enter,np.where(z,-np.inf,np.minimum(v1,v2)));leave=np.minimum(leave,np.where(z,np.inf,np.maximum(v1,v2)))
  hit=ok&(leave-enter>1e-9)&(leave>1e-9)&(enter<1-1e-9)
  rows.append(dict(raw=str(raw.relative_to(T)),fold_half_u_mm=hu,desired_fold_sample_abs_uv_max_mm=needed.tolist(),desired_sample_clear=bool(hu>=needed[0] and 10>=needed[1]),post_relay_backing_collision=int(hit.sum()),blocked_each_fiber=[float(w[hit&(D['fiber_id']==k)].sum()) for k in range(1,6)]))
(T/'review/red_edge_fold_footprint_v1.json').write_text(json.dumps({'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','rows':rows,'scope':'Conditional dimension refinement on two finite red-edge native cases, not continuous full-band proof. No native rerun. Aperture must retain full source/pupil boundaries in later pilot.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
