#!/usr/bin/env python3
"""Read-only integrity audit for completed A_Yp full spectrum and all 644 committed nodes."""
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
    if cont.get('status')!='complete': errors.append('continuation not complete')
    if cont.get('total_knots')!=644 or len(knots)!=644: errors.append('unexpected total/completed knot count')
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
    spectrum_summary={}
    full=case/'full_spectrum.npz'; report_path=case/'spectrum_report.json'
    if not full.is_file() or not report_path.is_file():
        errors.append('full spectrum or spectrum report missing')
    else:
        try:
            rep=json.loads(report_path.read_text(encoding='utf-8'))
            if rep.get('task_id')!=cont.get('task_id') or rep.get('version')!=cont.get('version') or rep.get('case_id')!='A_Yp': errors.append('spectrum report identity mismatch')
            if rep.get('stage')!='P3' or rep.get('status')!='complete' or rep.get('roi_count')!=5 or rep.get('output_points_per_roi')!=20001: errors.append('spectrum report completion/shape metadata mismatch')
            holdouts=rep.get('holdouts',[]); gate=float(rep.get('holdout_gate_abs_R',float('nan'))); hmax=float(rep.get('holdout_max_abs_R',float('nan')))
            if len(holdouts)!=8 or not np.isfinite(gate) or not np.isfinite(hmax) or hmax>gate: errors.append('holdout gate/count failed')
            if any(not np.isfinite(float(x.get('max_abs_R',float('nan')))) or float(x['max_abs_R'])>gate for x in holdouts): errors.append('individual holdout is nonfinite or over gate')
            if sha(full)!=cont.get('full_spectrum_sha256') or sha(full)!=rep.get('spectral_fullband_sha256'): errors.append('full spectrum SHA mismatch')
            if sha(report_path)!=cont.get('spectrum_report_sha256'): errors.append('spectrum report SHA mismatch')
            with np.load(full,allow_pickle=False) as z:
                expected=('wavelength_nm','spectra','sample_detector','reference_detector','sample_raw','reference_raw','internal_wavelength_nm','holdout_max_abs_R','holdout_wavelength_nm')
                if any(k not in z.files for k in expected): errors.append('full spectrum NPZ missing required arrays')
                axis=z['wavelength_nm']; sp=z['spectra']; sample=z['sample_detector']; ref=z['reference_detector']; raws=z['sample_raw']; rawr=z['reference_raw']; wi=z['internal_wavelength_nm']
                if axis.shape!=(20001,) or sp.shape!=(5,20001) or sample.shape!=(5,20001) or ref.shape!=(5,20001): errors.append('full spectrum dimensions mismatch')
                if raws.shape!=(5,rep.get('internal_points')) or rawr.shape!=raws.shape or wi.shape!=(rep.get('internal_points'),): errors.append('internal spectrum dimensions mismatch')
                if not all(np.isfinite(x).all() for x in (axis,sp,sample,ref,raws,rawr,wi)): errors.append('nonfinite full spectrum array')
                if axis.shape==(20001,) and (abs(float(axis[0])-200.)>1e-9 or abs(float(axis[-1])-600.)>1e-9 or np.any(np.diff(axis)<=0)): errors.append('output wavelength axis mismatch')
                ratio_error=float(np.max(np.abs(sp-sample/ref))) if sp.shape==sample.shape==ref.shape else float('inf')
                if ratio_error>1e-12: errors.append('ratio does not equal separately processed sample/reference')
            spectrum_summary={'report_status':rep.get('status'),'spectrum_shape':[5,20001],'range_nm':[200.,600.],'internal_points':rep.get('internal_points'),'holdout_count':len(holdouts),'holdout_max_abs_R':hmax,'holdout_gate_abs_R':gate,'ratio_closure_max_abs':ratio_error,'spectrum_sha256':sha(full),'report_sha256':sha(report_path)}
        except Exception as exc:
            errors.append(f'full spectrum audit error: {type(exc).__name__}: {exc}')
    if list(nodes.glob('*.partial*')): errors.append('partial node files found')
    found_npz=list(nodes.glob('*.npz')); found_json=list(nodes.glob('*.json'))
    if len(found_npz)!=len(knots) or len(found_json)!=len(knots): errors.append('extra or missing node files outside continuation')
    report={'audit':'A_Yp block_36 full spectrum and node integrity','passed':not errors,'task_id':cont.get('task_id'),'package_version':cont.get('version'),'case_id':cont.get('case_id'),'continuation_status':cont.get('status'),'expected_knots':cont.get('total_knots'),'completed_knots':len(knots),'verified_nodes':len(verified),'wavelength_range_nm':[min(knots),max(knots)] if knots else None,'continuation_sha256':sha(case/'continuation.json'),'errors':errors,'verified_node_records':verified,'spectrum_summary':spectrum_summary}
    a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='verified_node_records'},indent=2))
    if errors: raise SystemExit(1)
if __name__=='__main__': main()
