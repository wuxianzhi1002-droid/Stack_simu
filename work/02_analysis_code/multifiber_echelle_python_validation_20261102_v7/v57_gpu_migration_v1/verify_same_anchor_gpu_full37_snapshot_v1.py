from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest().upper()

def main():
    ap=argparse.ArgumentParser(description='Verify isolated f5/400nm/m56 GPU p401 full37 snapshot against remote audit manifest and checkpoint.')
    ap.add_argument('--gpu-dir',type=Path,required=True)
    ap.add_argument('--audit-manifest',type=Path,required=True)
    ap.add_argument('--cpu-node19',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); d=a.gpu_dir; am=json.loads(a.audit_manifest.read_text(encoding='utf-8'))
    cp=json.loads((d/'checkpoint.json').read_text(encoding='utf-8')); res=json.loads((d/'result.json').read_text(encoding='utf-8'))
    nodes=list(range(1,38))
    if cp['completed_nodes']!=nodes or res['completed_nodes']!=nodes or res['n_completed']!=res['total_nodes'] or res['total_nodes']!=37: raise ValueError('37/37 completion gate failed')
    if am['completed_nodes']!=nodes or am['npz_count']!=37: raise ValueError('remote audit manifest node gate failed')
    meta=cp['metadata']
    if meta!=res['metadata']: raise ValueError('checkpoint/result metadata mismatch')
    expected={'runner_sha256':meta['input_sha256']['runner'],'source_node_table_sha256':meta['input_sha256']['source_node_table'],'wavefront_model_sha256':meta['input_sha256']['wavefront_model'],'zmx_sha256':meta['input_sha256']['v57_zmx'],'operator_manifest_sha256':meta['operator_manifest_sha256']}
    for k,v in expected.items():
        if am[k]!=v: raise ValueError(f'input hash binding mismatch: {k}')
    rows={int(x['node']):x for x in cp['node_results']}
    if sorted(rows)!=nodes: raise ValueError('checkpoint row IDs not 1..37')
    node_hashes=[]; pix=[]; prof=[]; weights=[]
    for entry in am['nodes']:
        n=int(entry['node']); f=d/entry['path']
        if not f.is_file() or sha(f)!=entry['sha256'].upper(): raise ValueError(f'NPZ hash mismatch: {f.name}')
        with np.load(f,allow_pickle=False) as z:
            img=np.asarray(z['pixel_map'],dtype=np.float64); pr=np.asarray(z['profile'],dtype=np.float64); x=np.asarray(z['profile_x_um'],dtype=np.float64); wt=float(np.asarray(z['area_weight']))
            if img.shape!=(401,401) or pr.ndim!=1 or pr.shape!=x.shape: raise ValueError(f'NPZ schema mismatch node {n}')
            ck=rows[n]; ci=np.asarray(ck['pixel_map'],dtype=np.float64); cppr=np.asarray(ck['profile'],dtype=np.float64)
            if not np.array_equal(img,ci) or not np.array_equal(pr,cppr): raise ValueError(f'NPZ/checkpoint values differ node {n}')
            pix.append(img); prof.append(pr); weights.append(wt)
        node_hashes.append({'node':n,'bytes':f.stat().st_size,'sha256':sha(f)})
    w=np.asarray(weights,dtype=np.float64); w/=w.sum()
    aggregate=np.einsum('n,nhw->hw',w,np.stack(pix),optimize=True)
    aggregate_profile=np.einsum('n,nk->k',w,np.stack(prof),optimize=True)
    target=np.asarray(res['weighted_fullcore_pixel_map'],dtype=np.float64); target_profile=np.asarray(res['weighted_extracted_profile'],dtype=np.float64)
    if target.shape!=aggregate.shape or target_profile.shape!=aggregate_profile.shape: raise ValueError('aggregate output shape mismatch')
    map_abs=float(np.max(np.abs(aggregate-target))); map_rel=map_abs/max(float(np.max(np.abs(target))),1e-300)
    profile_abs=float(np.max(np.abs(aggregate_profile-target_profile))); agg_profile_rel=profile_abs/max(float(np.max(np.abs(target_profile))),1e-300)
    if map_rel>1e-12 or agg_profile_rel>1e-12: raise ValueError('aggregate reconstruction mismatch')
    with np.load(a.cpu_node19,allow_pickle=False) as c, np.load(d/'node_19.npz',allow_pickle=False) as g:
        cpu_img=np.asarray(c['pixel_map'],float); gpu_img=np.asarray(g['pixel_map'],float); cpu_pr=np.asarray(c['profile'],float); gpu_pr=np.asarray(g['profile'],float)
        pix_delta=float(np.max(np.abs(cpu_img-gpu_img))); profile_delta=float(np.max(np.abs(cpu_pr-gpu_pr)))
        pix_rel=pix_delta/max(float(np.max(np.abs(cpu_img))),1e-300); node19_profile_rel=profile_delta/max(float(np.max(np.abs(cpu_pr))),1e-300)
    out={'audit_id':'v57_same_anchor_gpu_full37_local_verification_v1','status':'PASS_RAW_OUTPUT_HASH_SCHEMA_AND_AGGREGATE_RECONSTRUCTION','result_not_acceptance':bool(res.get('not_acceptance',True)),'n_nodes':37,'npz_total_bytes':sum(x['bytes'] for x in node_hashes),'checkpoint_bytes':(d/'checkpoint.json').stat().st_size,'result_bytes':(d/'result.json').stat().st_size,'checkpoint_sha256':sha(d/'checkpoint.json'),'result_sha256':sha(d/'result.json'),'remote_audit_manifest_sha256':sha(a.audit_manifest),'operator_manifest_sha256':meta['operator_manifest_sha256'],'input_sha256':meta['input_sha256'],'node_npz_hashes':node_hashes,'npz_vs_checkpoint_all_equal':True,'reconstructed_weighted_map_max_abs':map_abs,'reconstructed_weighted_map_relative_peak':map_rel,'reconstructed_weighted_profile_max_abs':profile_abs,'reconstructed_weighted_profile_relative_peak':agg_profile_rel,'cpu_gpu_node19_pixel_max_abs':pix_delta,'cpu_gpu_node19_pixel_relative_peak':pix_rel,'cpu_gpu_node19_profile_max_abs':profile_delta,'cpu_gpu_node19_profile_relative_peak':node19_profile_rel,'gpu_result_status':res['status'],'gpu_candidate_projection_fwhm_um_diagnostic_only':res['weighted_fwhm_projection_um']['fwhm_um'],'limits':['GPU full37 output is one f5/400nm/m56 anchor only','401x401 ROI may truncate energy; no W90 or spectral FWHM acceptance','CPU comparison is node19 only; full-core 37-node CPU run was not done','result.json marks not_acceptance=true']}
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(a.output),'sha256':sha(a.output),'status':out['status'],'node_count':37,'npz_total_bytes':out['npz_total_bytes'],'aggregate_map_relative_peak':map_rel,'aggregate_profile_relative_peak':agg_profile_rel,'node19_pixel_relative_peak':pix_rel,'node19_profile_relative_peak':node19_profile_rel},ensure_ascii=False))
if __name__=='__main__': main()
