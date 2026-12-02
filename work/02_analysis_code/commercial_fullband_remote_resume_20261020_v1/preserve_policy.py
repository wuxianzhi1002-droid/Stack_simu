"""Preserve explicitly selected public policy/code files before default update."""
import hashlib,json,zipfile
from pathlib import Path
from connection_probe import OUT,ROOT
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    skill=Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation')
    paths=[ROOT/'AGENTS.md']+[skill/p for p in ('SKILL.md','references/paratera-operations.md','templates/gpu_remote_config.toml','templates/slurm_job.sh','examples/commands.md','scripts/gpu_sim.py','scripts/partition_policy.py')]
    manifest={}
    with zipfile.ZipFile(OUT/'policy_before_new_default.zip','x',zipfile.ZIP_DEFLATED) as z:
        for i,p in enumerate(paths):
            b=p.read_bytes();name=f'{i:02d}_{p.name}';z.writestr(name,b)
            manifest[str(p)]={'sha256':hashlib.sha256(b).hexdigest(),'zip_member':name}
    (OUT/'policy_before_new_default.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('Saved',len(manifest),'public policy files; no credentials copied')
