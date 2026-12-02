"""Read every immutable node and validate provenance, array schema and power closure."""
import json
import numpy as np
from collect_nodes import OUT, OLD, ROOT, sha, save

if __name__ == '__main__':
    allow = json.loads((OUT/'handoff_allowlist.json').read_text())
    root = OUT/'immutable_nodes_1718321_v2'
    ledger = json.loads((root/'output/continuation_1718321.json').read_text())
    assert len(ledger['finished']) == 189 and not ledger['failed'] and ledger['all_requested_finished']
    assert not ledger['full_spectrum_generated']
    assert sha(root/'code.sha256') == allow['source_forward_fingerprint']
    inputs = root/'data/inputs_initial_01.json'
    assert sha(inputs) == allow['source_inputs_manifest_sha256'] == ledger['input_sha256']
    records = json.loads(inputs.read_text())['records']
    assert len(records) == 93
    for row in records:
        assert sha(root/'data'/row['metadata']) == row['metadata_sha256']
    old = json.loads((OLD/'deployment_02.json').read_text())['files']
    for name in ('instrument.npz', 'instrument.json'):
        assert sha(root/'data'/name) == old['data/smoke/'+name]['sha256']
    results = {}
    for key, exact in allow['expected_nodes'].items():
        folder = root/'output/node_cache'/key
        meta = json.loads((folder/'complete.json').read_text())
        assert meta['inputs'] == exact and str(meta['job_id']) == '1718321'
        assert meta['array_file'] == 'node_job_1718321.npz'
        path = folder/meta['array_file']
        assert sha(path) == meta['array_sha256']
        with np.load(path, allow_pickle=False) as data:
            assert set(data.files) == {'gram','reference','sample','ratio','phi','closure'}
            for name in data.files:
                a=data[name]; shape=(5,13,13) if name=='gram' else (5,) if name in ('reference','sample','ratio') else ()
                assert a.shape == shape and a.dtype == ('complex128' if name=='gram' else 'float64'), (key,name,a.shape,a.dtype)
                assert np.isfinite(a).all()
            assert np.all(data['reference']>0) and np.all(data['sample']>=0)
            ratio=float(np.max(abs(data['sample']/data['reference']-data['ratio'])))
            v=np.exp(1j*np.arange(13)*data['phi'])
            restored=np.einsum('i,rij,j->r',v,data['gram'],v.conj()).real
            closure=float(np.max(abs(restored-data['sample'])/data['reference']))
            assert ratio<1e-10 and closure<1e-10 and float(data['closure'])<1e-10
        results[key]={'sha256':sha(path),'ratio_closure':ratio,'Gram_rephase_closure':closure}
    report={'pass':True,'nodes':len(results),'metadata':len(records),'checks':results,
            'job_terminal_confirmed':False,'old_job_modified':False,'full_spectrum_generated':False,
            'finite_source_convergence_pass':False,'forward_fingerprint':allow['source_forward_fingerprint']}
    save(OUT/'nodes_readback.json',report)
    print(json.dumps({k:v for k,v in report.items() if k!='checks'}),flush=True)
