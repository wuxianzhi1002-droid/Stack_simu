"""Resume immutable mapping/upload after producer ledger I/O failure.

Read BOTH exact native folders, skip already committed uploads by hash receipt.
Do not alter physics, original error ledgers, or running cloud code.
"""
import json, time
from pathlib import Path
from common import HERE, OUT, sha
from native_zbf_reader import read_zbf

def robust_state(path,value):
    path=Path(path);tmp=path.with_name(path.name+'.recovery.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    for retry in range(20):
        try:tmp.replace(path);return
        except PermissionError:
            if retry==19:raise
            time.sleep(.05)

source=HERE/'pack_watch.py';text=source.read_text(encoding='utf-8')
text=text.replace('from common import *','from common import *\nstate=robust_state')
text=text.replace("for p in native.glob('*/case.json'):","for p in list((OUT/'native_run01').glob('*/case.json'))+list(native.glob('*/case.json')):")
needle="    try:\n        while True:"
extra="""    try:
        for meta in sorted(data.glob('field_*.json')):
            md=json.loads(meta.read_text(encoding='utf-8'));npz=data/md['file']
            assert sha(npz)==md['sha256'] and md['native_source_config_sha256']==sha(HERE/'config.json')
            row={'wavelength_nm':md['wavelength_nm'],'file':npz.name,'metadata':meta.name,'sha256':sha(npz),'metadata_sha256':sha(meta)}
            prior=[]
            for receipt in (OUT/'pack_run01').glob('upload_*.json'):
                u=json.loads(receipt.read_text(encoding='utf-8'))
                if u['files'].get(npz.name)==sha(npz) and u['files'].get(meta.name)==sha(meta):prior.append(str(receipt))
            assert len(prior)==1,('Reconcile upload before recovery',npz,prior)
            save(folder/f'prior_upload_{len(records):03}.json',{'receipt':prior[0],'verified_unchanged':True})
            records.append(row);done.add(md['wavelength_nm'])
        while True:"""
assert text.count(needle)==1;text=text.replace(needle,extra)
exec(compile(text,str(source)+' [independent ledger recovery v3]','exec'),
     {**globals(),'__name__':'__main__','__file__':str(HERE/'pack_watch_v3.py')})
