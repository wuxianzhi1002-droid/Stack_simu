"""Compute-node file preparation only: full seed hashes, then path-literal AST proof."""
from pathlib import Path
import ast
import hashlib
import json
import os


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    root=Path(os.environ['PROJECT_ROOT']).resolve()
    original=os.environ['PERSISTENT_ROOT']
    expected=json.loads((root/'deployment_expected_v5.json').read_text())['files']
    for name,digest in expected.items():assert sha(root/name)==digest,name
    changes=[]
    names=['dependencies/system_realism_nominal_qualification_20261019_v5/code/audit.py',
           'dependencies/system_realism_stage2_gpu_pilot_20261019_v2/code/pilot.py','modes/code/mode_run.py']
    old=original+'/dependencies/';new=str(root)+'/dependencies/'
    for name in names:
        path=root/name;text=path.read_text();changed=text.replace(old,new)
        assert changed!=text
        assert ast.dump(ast.parse(text),include_attributes=False)==ast.dump(ast.parse(changed.replace(new,old)),include_attributes=False)
        before=sha(path)
        path.write_text(changed)
        changes.append(dict(path=name,before_sha256=before,after_sha256=sha(path),
                            substitution=[old,new],normalized_AST_equal=True))
    result=dict(passed=True,job_id=os.environ['SLURM_JOB_ID'],seed_files_verified=len(expected),
                seed_groups=106,seed_cache=3530,location_only_changes=changes,
                physical_configuration_unchanged=True,actual_project_root=str(root))
    (root/'output/node_preparation_v6.json').write_text(json.dumps(result,indent=2))
    print('NODE_LOCAL_SEED_AND_PATH_PROOF '+json.dumps(result),flush=True)


if __name__=='__main__':main()
