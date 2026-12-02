"""Freeze the updated public defaults and verify the before-snapshot is intact."""
import hashlib,json,zipfile
from pathlib import Path
from connection_probe import OUT,ROOT
if __name__=='__main__':
    skill=Path('C:/Users/wuxianzhi/.codex/skills/paratera-gpu-simulation')
    before=json.loads((OUT/'policy_before_new_default.json').read_text())
    with zipfile.ZipFile(OUT/'policy_before_new_default.zip') as z:
        for path,item in before.items():
            if hashlib.sha256(z.read(item['zip_member'])).hexdigest()!=item['sha256']:raise ValueError('Old policy snapshot changed')
    paths=[Path(p) for p in before]+[skill/'scripts/partition_policy_scvk030.py']
    manifest={}
    with zipfile.ZipFile(OUT/'policy_after_new_default.zip','x',zipfile.ZIP_DEFLATED) as z:
        for i,p in enumerate(paths):
            b=p.read_bytes();name=f'{i:02d}_{p.name}';z.writestr(name,b)
            manifest[str(p)]={'sha256':hashlib.sha256(b).hexdigest(),'zip_member':name}
    with (OUT/'policy_after_new_default.json').open('x',encoding='utf-8') as f:
        json.dump({'files':manifest,'old_snapshot_intact':True,'current_default':'Paratera-scvk030/gpu','tests':'current_policy_tests.json'},f,indent=2)
    print('Updated policy snapshot:',len(manifest),'files; prior snapshot intact')
