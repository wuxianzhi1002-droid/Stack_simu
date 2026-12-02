from pathlib import Path
import json,numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';E=T/'route_A/executor';O=T/'review';cfg=json.loads((E/'checkpoints/routeA_chief_layout_source_v1.json').read_text())['source_condition'];ki=np.array(cfg['source_direction_design']);kt=np.array(cfg['target_direction_design']);ki/=np.linalg.norm(ki);kt/=np.linalg.norm(kt);delta=float(np.linalg.norm(kt-ki));rows=[]
for p in sorted((E/'models').glob('routeA_candidate_d*_v1.json')):
 c=json.loads(p.read_text());d=float(c['density_lines_mm']);required=.4/(1000/d);rows.append({'density_lines_per_mm':d,'required_momentum_norm_q1_at400nm':required,'desired_total_direction_change_norm':delta,'necessary_direction_kinematic_condition_pass':delta+1e-12>=required,'recorded_pointing_residual':c['pointing_residual'],'comment':'Necessary condition only; passing does not prove source/beam support or a valid optical layout.'})
rep={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_A','scope':'Independent algebraic review of routeA pilot fixed old camera target only; no native trace or family-wide conclusion.','source':str((E/'checkpoints/routeA_chief_layout_source_v1.json').relative_to(R)),'cases':rows}
(O/'route_A_initial_pose_precheck_v1.json').write_text(json.dumps(rep,indent=2),encoding='utf8');print(json.dumps(rep))
