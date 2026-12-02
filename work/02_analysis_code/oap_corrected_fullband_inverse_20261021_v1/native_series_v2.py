"""Independent I/O recovery; exact frozen native physics, skip verified cases.

The first process EXITED after Windows denied an atomic ledger replacement.
Never hot-patch it, erase its failure, or regenerate completed native cases.
"""
import hashlib, json, time
from pathlib import Path
from common import HERE, OUT, sha
original=HERE/'native_series.py'
previous=json.loads((OUT/'native_run01/series.json').read_text(encoding='utf-8'))
assert sha(original)==previous['local_source_hashes']['native_series.py']
assert previous.get('error') and not previous['exports_pass']
verified=[]
for case in sorted((OUT/'native_run01').glob('*/case.json')):
    row=json.loads(case.read_text(encoding='utf-8'))
    for rec in (row['upstream'],row['downstream']['final']):assert sha(rec['path'])==rec['sha256']
    verified.append(row)
assert len(verified)==len(previous['cases'])==179
completed={(q['wavelength_nm'],q['polarization']) for q in verified}

def robust_state(path,value):
    path=Path(path);tmp=path.with_name(path.name+'.recovery.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    for retry in range(20):
        try:tmp.replace(path);return
        except PermissionError:
            if retry==19:raise
            time.sleep(.05)

text=original.read_text(encoding='utf-8')
needle="        for wave in waves:\n            for pol in ('x','y'):\n"
assert text.count(needle)==1
text=text.replace(needle,needle+"                if (wave,pol) in completed:continue\n")
needle="    try:\n        assert sha(MODEL)==MODEL_SHA;"
assert text.count(needle)==1
text=text.replace(needle,"    ledger['cases']=verified.copy()\n    ledger['recovery']={'prior_ledger_sha256':sha(OUT/'native_run01/series.json'),'entry_sha256':sha(Path(__file__)),'physics_source_unchanged':True,'recovered_cases':len(verified)}\n"+needle)
text=text.replace("from common import *","from common import *\nstate=robust_state")
exec(compile(text,str(original)+' [independent I/O recovery v2]','exec'),
     {**globals(),'__name__':'__main__','__file__':str(HERE/'native_series_v2.py')})
