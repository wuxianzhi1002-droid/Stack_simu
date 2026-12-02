from pathlib import Path
import json,math,importlib.util,time,hashlib
import numpy as np
T=Path(__file__).resolve().parents[1];EX=T/'executor';OUT=EX/'results';LOG=EX/'logs';OUT.mkdir(exist_ok=True);LOG.mkdir(exist_ok=True)
seeds_data=json.loads((T/'review/axis_seed_search_v1.json').read_text(encoding='utf-8'));pupil_data=json.loads((T/'review/seed_pupil_jacobian_audit_v1.json').read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('kernel',EX/'angular_reference_kernel_v2_copy.py');k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
# Parent-vetted angular Jacobian audit selects only seeds with an effective F/# >= 2 estimate and center-axis fit in an 8k x 8k detector.
selected=[r for r in pupil_data['rows'] if r['all_pupil_and_axis_budget_checks']]
seeds=[seeds_data['seeds'][r['seed_index']] for r in selected]
# Rank by fewer arms, then seed primary dimensions; cap 8 diverse candidates per arm count for full common-x validation.
by={n:[] for n in (1,2,3)}
for s,audit in zip(seeds,selected):
 by[s['arm_count']].append((s,audit))
for n in by:by[n].sort(key=lambda sa:(-min(x['minimum_axis_gap_pixels'] for x in sa[0]['arms']),sa[0]['parameters']['grating_projected_length']))
picks=[]
for n in (1,2,3):picks.extend(by[n][:8])
results=[];start=time.time()
for s,audit in picks:
 P0=s['parameters'];arms=[]
 for j,(seedarm,pupil) in enumerate(zip(s['arms'],audit['pupil_checks'])):
  P=k.parameters(blaze=P0['blaze'],density=P0['density'],entrance_F=P0['entrance_F'],compression=P0['compression'],camera_F=pupil['selected_nominal_F'],pitch=P0['pitch'],pixel=P0['pixel'])
  scale=P0['focal_scale']
  for key in ('fcol','D','fcam','grating_projected_length'):P[key]*=scale
  model=seedarm['model'];kind='prism' if model['kind']=='prism' else 'grism';band=tuple(seedarm['band_nm'])
  result=k.cross_section_screen(P,kind,band=band,nodes=17,boundary=32,xstep_pixels=.5)
  arms.append({'band_nm':band,'fixed_cross_disperser':model,'reference_parameters':P,'pupil_audit':pupil,'full_xy_reference':result})
 valid=all(a['full_xy_reference']['invalid']==0 and a['full_xy_reference']['nonmonotonic_boundary_curves']==0 and isinstance(a['full_xy_reference']['minimum_common_x_edge_gap_pixels'].get('same_order'),(int,float)) and a['full_xy_reference']['minimum_common_x_edge_gap_pixels']['same_order']>=2 for a in arms)
 results.append({'seed_index':audit['seed_index'],'arm_count':s['arm_count'],'parameters':P0,'source_axis_seed':s['arms'],'pupil_and_nominal_camera_fnumber_audit':audit['pupil_checks'],'full_xy_arm_results':arms,'full_core_same_order_ge_2px_every_arm':valid,'classification':'finite-node fixed-pose non-native reference; candidate requires coordinator review'})
out={'task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','scope':'Full x/y finite core boundary screening for parent-vetted pupil-Jacobian survivors; each arm uses its assigned wavelength band and a fixed selected cross-disperser pose; no native Optiland pass','seed_input_sha256':hashlib.sha256((T/'review/axis_seed_search_v1.json').read_bytes()).hexdigest(),'pupil_audit_sha256':hashlib.sha256((T/'review/seed_pupil_jacobian_audit_v1.json').read_bytes()).hexdigest(),'kernel_sha256':hashlib.sha256((EX/'angular_reference_kernel_v2_copy.py').read_bytes()).hexdigest(),'survivors_available':len(selected),'selected_per_arm_count':8,'selected_count':len(picks),'nodes_per_order':17,'boundary_points_per_fiber':32,'common_x_step_pixels':.5,'runtime_seconds':time.time()-start,'candidates':results,'limitations':['Pupil F/# is from independent angular Jacobian and not finite-stop native tracing','Finite boundary nodes and wavelength nodes not converged','Equal-count reciprocal-wavelength bands are heuristic cuts; physical splitter remains unmodeled','All parasitic cross-grating orders require separate sorting and are not assumed rejected','No PSF, coatings, efficiency, physical raytrace or manufacturing analysis']}
(OUT/'stageA_survivor_full_xy_v1.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'survivors':len(selected),'selected':len(picks),'seconds':out['runtime_seconds'],'result':[{'seed':r['seed_index'],'arms':r['arm_count'],'valid':r['full_core_same_order_ge_2px_every_arm'],'pupilF':[a['pupil_audit']['minimum_effective_F_after_selection'] for a in r['pupil_and_nominal_camera_fnumber_audit']],'same_order_gaps':[a['full_xy_reference']['minimum_common_x_edge_gap_pixels']['same_order'] for a in r['full_xy_arm_results']],'cross_order':[{'adj':a['full_xy_reference']['minimum_common_x_edge_gap_pixels']['adjacent_order'],'other':a['full_xy_reference']['minimum_common_x_edge_gap_pixels']['other_cross_order']} for a in r['full_xy_arm_results']]} for r in results]},ensure_ascii=False))