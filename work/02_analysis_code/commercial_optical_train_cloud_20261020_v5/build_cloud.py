"""Mechanical direct-cloud ports with AST equality checks and explicit immutable inputs."""
import ast,json,shutil,tarfile
from collect_nodes import HERE,ROOT,OUT,OLD,sha,save

SOURCE=ROOT/'work/02_analysis_code/commercial_optical_train_fullband_20261020_v4_scxm685'

def emit(name,text):
    target=HERE/name
    with target.open('x',encoding='utf-8',newline='\n') as f:f.write(text)
    ast.parse(text) if name.endswith('.py') else None
    return target

if __name__=='__main__':
    prior=json.loads((OLD/'deployment_02.json').read_text())
    for name in ('config.json','initial_plan.json','model.py','requirements_runtime.txt'):
        assert sha(SOURCE/name)==prior['files']['code/'+name]['sha256']
        if (HERE/name).exists():assert sha(HERE/name)==sha(SOURCE/name)
        else:shutil.copy2(SOURCE/name,HERE/name)
    runtime=(SOURCE/'gpu_runtime.py').read_text()
    oldguard="    if not os.environ.get('SLURM_JOB_ID'):raise RuntimeError('GPU numerical evaluation requires Slurm compute node')"
    newguard="    if not os.environ.get('CLOUD_RUN_ID') or Path(os.environ.get('CLOUD_PROJECT_ROOT','')).resolve()!=Path(__file__).resolve().parent.parent:raise RuntimeError('Explicit direct-cloud run context required')"
    assert runtime.count(oldguard)==1
    port=runtime.replace(oldguard,newguard)
    emit('cloud_runtime.py',port)
    assert ast.dump(ast.parse(port.replace(newguard,oldguard)))==ast.dump(ast.parse(runtime))
    for oldname,newname in (('gpu_smoke.py','cloud_smoke.py'),('gpu_finalize.py','cloud_finalize.py')):
        original=(SOURCE/oldname).read_text();ported=original.replace('from gpu_runtime import','from cloud_runtime import')
        normalized=ported.replace('from cloud_runtime import','from gpu_runtime import')
        if oldname=='gpu_finalize.py':
            oldfp="sha(code.parent/'code.sha256')";newfp="sha(code.parent/'frozen_forward_manifest/code.sha256')"
            assert ported.count(oldfp)==1
            ported=ported.replace(oldfp,newfp).replace('SLURM_JOB_ID','CLOUD_RUN_ID')
            normalized=ported.replace('from cloud_runtime import','from gpu_runtime import').replace(newfp,oldfp).replace('CLOUD_RUN_ID','SLURM_JOB_ID')
        assert ast.dump(ast.parse(normalized))==ast.dump(ast.parse(original))
        emit(newname,ported)
    # Original forward cache provenance is separate from this new cloud-entry freeze.
    save(OUT/'mechanical_port_audit.json',{'pass':True,'runtime_except_context_guard_AST_equal':True,
        'smoke_except_import_AST_equal':True,'finalize_except_import_context_fingerprint_path_AST_equal':True,
        'original_forward_fingerprint':sha(OLD/'code_02.sha256'),'science_parameters_changed':False})
    print('Cloud ports saved; mathematical AST unchanged',flush=True)
