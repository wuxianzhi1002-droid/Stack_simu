from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent;ROOT=R.parents[3];E=R.parent/'executor';W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Camera_Focus_Review_20261109'
# Compare only actual optical geometry; metadata changes are recorded separately.
v2=json.loads((E/'actual_config_oap_tilt_m1_v2.json').read_text());v3=json.loads((E/'actual_config_oap_tilt_m1_v3.json').read_text());assert v2['camera']==v3['camera']
for k in ['center_design_mm','normal_design','main_axis_design','cross_axis_design','pixels','pixel_um']:assert v2['detector'][k]==v3['detector'][k]
files=list(R.iterdir())+list(W.glob('*.md'))+list((W/'prompts').glob('*.md'))
source_names=['actual_config_oap_tilt_m1_v2.json','actual_config_oap_tilt_m1_v3.json','run_camera_focus_screen_v5.py','resume_tilted_fullcore_v2.py','audit_centered_ccd_paths_v1.py','replay_exact_collision_witness_v1.py','repair_sparse_ray_mapping_v1.py','models/optiland_f450mm_off50_dist350_tiltm1_ccd_model_order044_v1.json','checkpoints/oap_tilt_m1_finite_path_audit_v1.json','checkpoints/oap_tilt_m1_exact_collision_witness_replay_v1.json','checkpoints/oap_tilt_m1_sparse_ray_map_repair_v1.json','raw/oap_tilt_m1_sparse_ray_map_v1.npz']
files += [E/x for x in source_names]
a=json.loads((R/'selected_tilted_camera_independent_audit_v1.json').read_text());files +=[R.parent/q['raw'] for q in a['rows']]
files +=[ROOT/'AGENTS.md',ROOT/'work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json']
rows=[]
for p in sorted(set(files)):
 if not p.is_file() or p.name in ['final_manifest_v1.json','final_manifest_verification_v1.json']:continue
 rows.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
m=dict(task_id=v2['task_id'],scope='Root independent review archive plus exact executor evidence consumed; not a claim to freeze all executor intermediate attempts',actual_native_new_rays_root=975047,actual_geometry_v2_v3_equal=True,validation='L1 and scoped geometric consistency checks only; no fullband full-core/PSF/resolution acceptance',files=rows)
p=R/'final_manifest_v1.json';p.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding='utf8')
bad=[x['path'] for x in rows if hashlib.sha256((ROOT/x['path']).read_bytes()).hexdigest()!=x['sha256']];out=dict(status='PASS' if not bad else 'FAIL',files_verified=len(rows),manifest_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),mismatches=bad);(R/'final_manifest_verification_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8');print(json.dumps(out,indent=2))
