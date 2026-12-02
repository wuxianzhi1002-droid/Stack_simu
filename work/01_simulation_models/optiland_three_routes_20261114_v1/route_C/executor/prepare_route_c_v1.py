from pathlib import Path
import hashlib, json, shutil
REPO=Path.cwd().resolve()
TASK=REPO/'work'/'01_simulation_models'/'optiland_three_routes_20261114_v1'
MOTHER=TASK/'mother'/'executor'
ROUTE=TASK/'route_C'
EX=ROUTE/'executor'
WIKI=REPO/'wiki'/'01_Projects'/'Optiland_Three_Routes_Review_20261114'/'route_C'
for p in [EX, EX/'vendor'/'prism', EX/'vendor'/'paper'/'results_v3', EX/'vendor'/'step1', EX/'inputs', EX/'models', EX/'raw', EX/'checkpoints', EX/'logs', EX/'results', EX/'figures', WIKI]:
    p.mkdir(parents=True, exist_ok=True)
copy_pairs=[
 (MOTHER/'upstream'/'prism'/'build_prism_model.py', EX/'vendor'/'prism'/'build_prism_model.py'),
 (MOTHER/'upstream'/'paper'/'design_model_v3.py', EX/'vendor'/'paper'/'design_model_v3.py'),
 (MOTHER/'upstream'/'paper'/'results_v3'/'system_parameters_v3.json', EX/'vendor'/'paper'/'results_v3'/'system_parameters_v3.json'),
 (MOTHER/'upstream'/'paper'/'results_v3'/'order_intervals_v3.csv', EX/'vendor'/'paper'/'results_v3'/'order_intervals_v3.csv'),
 (MOTHER/'upstream'/'paper'/'material_caf2_2014.json', EX/'vendor'/'paper'/'material_caf2_2014.json'),
 (MOTHER/'upstream'/'step1'/'project_grating_interaction.py', EX/'vendor'/'step1'/'project_grating_interaction.py'),
 (MOTHER/'upstream'/'step1'/'model_coordinate_mapping.json', EX/'vendor'/'step1'/'model_coordinate_mapping.json'),
 (MOTHER/'models'/'active_baseline_config_v1.json', EX/'inputs'/'active_baseline_config_v1.json'),
 (MOTHER/'models'/'native_fixed_downstream_m65_400_v1.json', EX/'inputs'/'native_fixed_downstream_m65_400_v1.json'),
 (TASK/'dispatch'/'baseline_snapshot'/'candidate_entrance75_v1.json', EX/'inputs'/'candidate_entrance75_v1.json'),
 (TASK/'dispatch'/'COMMON_CONTRACT_v1.md', EX/'inputs'/'COMMON_CONTRACT_v1.md'),
 (TASK/'dispatch'/'ROUTE_C_v1.md', EX/'inputs'/'ROUTE_C_v1.md'),
 (TASK/'dispatch'/'PARAXIAL_SCREENING_NOTE_v1.md', EX/'inputs'/'PARAXIAL_SCREENING_NOTE_v1.md'),
 (TASK/'dispatch'/'PUBLIC_REFERENCE_NOTES_v1.md', EX/'inputs'/'PUBLIC_REFERENCE_NOTES_v1.md'),
 (TASK/'dispatch'/'COMMON_REUSE_AND_COUNTING_v1.md', EX/'inputs'/'COMMON_REUSE_AND_COUNTING_v1.md'),
 (TASK/'dispatch'/'BASELINE_HANDOFF_REVIEW_v1.md', EX/'inputs'/'BASELINE_HANDOFF_REVIEW_v1.md'),
 (MOTHER/'COMMON_BASELINE_READY.md', EX/'inputs'/'COMMON_BASELINE_READY.md'),
 (MOTHER/'parameters_common_baseline_v1.csv', EX/'inputs'/'parameters_common_baseline_v1.csv'),
]
for src,dst in copy_pairs:
    if not src.is_file(): raise FileNotFoundError(str(src))
    shutil.copy2(src,dst)
rows=[]
for src,dst in copy_pairs:
    rows.append({'source_repo_relative':str(src.relative_to(REPO)).replace('\\','/'),'local_file':str(dst.relative_to(REPO)).replace('\\','/'),'bytes':dst.stat().st_size,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
manifest={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01_C','copied_files':rows,'note':'Small frozen inputs/code only. Mother and dispatch were read-only. No large ray dataset copied.'}
(EX/'input_manifest_route_c_v1.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\\n',encoding='utf-8')
print(json.dumps({'copied':len(rows),'manifest':str((EX/'input_manifest_route_c_v1.json').relative_to(REPO)),'hash':hashlib.sha256((EX/'input_manifest_route_c_v1.json').read_bytes()).hexdigest()},ensure_ascii=False,indent=2))
