"""Verify every collected node and seal final local code/report provenance."""
import argparse,ast,json,shutil
from pathlib import Path
import numpy as np
from common import HERE,ROOT,OUT,sha,save,now

def main(collection):
    target=OUT/'handoff_01';target.mkdir(exist_ok=False)
    readback=json.loads((OUT/'readback_02/readback.json').read_text(encoding='utf-8'));assert readback['checks_pass']
    progress=json.loads((collection/'output/progress.json').read_text(encoding='utf-8'));assert progress['stage']=='completed'
    records=[]
    for record in sorted((collection/'output/node_cache').glob('*/complete.json')):
        m=json.loads(record.read_text(encoding='utf-8'));f=record.parent/m['array_file'];assert sha(f)==m['array_sha256']
        i=m['inputs'];name=f"field_{i['wave']:.6f}"
        assert sha(OUT/'data'/(name+'.npz'))==i['field_sha256']
        assert sha(OUT/'data'/(name+'.json'))==i['metadata_sha256']
        assert sha(HERE/'config.json')==i['config_sha256']
        with np.load(f,allow_pickle=False) as z:
            assert all(np.isfinite(z[n]).all() for n in z.files)
            assert z['gram'].shape==(5,13,13) and (z['reference']>0).all() and (z['sample']>=0).all()
            assert float(z['closure'])<1e-10
        records.append({'key':record.parent.name,'array_sha256':m['array_sha256'],'inputs':i})
    assert len(records)==189
    src=target/'source_snapshot';src.mkdir();sources={}
    for p in sorted(HERE.iterdir()):
        if p.is_file() and p.suffix in ('.py','.sh','.json'):
            if p.suffix=='.py':ast.parse(p.read_text(encoding='utf-8-sig'))
            q=src/p.name;shutil.copy2(p,q);sources[p.name]=sha(q)
    docs=['wiki/04_Experiments/OAP_Corrected_Fullband_Inverse_20261021.md',
          'wiki/04_Experiments/OAP_Real_Reflection_Field_Validation_20261021.md',
          'wiki/05_CodeNotes/Analysis_Code_Function_Index.md','wiki/sources.md','wiki/log.md']
    report={'time':now(),'requested_fullband_and_inverse_completed':True,'collected_nodes':records,
            'current_local_source_hashes':sources,'document_hashes':{n:sha(ROOT/n) for n in docs},
            'native_audit_sha256':sha(OUT/'delivery_01/delivery_manifest.json'),
            'final_readback_sha256':sha(OUT/'readback_02/readback.json'),
            'original_field_sampling_pass':False,'finite_source_convergence_pass':False,
            'actual_apparatus_qualified':False,'new_periodic_monitor_created':False}
    save(target/'handoff.json',report)
    print(json.dumps({'collected_nodes':len(records),'local_sources':len(sources),'complete':True},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collection',type=Path,required=True);main(p.parse_args().collection)
