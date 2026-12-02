#!/usr/bin/env python3
"""Read-only audit of completed A_D47 spectrum and all committed nodes from block 30."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--case',type=Path,required=True,help='recovered_spectrum_A_D47 directory')
    ap.add_argument('--imported-case',type=Path,required=True)
    ap.add_argument('--index',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    cont=read(a.case/'continuation.json'); rep=read(a.case/'spectrum_report.json'); idx=read(a.index); old=read(a.imported_case/'continuation.json')
    waves=[float(x) for x in cont.get('completed_knots_nm',[])]; imported=idx.get('cases',{}).get('A_D47',{})
    errors=[]; counts={'generated':0,'imported':0}; verified=[]
    if cont.get('status')!='complete' or cont.get('total_knots')!=644 or len(waves)!=644: errors.append('continuation not complete at expected 644 knots')
    if len(set(waves))!=644 or min(waves)!=199.0 or max(waves)!=600.875: errors.append('continuation wavelength grid malformed')
    if idx.get('new_package_version')!=cont.get('version') or idx.get('selection_sha256')!=cont.get('selection_sha256'): errors.append('index/continuation package or selection identity mismatch')
    if idx.get('source_continuations',{}).get('A_D47',{}).get('sha256')!=sha(a.imported_case/'continuation.json'): errors.append('imported source continuation SHA mismatch')
    for w in waves:
        stem=f'node_{w:09.3f}';newnpz=a.case/'nodes'/f'{stem}.npz';newmeta=newnpz.with_suffix('.json');kind='generated';entry=None
        if not newnpz.is_file() and not newmeta.is_file():
            entry=imported.get(f'{w:.3f}')
            if not entry: errors.append(f'node absent from generated and imported caches {w:.3f}'); continue
            npz=a.imported_case/'nodes'/f'{stem}.npz';mp=npz.with_suffix('.json');kind='imported'
        else: npz,mp=newnpz,newmeta
        if not npz.is_file() or not mp.is_file(): errors.append(f'NPZ/JSON pair incomplete {w:.3f}');continue
        meta=read(mp);digest=sha(npz)
        if meta.get('case_id')!='A_D47' or float(meta.get('wavelength_nm',float('nan')))!=w: errors.append(f'case/wavelength mismatch {w:.3f}')
        if meta.get('array_sha256')!=digest: errors.append(f'node array SHA mismatch {w:.3f}')
        if kind=='generated' and meta.get('signature')!=cont.get('signature'): errors.append(f'new signature mismatch {w:.3f}')
        if kind=='imported' and (meta.get('signature')!=old.get('signature') or entry.get('source_npz_sha256')!=digest): errors.append(f'imported-source signature/hash mismatch {w:.3f}')
        try:
            with np.load(npz,allow_pickle=False) as z:
                g=z['gram'];r=z['reference'];phi=np.asarray(z['base_phi']);nw=np.asarray(z['wavelength_nm'])
                if g.shape!=(5,13,13) or g.dtype!=np.complex128: errors.append(f'Gram shape/dtype {w:.3f}')
                if r.shape!=(5,) or r.dtype!=np.float64: errors.append(f'reference shape/dtype {w:.3f}')
                if phi.shape!=() or nw.shape!=() or float(nw)!=w: errors.append(f'phase/wavelength scalar {w:.3f}')
                if not np.isfinite(g).all() or not np.isfinite(r).all() or not np.isfinite(phi).all() or not np.isfinite(nw).all(): errors.append(f'nonfinite arrays {w:.3f}')
        except Exception as exc: errors.append(f'NPZ read error {w:.3f}: {type(exc).__name__}: {exc}')
        counts[kind]+=1;verified.append(w)
    full=a.case/'full_spectrum.npz';reportpath=a.case/'spectrum_report.json'
    if not full.is_file() or not reportpath.is_file(): errors.append('full spectrum or spectrum report missing')
    else:
        if sha(full)!=cont.get('full_spectrum_sha256') or sha(full)!=rep.get('spectral_fullband_sha256'): errors.append('full spectrum SHA mismatch')
        if sha(reportpath)!=cont.get('spectrum_report_sha256'): errors.append('spectrum report SHA mismatch')
        if rep.get('status')!='complete' or rep.get('case_id')!='A_D47' or rep.get('roi_count')!=5 or rep.get('output_points_per_roi')!=20001: errors.append('spectrum report completion/shape metadata mismatch')
        if len(rep.get('holdouts',[]))!=8 or rep.get('holdout_max_abs_R',float('inf'))>rep.get('holdout_gate_abs_R',0): errors.append('holdout gate not passed')
        try:
            with np.load(full,allow_pickle=False) as z:
                for key in ('wavelength_nm','spectra','sample_detector','reference_detector','sample_raw','reference_raw','internal_wavelength_nm','holdout_max_abs_R','holdout_wavelength_nm'):
                    if key not in z.files: errors.append(f'full NPZ missing {key}')
                axis=z['wavelength_nm'];sp=z['spectra'];sample=z['sample_detector'];ref=z['reference_detector'];raws=z['sample_raw'];rawr=z['reference_raw'];wi=z['internal_wavelength_nm']
                if axis.shape!=(20001,) or sp.shape!=(5,20001) or sample.shape!=(5,20001) or ref.shape!=(5,20001): errors.append('full spectrum dimensions mismatch')
                if not np.isfinite(axis).all() or not np.isfinite(sp).all() or not np.isfinite(sample).all() or not np.isfinite(ref).all() or not np.isfinite(raws).all() or not np.isfinite(rawr).all() or not np.isfinite(wi).all(): errors.append('nonfinite spectrum data')
                if abs(float(axis[0])-200.)>1e-9 or abs(float(axis[-1])-600.)>1e-9: errors.append('output wavelength endpoints mismatch')
                if float(np.max(np.abs(sp - sample/ref)))>1e-12: errors.append('ratio does not equal separately processed sample/reference')
        except Exception as exc: errors.append(f'full NPZ read error: {type(exc).__name__}: {exc}')
    for d in (a.case/'nodes',a.imported_case/'nodes'):
        if list(d.glob('*.partial*')): errors.append(f'partial node artifact under {d}')
    result={'audit':'complete A_D47 full-spectrum and nodes','passed':not errors,'task_id':cont.get('task_id'),'version':cont.get('version'),'case_id':'A_D47','continuation_status':cont.get('status'),'nodes_expected':644,'nodes_verified':len(verified),'node_sources':counts,'wavelength_nodes_nm':[min(waves),max(waves)] if waves else None,'continuation_sha256':sha(a.case/'continuation.json'),'full_spectrum_sha256':sha(full) if full.is_file() else None,'spectrum_report_sha256':sha(reportpath) if reportpath.is_file() else None,'holdout_max_abs_R':rep.get('holdout_max_abs_R'),'holdout_gate_abs_R':rep.get('holdout_gate_abs_R'),'full_spectrum_shape':[5,20001],'output_range_nm':[200.,600.],'errors':errors,'verified_wavelengths_nm':verified}
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='verified_wavelengths_nm'},indent=2))
    if errors: raise SystemExit(1)
if __name__=='__main__':main()
