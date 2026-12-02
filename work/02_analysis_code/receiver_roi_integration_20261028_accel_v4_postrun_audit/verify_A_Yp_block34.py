#!/usr/bin/env python3
"""Read-only integrity audit for recovered A_Yp block_34 nodes."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--case-dir',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(); case=a.case_dir.resolve(); cont=json.loads((case/'continuation.json').read_text(encoding='utf-8'))
    knots=[float(x) for x in cont.get('completed_knots_nm',[])]; errors=[]; verified=[]
    if cont.get('task_id')!='TASK_RECEIVER_ROI_INTEGRATION_20261027_01': errors.append('task id mismatch')
    if cont.get('case_id')!='A_Yp': errors.append('case id mismatch')
    if cont.get('version')!='v4r18_accel_v4': errors.append('package version mismatch')
    if cont.get('status')!='paused_soft_budget': errors.append('unexpected continuation status')
    if cont.get('total_knots')!=644 or len(knots)!=284: errors.append('unexpected total/completed knot count')
    if len(set(knots))!=len(knots): errors.append('duplicate continuation wavelength')
    nodes=case/'nodes'
    for w in knots:
        stem=f'node_{w:09.3f}'; npz=nodes/(stem+'.npz'); meta_path=nodes/(stem+'.json')
        if not npz.is_file() or not meta_path.is_file(): errors.append(f'missing node pair {w:.3f}'); continue
        digest=sha(npz); m=json.loads(meta_path.read_text(encoding='utf-8'))
        if m.get('task_id')!=cont.get('task_id') or m.get('case_id')!='A_Yp' or float(m.get('wavelength_nm',float('nan')))!=w: errors.append(f'node identity mismatch {w:.3f}')
        if m.get('signature')!=cont.get('signature') or m.get('array_sha256')!=digest: errors.append(f'node signature/SHA mismatch {w:.3f}')
        try:
            with np.load(npz,allow_pickle=False) as z:
                g=z['gram']; r=z['reference']; phi=np.asarray(z['base_phi']); nw=np.asarray(z['wavelength_nm'])
                if g.shape!=(5,13,13) or g.dtype!=np.complex128: errors.append(f'Gram shape/type mismatch {w:.3f}')
                if r.shape!=(5,) or r.dtype!=np.float64: errors.append(f'reference shape/type mismatch {w:.3f}')
                if phi.shape!=() or nw.shape!=() or float(nw)!=w: errors.append(f'scalar shape/wavelength mismatch {w:.3f}')
                if not np.isfinite(g).all() or not np.isfinite(r).all() or not np.isfinite(phi).all() or not np.isfinite(nw).all(): errors.append(f'nonfinite array {w:.3f}')
        except Exception as e: errors.append(f'NPZ read failure {w:.3f}: {type(e).__name__}: {e}')
        verified.append({'wavelength_nm':w,'npz_sha256':digest,'json_sha256':sha(meta_path)})
    if list(nodes.glob('*.partial*')): errors.append('partial node files found')
    found_npz=list(nodes.glob('*.npz')); found_json=list(nodes.glob('*.json'))
    if len(found_npz)!=len(knots) or len(found_json)!=len(knots): errors.append('extra or missing node files outside continuation')
    report={'audit':'A_Yp block_34 recovered node integrity','passed':not errors,'task_id':cont.get('task_id'),'package_version':cont.get('version'),'case_id':cont.get('case_id'),'continuation_status':cont.get('status'),'expected_knots':cont.get('total_knots'),'completed_knots':len(knots),'verified_nodes':len(verified),'wavelength_range_nm':[min(knots),max(knots)] if knots else None,'continuation_sha256':sha(case/'continuation.json'),'errors':errors,'verified_node_records':verified}
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='verified_node_records'},indent=2))
    if errors: raise SystemExit(1)
if __name__=='__main__': main()
