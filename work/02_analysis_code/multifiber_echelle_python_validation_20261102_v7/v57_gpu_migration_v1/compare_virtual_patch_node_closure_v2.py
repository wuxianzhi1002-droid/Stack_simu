from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def read_acc(path):
    with np.load(path, allow_pickle=False) as z:
        return (np.asarray(z["weighted_map"], dtype=np.float64), float(z["weight_sum"]),
                json.loads(str(z["completed_json"].item())),
                json.loads(str(z["node_hashes_json"].item())))

def metrics(a,b):
    a=np.asarray(a,dtype=np.float64); b=np.asarray(b,dtype=np.float64)
    if a.shape!=b.shape: return {"shape_a":list(a.shape),"shape_b":list(b.shape),"shape_match":False}
    d=np.abs(a-b); peak=float(np.max(np.abs(a))) if a.size else 0.0
    den=np.maximum(np.abs(a), max(peak*1e-12,1e-300))
    rel=d/den
    return {"shape":list(a.shape),"shape_match":True,"all_finite":bool(np.all(np.isfinite(a)) and np.all(np.isfinite(b))),
            "max_abs":float(d.max(initial=0)),"rms_abs":float(np.sqrt(np.mean(d*d))) if d.size else 0.0,
            "max_rel_floor_peak_1e-12":float(rel.max(initial=0)),"peak_a":peak,
            "normalized_max_abs":float(d.max(initial=0)/peak) if peak else None,
            "normalized_rms":float(np.sqrt(np.mean(d*d))/peak) if peak else None}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--legacy',type=Path,required=True); ap.add_argument('--virtual-cpu',type=Path,required=True)
    ap.add_argument('--virtual-gpu',type=Path); ap.add_argument('--context',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True); a=ap.parse_args()
    lm,lw,lc,lh=read_acc(a.legacy); cm,cw,cc,ch=read_acc(a.virtual_cpu)
    ctx=json.loads(a.context.read_text(encoding='utf-8')); center=ctx['centerxy_mm']; ix0=int(np.rint((center[0]+36.864)/.009-.5)); iy0=int(np.rint((center[1]+36.864)/.009-.5))
    patch=cm.shape[0]; half=patch//2; ix=np.arange(ix0-half,ix0-half+cm.shape[1]); iy=np.arange(iy0-half,iy0-half+cm.shape[0]); ax=(ix>=0)&(ix<8192); ay=(iy>=0)&(iy<8192)
    if not (np.all(ax) and np.all(ay)):
        crop=cm[np.ix_(ay,ax)]/cw; legacy=lm/lw
    else: crop=cm/cw; legacy=lm/lw
    if crop.shape!=legacy.shape: raise SystemExit(f'common crop shape mismatch {crop.shape} vs {legacy.shape}')
    virtual_hash=next((x for x in ch if int(x['node'])==19),None); legacy_hash=next((x for x in lh if int(x['node'])==19),None)
    out={"status":"PILOT_NODE_CLOSURE","node":19,"context_sha256":hashlib.sha256(a.context.read_bytes()).hexdigest().upper(),
         "global_center_index":[ix0,iy0],"virtual_patch_shape":list(cm.shape),"active_crop_shape":list(crop.shape),
         "legacy_common_crop_vs_virtual_cpu":metrics(legacy,crop),
         "legacy_node_hash":legacy_hash,"virtual_node_hash":virtual_hash,
         "common_crop_node_hash_match":bool(legacy_hash and virtual_hash and legacy_hash.get('sha256')==virtual_hash.get('active_crop_sha256'))}
    if a.virtual_gpu:
        gm,gw,gc,gh=read_acc(a.virtual_gpu); out['virtual_cpu_vs_gpu']=metrics(cm/cw,gm/gw)
        cpu_map=cm/cw; gpu_map=gm/gw; active_mask=ay[:,None]&ax[None,:]
        def energy_partition(arr):
            virtual=float(arr.sum()); active=float(arr[active_mask].sum()); off=float(arr[~active_mask].sum())
            return {'virtual_power':virtual,'active_power':active,'off_detector_power':off,'active_fraction':active/virtual if virtual else None,'off_detector_fraction':off/virtual if virtual else None,'closure_abs':abs(active+off-virtual)}
        out['virtual_cpu_energy_partition']=energy_partition(cpu_map); out['virtual_gpu_energy_partition']=energy_partition(gpu_map)
        out['cpu_gpu_active_energy_delta']=float(np.sum(cpu_map[active_mask])-np.sum(gpu_map[active_mask]))
        out['cpu_gpu_off_detector_energy_delta']=float(np.sum(cpu_map[~active_mask])-np.sum(gpu_map[~active_mask]))
        ghash=next((x for x in gh if int(x['node'])==19),None); out['virtual_gpu_node_hash']=ghash
        out['cpu_gpu_node_hash_match']=bool(virtual_hash and ghash and virtual_hash.get('sha256')==ghash.get('sha256'))
    out['not_acceptance']=True; out['comparison_code_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper()
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__': main()
