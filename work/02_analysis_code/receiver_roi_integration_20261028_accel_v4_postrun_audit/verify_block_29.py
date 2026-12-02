#!/usr/bin/env python3
"""Read-only integrity audit for receiver accelerator block 29 spectrum nodes."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--new-case',type=Path,required=True)
    ap.add_argument('--imported-case',type=Path,required=True)
    ap.add_argument('--index',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    cont=read(a.new_case/'continuation.json')
    index=read(a.index)
    source=read(a.imported_case/'continuation.json')
    imported=index['cases'].get('A_D47',{})
    completed=[float(x) for x in cont['completed_knots_nm']]
    errors=[]; used={'new':0,'imported':0}; verified=[]
    if cont.get('status')!='paused_soft_budget': errors.append('unexpected new continuation status')
    if cont.get('total_knots')!=644 or len(completed)!=385: errors.append('unexpected total/completed knot count')
    if index.get('source_continuations',{}).get('A_D47',{}).get('sha256')!=sha(a.imported_case/'continuation.json'):
        errors.append('imported source continuation SHA differs from index')
    if len(set(completed))!=len(completed): errors.append('duplicate wavelength in continuation')
    for w in completed:
        name=f'node_{w:09.3f}'
        npz=a.new_case/'nodes'/f'{name}.npz'; meta_path=npz.with_suffix('.json')
        kind='new'
        if not npz.is_file() and not meta_path.is_file():
            entry=imported.get(f'{w:.3f}')
            if not entry: errors.append(f'missing node in new and imported caches: {w:.3f}'); continue
            npz=a.imported_case/'nodes'/f'{name}.npz'; meta_path=npz.with_suffix('.json'); kind='imported'
        if not npz.is_file() or not meta_path.is_file(): errors.append(f'incomplete node pair: {w:.3f}'); continue
        m=read(meta_path); digest=sha(npz)
        if m.get('case_id')!='A_D47' or float(m.get('wavelength_nm',float('nan')))!=w: errors.append(f'node identity mismatch: {w:.3f}')
        if m.get('array_sha256')!=digest: errors.append(f'NPZ SHA mismatch in metadata: {w:.3f}')
        if kind=='new':
            if m.get('signature')!=cont.get('signature'): errors.append(f'new node continuation signature mismatch: {w:.3f}')
        else:
            if m.get('signature')!=source.get('signature') or entry.get('source_npz_sha256')!=digest: errors.append(f'imported node source identity mismatch: {w:.3f}')
        try:
            with np.load(npz,allow_pickle=False) as z:
                g=z['gram']; r=z['reference']; phi=np.asarray(z['base_phi']); nw=np.asarray(z['wavelength_nm'])
                if g.shape!=(5,13,13) or g.dtype!=np.complex128: errors.append(f'gram type/shape mismatch: {w:.3f}')
                if r.shape!=(5,) or r.dtype!=np.float64: errors.append(f'reference type/shape mismatch: {w:.3f}')
                if phi.shape!=() or nw.shape!=() or float(nw)!=w: errors.append(f'scalar wavelength/phase mismatch: {w:.3f}')
                if not np.isfinite(g).all() or not np.isfinite(r).all() or not np.isfinite(phi).all() or not np.isfinite(nw).all(): errors.append(f'nonfinite node array: {w:.3f}')
        except Exception as exc:
            errors.append(f'NPZ read failed {w:.3f}: {type(exc).__name__}: {exc}')
        used[kind]+=1; verified.append({'wavelength_nm':w,'kind':kind,'npz_sha256':digest,'json_sha256':sha(meta_path)})
    for directory in (a.new_case/'nodes',a.imported_case/'nodes'):
        if list(directory.glob('*.partial*')): errors.append(f'partial files found under {directory}')
    report={'audit':'receiver block_29 node integrity','passed':not errors,'task_id':cont.get('task_id'),'package_version':cont.get('version'),'case_id':'A_D47','continuation_status':cont.get('status'),'total_knots':cont.get('total_knots'),'completed_knots':len(completed),'verified_nodes':len(verified),'node_sources':used,'wavelength_range_nm':[min(completed),max(completed)] if completed else None,'continuation_sha256':sha(a.new_case/'continuation.json'),'cache_import_index_sha256':sha(a.index),'errors':errors,'verified_node_records':verified}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='verified_node_records'},indent=2))
    if errors: raise SystemExit(1)
if __name__=='__main__': main()
