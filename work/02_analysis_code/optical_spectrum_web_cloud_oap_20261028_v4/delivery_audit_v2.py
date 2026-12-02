"""Readback-only repair: loop path names must not overwrite output record name."""
import shutil
from settings import *
source=HERE/'delivery_tools.py'
record=OUT/'audit_name_collision_02';record.mkdir()
shutil.copy2(source,record/source.name)
save(record/'failure_record.json',{'time':now(),'failed_command':'delivery_tools.py audit --name delivery_audit_02.json',
    'failure':'AssertionError at Path(name).name==name: completed output loop reused name; numerical checks had not failed',
    'source_sha256':sha(source),'physics_recomputed':False,'original_code_preserved':True})
text=source.read_text(encoding='utf-8')
changes={"def audit(name='delivery_audit_01.json'):":"def audit(audit_name='delivery_audit_01.json'):",
         "assert Path(name).name==name and name.endswith('.json')":"assert Path(audit_name).name==audit_name and audit_name.endswith('.json')",
         "save(OUT/name,report)":"save(OUT/audit_name,report)"}
for old,new in changes.items():
    assert text.count(old)==1,old
    text=text.replace(old,new)
exec(compile(text,str(source)+' [output-name-only repair]','exec'),{'__name__':'__main__','__file__':str(source)})
