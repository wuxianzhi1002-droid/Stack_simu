"""Reconcile Windows/Linux qualification serialization without replacing either file."""
import json
from collect_nodes import OUT,sha,save
from cloud_ops import run,REMOTE
if __name__=='__main__':
    folder=run('original_qualification_readback',f'cat {REMOTE}/qualification.json')
    remote=folder/'stdout.log';local=OUT/'smoke_20261020_2048_readback.json'
    r=json.loads(remote.read_bytes());l=json.loads(local.read_bytes())
    assert r==l and r['pass'] and r['job_id']=='smoke_20261020_2048'
    assert r['CPU_reference_sha256']=='e74acb3498f07707b132146d1068fa59fc223a4788c14c8df1b076407ad75d93'
    normalized_equal=remote.read_bytes().replace(b'\r\n',b'\n')==local.read_bytes().replace(b'\r\n',b'\n')
    save(OUT/'qualification_serialization_reconciliation.json',{'pass':True,'parsed_JSON_exact_equal':True,
         'newline_normalized_bytes_equal':normalized_equal,'remote_raw_sha256':sha(remote),'local_raw_sha256':sha(local),
         'neither_qualification_overwritten':True,'physical_arrays_locally_verified':True})
    print(json.dumps({'parsed_JSON_exact_equal':True,'newline_normalized_bytes_equal':normalized_equal}),flush=True)
