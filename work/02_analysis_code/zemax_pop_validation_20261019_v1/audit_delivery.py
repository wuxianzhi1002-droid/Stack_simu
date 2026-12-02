"""Final source/evidence audit; no Zemax connection and no optical simulation."""
from pathlib import Path
import ast, hashlib, json, sys


def main():
    code=Path(__file__).resolve().parent
    root=code.parents[2]
    results=root/'work/04_results_and_datasets/zemax_pop_validation_20261019_v1'
    target=results/'final_audit.json'
    if target.exists(): raise FileExistsError(target)
    def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
    def read(p): return json.loads((results/p).read_text(encoding='utf-8'))
    sources={}
    for p in sorted(code.iterdir()):
        if p.suffix not in ('.py','.ps1','.json'): continue
        if p.suffix=='.py': ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
        sources[p.name]=sha(p)
    checks={}
    for folder in ('delivery_01','replay_20261019_01_delivery'):
        d=read(Path(folder)/'delivery_manifest.json')
        checks[folder+'_pass']=d['status']=='AIR_INTERFACE_CONTROL_PASS' and not d['real_source_or_full_system_qualified']
        checks[folder+'_snapshots_match']=all(sources[n]==h and sha(results/folder/'source_snapshot'/n)==h for n,h in d['source_hashes'].items())
        checks[folder+'_all_controls']=len(d['controls'])==6 and all(c['pass_control'] and not c['absolute_piston_registered'] for c in d['controls'])
    comparison=read('replay_comparison.json')
    checks['repeat_18_zbf_exact']=len(comparison['files'])==18 and comparison['all_binary_files_exact'] and comparison['all_complex_arrays_exact']
    checks['comparison_source_unchanged']=comparison['script_sha256']==sources['compare_replay.py']
    checks['replay_empty_stderr']=all((results/('replay_20261019_01_'+n+'.stderr.txt')).stat().st_size==0 for n in ('pop','verify','delivery'))
    evidence={str(p.relative_to(results)):sha(p) for p in results.rglob('*') if p.is_file() and p.suffix.lower() in ('.json','.txt','.zbf','.npz','.cfg','.zmx')}
    report=dict(pass_audit=all(checks.values()),checks=checks,source_hashes=sources,evidence_sha256=evidence,
                scope='Local interface control and repeatability only; no real-source/cavity/GPU qualification')
    target.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(dict(pass_audit=report['pass_audit'],sources=len(sources),evidence_files=len(evidence))))
    return 0 if report['pass_audit'] else 1


if __name__=='__main__': sys.exit(main())
