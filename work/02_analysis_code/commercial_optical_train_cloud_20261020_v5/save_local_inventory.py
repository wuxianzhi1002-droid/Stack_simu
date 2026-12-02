"""Persist actual local source versions and static checks, not a scientific pass."""
import ast,json
from collect_nodes import HERE,OUT,ROOT,sha,save
if __name__=='__main__':
    files={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(HERE.iterdir()) if p.is_file()}
    for name in files:
        if name.endswith('.py'):ast.parse((HERE/name).read_text(encoding='utf-8-sig'))
    index=(ROOT/'wiki/05_CodeNotes/Analysis_Code_Function_Index.md').read_text(encoding='utf-8-sig')
    section=index.split('## 2026-10-20 商用全谱直连云主机 v5',1)[1].split('## 2026-10-20 原阶段2',1)[0]
    missing=[name for name in files if name not in section]
    assert not missing,missing
    save(OUT/'local_source_inventory_20261020_2048.json',{'files':files,'Python_AST_pass':True,
         'per_file_analysis_index_present':True,'physical_GPU_qualification_not_implied':True,
         'queue_workflow':'20261020_2048','local_wait_origin_UTC':'2026-10-20T12:32:00+00:00',
         'local_wait_deadline_UTC':'2026-10-20T13:32:00+00:00'})
    print(json.dumps({'files':len(files),'Python_AST_pass':True,'index_complete':True}),flush=True)
