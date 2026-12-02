from pathlib import Path
import json,sys
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[3]
sys.path.insert(0,str(ROOT/'work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1'));import run_stage1 as s
j=json.loads((R/'physical_prism_preflight_v1.json').read_text());P,Dp,mat,mapping,iv=s.cm.upstream.load_inputs();F=s.cm.upstream.build_frames(mapping,Dp);checks=[]
for row in j['rows']:
 z=np.load(R/row['raw']);cfg=j['configurations'][row['kind']];p=z['positions_design_mm'];d=z['directions_design'];a=z['alive'];nl=len(z['wavelengths_nm']);wl=np.repeat(z['wavelengths_nm'],len(a)//nl);n=np.array([s.cm.upstream.sellmeier_nm(x,mat) for x in z['wavelengths_nm']]);n=np.repeat(n,len(a)//nl);res=[]
 for idx,face in enumerate(cfg['faces'],2):
  h=np.array(face['normal']);c=np.array(face['center_mm']);inp=d[:,idx-1];dot=inp@h;ratio=1/n if face['enter_CaF2'] else n;tan=(inp-dot[:,None]*h)*ratio[:,None];q=1-np.sum(tan*tan,axis=1);pred=tan+np.sqrt(np.maximum(0,q))[:,None]*h;valid=a[:,idx-1]&a[:,idx];res.append({'surface':idx,'valid_direction_max_residual':float(np.max(np.linalg.norm(pred[valid]-d[valid,idx],axis=1))) if np.any(valid) else None,'forward_normal_min_dot_for_incoming_live':float(np.min(dot[a[:,idx-1]])) if np.any(a[:,idx-1]) else None,'TIR_for_incoming_live':int(np.sum(a[:,idx-1]&(q<0))),'plane_max_residual_mm':float(np.max(abs((p[valid,idx]-c)@h))) if np.any(valid) else None,'new_loss_count':int(np.sum(a[:,idx-1]&~a[:,idx]))})
 checks.append({'kind':row['kind'],'order':row['order'],'faces':res})
result={'task_id':j['task_id'],'scope':'Independent vector Snell and plane residual recomputation from actual native surface states; excludes lost rays from success residual but explicitly reports loss counts and TIR','maximum_Snell_direction_residual':max(q['valid_direction_max_residual'] for z in checks for q in z['faces'] if q['valid_direction_max_residual'] is not None),'maximum_plane_residual_mm':max(q['plane_max_residual_mm'] for z in checks for q in z['faces'] if q['plane_max_residual_mm'] is not None),'TIR_total_incoming_live':sum(q['TIR_for_incoming_live'] for z in checks for q in z['faces']),'checks':checks};(R/'physical_prism_preflight_physics_check.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))
