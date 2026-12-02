"""Exact resume after v3 bookkeeping-variable collision, no optical changes.

Index confirmed receipts once; verify every immutable file once. Keep both
failed processes and recognize the already committed 594 nm field by hash.
"""
import json,time
from pathlib import Path
from common import HERE,OUT,sha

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
        upload_index={}
        for parent in ('pack_run01','pack_resume02'):
            for proof_path in (OUT/parent).glob('upload_*.json'):
                u=json.loads(proof_path.read_text(encoding='utf-8'))
                files=u['files'];npz_name=next(k for k in files if k.endswith('.npz'))
                meta_name=npz_name[:-4]+'.json'
                key=(npz_name,files[npz_name],files[meta_name])
                upload_index.setdefault(key,[]).append(str(proof_path))
        for meta in sorted(data.glob('field_*.json')):
            md=json.loads(meta.read_text(encoding='utf-8'));npz=data/md['file'];nh=sha(npz);mh=sha(meta)
            assert nh==md['sha256'] and md['native_source_config_sha256']==sha(HERE/'config.json')
            row={'wavelength_nm':md['wavelength_nm'],'file':npz.name,'metadata':meta.name,'sha256':nh,'metadata_sha256':mh}
            prior=upload_index.get((npz.name,nh,mh),[])
            assert len(prior)==1,('Reconcile upload before recovery',str(npz),prior)
            save(folder/f'prior_upload_{len(records):03}.json',{'receipt':prior[0],'verified_unchanged':True})
            records.append(row);done.add(md['wavelength_nm'])
        while True:"""
assert text.count(needle)==1;text=text.replace(needle,extra)
exec(compile(text,str(source)+' [receipt-safe bookkeeping recovery v4]','exec'),
     {**globals(),'__name__':'__main__','__file__':str(HERE/'pack_watch_v4.py')})
