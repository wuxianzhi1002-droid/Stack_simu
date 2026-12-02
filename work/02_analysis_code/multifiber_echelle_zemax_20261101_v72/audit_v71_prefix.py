from pathlib import Path
import json, runpy
root=Path(r'D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu')
runner=root/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v72/run_181node_core_huygens_resume.py'
ns=runpy.run_path(str(runner),run_name='v72_preflight_module')
nodes,_=ns['core_nodes']()
fields,audit=ns['load_verified_v71_prefix'](nodes)
out=root/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v72'
out.mkdir(parents=True,exist_ok=True)
p=out/'recovery_preflight.json'
p.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:audit[k] for k in ('imported_completed_fields','errors','npz_set_verified','arrays_finite_and_nonzero','extra_uncompleted_cfg','overwrite_or_rerun_prior_cases')},ensure_ascii=False))
