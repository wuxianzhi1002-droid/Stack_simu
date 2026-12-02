"""Save authorized engineering-only gate relaxation and unchanged spectrum plan."""
import json,shutil
from common import *
if __name__=='__main__':
    OUT.mkdir(exist_ok=False)
    config=json.loads((PRIOR/'config.json').read_text(encoding='utf-8'))
    config['version']=HERE.name
    config['field_gate_change']={'user_request':'Relax gate and recompute full spectrum and inversion',
        'old_complex_L2':.001,'engineering_continue_complex_L2':.03,
        'legacy_sampling_pass':False,'window_convergence_pass':False,
        'numerical_integrity_and_geometric_gates_unchanged':True,
        'meaning':'Permission to compute engineering reference, NOT improved accuracy or complete qualification'}
    config['propagation_frame']='Right-handed forward RF B=R_native@diag(-1,1,-1); native beam x and Ex reversed; exp(-iwt) convention'
    config['production_release']=False
    save(HERE/'config.json',config)
    shutil.copy2(PRIOR/'initial_plan.json',HERE/'initial_plan.json')
    save(OUT/'authorization.json',{'time':now(),'config_sha256':sha(HERE/'config.json'),
        'model':str(MODEL),'model_sha256':sha(MODEL),'requires_model_sha256':MODEL_SHA,
        'unchanged_old_thresholds_are_reported_not_deleted':True,
        'no_truth_or_old_inverse_initialization':True,'local_wait_started':'2026-10-21T10:17:00+08:00',
        'local_wait_deadline':'2026-10-21T11:17:00+08:00'})
    assert sha(MODEL)==MODEL_SHA
