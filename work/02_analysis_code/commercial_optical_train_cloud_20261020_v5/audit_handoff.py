"""Final source/index/immutable-bundle/readback handoff checks; no optical evaluation."""
import ast,json
from collect_nodes import HERE,OUT,ROOT,sha,save
if __name__=='__main__':
    records={p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(HERE.iterdir()) if p.is_file()}
    for name in records:
        if name.endswith('.py'):ast.parse((HERE/name).read_text(encoding='utf-8-sig'))
    section=(ROOT/'wiki/05_CodeNotes/Analysis_Code_Function_Index.md').read_text(encoding='utf-8-sig').split('## 2026-10-20 商用全谱直连云主机 v5',1)[1].split('## 2026-10-20 原阶段2',1)[0]
    assert all(name in section for name in records)
    assert sha(OUT/'deployment_cloud_v5_01.tar')=='a7183050fe29622c035630caceaff331eba8482f7c1d256e36de6915042dac31'
    smoke=json.loads((OUT/'smoke_20261020_2048_readback.json').read_text());assert smoke['pass']
    full=json.loads((OUT/'fullband_20261020_2158_utf8_readback.json').read_text())
    assert full['array_readback_pass'] and full['nominal_spectral_holdout_pass'] and not full['finite_source_convergence_pass']
    assert json.loads((OUT/'qualification_serialization_reconciliation.json').read_text())['parsed_JSON_exact_equal']
    save(OUT/'handoff_inventory_20261020_2200.json',{'source_files':records,'Python_AST_pass':True,
          'index_complete':True,'original_bundle_unchanged':True,'smoke_array_readback_pass':True,
          'fullband_array_readback_pass':True,'finite_source_convergence_pass':False,
          'actual_apparatus_qualified':False,'no_CPU_optical_forward_fallback':True})
    print(json.dumps({'source_files':len(records),'static_and_array_checks_pass':True,'finite_source_convergence_pass':False}),flush=True)
