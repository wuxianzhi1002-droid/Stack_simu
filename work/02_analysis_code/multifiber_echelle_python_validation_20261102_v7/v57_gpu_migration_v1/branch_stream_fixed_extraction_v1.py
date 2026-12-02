from __future__ import annotations
"""Bounded-memory, branch-serial fixed-extraction consumer for v57 response maps.

This module consumes existing full-core response JSON maps. It does not alter or
reimplement optical propagation. A future producer may call the same reduction
functions while its 2D map is resident, without persisting that map.
"""
import argparse, hashlib, json, os, tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np

VERSION = "v57_branch_stream_fixed_extraction_v1"

def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest().upper()

def canonical_sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')).hexdigest().upper()

def atomic_json(path: Path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    # A deterministic sibling temp works on Windows/UNC and Linux without relying
    # on tempfile's byte-path conversion; this runner has one writer per output dir.
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(tmp,path)

def pos_sq(z): return np.maximum(z,0.)**2

def cdf_centered_square_projection(x,a,b):
    t=np.asarray(x,dtype=np.float64)+(a+b)/2
    if min(a,b)<1e-12: return np.clip(t/max(a,b),0.,1.)
    return np.clip((pos_sq(t)-pos_sq(t-a)-pos_sq(t-b)+pos_sq(t-a-b))/(2*a*b),0.,1.)

def fwhm(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    if len(y)<3 or not np.all(np.isfinite(y)) or np.max(y)<=0:
        return {'fwhm_um':None,'reason':'invalid_profile'}
    p=int(np.argmax(y)); hm=float(y[p]/2)
    l=next((i for i in range(p-1,-1,-1) if y[i]<hm<=y[i+1]),None)
    r=next((i for i in range(p,len(y)-1) if y[i]>=hm>y[i+1]),None)
    if l is None or r is None: return {'fwhm_um':None,'reason':'half_max_crossing_missing_window_censored'}
    xl=float(x[l]+(hm-y[l])*(x[l+1]-x[l])/(y[l+1]-y[l]))
    xr=float(x[r]+(y[r]-hm)*(x[r+1]-x[r])/(y[r]-y[r+1]))
    return {'fwhm_um':xr-xl,'left_um':xl,'right_um':xr,'peak_bin_um':float(x[p]),'reason':None}

def reduce_pixel_map(img, m, rec, *, result_path, result_hash, node_hashes):
    """Reduce one resident integrated map; callable directly from a map producer."""
    img=np.asarray(img,dtype=np.float64)
    if img.ndim!=2 or not np.all(np.isfinite(img)) or np.any(img<0): raise ValueError('invalid nonnegative finite pixel map required')
    pitch=float(m['pixel_pitch_um'])
    if abs(pitch-9.)>1e-12: raise ValueError(f'pixel pitch must be 9 um; got {pitch}')
    if 'coarse_detector_center_local_mm' not in m: raise ValueError('independent calibrated centerline coordinate absent')
    center=np.asarray(m['coarse_detector_center_local_mm'],float)
    tangent=np.asarray(m['dispersion_vector_local'],float); tangent/=np.linalg.norm(tangent)
    normal=np.asarray(m.get('cross_dispersion_vector_local',[-tangent[1],tangent[0]]),float); normal/=np.linalg.norm(normal)
    ix0=int(m['pixel_center_indices']['ix0']); iy0=int(m['pixel_center_indices']['iy0']); hh,ww=img.shape
    gix=ix0+(np.arange(ww)-(ww-1)/2); giy=iy0+(np.arange(hh)-(hh-1)/2)
    px=-36.864+(gix+.5)*.009; py=-36.864+(giy+.5)*.009
    X,Y=np.meshgrid(px,py); dx=(X-center[0])*1000.; dy=(Y-center[1])*1000.
    cross=dx*normal[0]+dy*normal[1]; disp=dx*tangent[0]+dy*tangent[1]
    a=pitch*abs(normal[0]); b=pitch*abs(normal[1]); total=float(img.sum())
    if total<=0: raise ValueError('zero total map power')
    def captured(radius):
        frac=cdf_centered_square_projection(radius-cross,a,b)-cdf_centered_square_projection(-radius-cross,a,b)
        return float(np.sum(img*np.clip(frac,0.,1.)))
    lo=0.; hi=float(np.max(np.abs(cross))+pitch)
    for _ in range(56):
        mid=(lo+hi)/2
        if captured(mid)>=.9*total: hi=mid
        else: lo=mid
    w90=lo+hi; ee=captured(w90/2)/total
    edge=np.zeros_like(img,dtype=bool); edge[[0,-1],:]=True; edge[:,[0,-1]]=True
    return {'rec':rec,'result_path':str(result_path),'result_sha256':result_hash,'node_hashes':node_hashes,
            'node_hash_set_sha256':canonical_sha(node_hashes),'img':img,'cross':cross,'disp':disp,
            'normal':normal,'pitch':pitch,'total':total,'W90_um':w90,'EE90':ee,
            'edge_perimeter_fraction':float(img[edge].sum()/total),'metadata':m}

def read_and_reduce(rec):
    rp=Path(rec['result_path']).resolve(); result_hash=sha256(rp)
    expected=rec.get('result_sha256')
    if expected and expected.upper()!=result_hash: raise ValueError(f'result SHA mismatch: {rp}')
    d=json.loads(rp.read_text(encoding='utf-8')); m=d['metadata']
    ident=(int(m['fiber']),int(m['order']),float(m['wavelength_nm']))
    wanted=(int(rec['fiber']),int(rec['order']),float(rec['wavelength_nm']))
    if ident!=wanted: raise ValueError(f'response identity mismatch: {ident} != {wanted}')
    if int(d.get('n_completed',-1))!=37 or int(d.get('total_nodes',37))!=37: raise ValueError('requires exactly 37 completed source nodes')
    node_files=sorted(rp.parent.glob('node_*.npz'))
    if len(node_files)!=37: raise ValueError(f'expected 37 node NPZ files, found {len(node_files)} in {rp.parent}')
    node_hashes=[{'name':p.name,'sha256':sha256(p)} for p in node_files]
    return reduce_pixel_map(d['weighted_fullcore_pixel_map'],m,rec,result_path=rp,result_hash=result_hash,node_hashes=node_hashes)

class FullCoreMapAccumulator:
    """Incremental 37-node noncoherent pixel-power accumulator; maps stay in RAM."""
    def __init__(self, expected_nodes, expected_shape=None):
        self.expected_nodes=tuple(int(x) for x in expected_nodes)
        if len(set(self.expected_nodes))!=len(self.expected_nodes): raise ValueError('duplicate expected node id')
        self.expected_shape=tuple(expected_shape) if expected_shape is not None else None
        self.weighted_map=None; self.weight_sum=0.; self.node_hashes=[]; self.seen=set()
    def add(self,node,pixel_power_map,area_weight):
        node=int(node); weight=float(area_weight); arr=np.asarray(pixel_power_map,dtype=np.float64)
        if node not in self.expected_nodes or node in self.seen: raise ValueError(f'unexpected or duplicate source node: {node}')
        if arr.ndim!=2 or not np.all(np.isfinite(arr)) or np.any(arr<0) or not np.isfinite(weight) or weight<=0: raise ValueError('invalid source map or area weight')
        if self.expected_shape is None: self.expected_shape=arr.shape
        if arr.shape!=self.expected_shape: raise ValueError(f'node map shape mismatch: {arr.shape} != {self.expected_shape}')
        canon=np.ascontiguousarray(arr.astype('<f8',copy=False))
        h=hashlib.sha256(); h.update(json.dumps({'node':node,'shape':list(arr.shape),'dtype':'<f8','area_weight':weight},sort_keys=True,separators=(',',':')).encode('ascii')); h.update(canon.tobytes(order='C'))
        self.weighted_map=weight*arr if self.weighted_map is None else self.weighted_map+weight*arr
        self.weight_sum+=weight; self.seen.add(node); self.node_hashes.append({'node':node,'shape':list(arr.shape),'area_weight':weight,'sha256':h.hexdigest().upper()})
    def finish(self):
        missing=sorted(set(self.expected_nodes)-self.seen)
        if missing: raise ValueError(f'incomplete full-core map; missing nodes {missing}')
        if self.weight_sum<=0 or self.weighted_map is None: raise ValueError('empty accumulator')
        ordered=sorted(self.node_hashes,key=lambda x:x['node'])
        return self.weighted_map/self.weight_sum,ordered,canonical_sha(ordered)

def verify_resume_record(rec, cached, out_npz, out_json):
    rp=Path(rec['result_path']).resolve()
    if cached.get('result_sha256')!=sha256(rp):
        raise ValueError(f'resume source result SHA mismatch: {rp}')
    if cached.get('profile_npz_sha256')!=sha256(out_npz) or cached.get('summary_sha256')!=sha256(out_json):
        raise ValueError('resume compact output SHA mismatch')
    saved=json.loads(out_json.read_text(encoding='utf-8'))
    node_files=sorted(rp.parent.glob('node_*.npz'))
    observed=[{'name':q.name,'sha256':sha256(q)} for q in node_files]
    if len(observed)!=37 or observed!=saved.get('node_hashes'):
        raise ValueError(f'resume source node hash set mismatch: {rp.parent}')
    return saved

def profile_reduce(item,width_um):
    img=item['img']; cross=item['cross']; disp=item['disp']; pitch=item['pitch']; normal=item['normal']; rad=width_um/2
    a=pitch*abs(normal[0]); b=pitch*abs(normal[1])
    frac=cdf_centered_square_projection(rad-cross,a,b)-cdf_centered_square_projection(-rad-cross,a,b)
    frac=np.clip(frac,0.,1.)
    bid=np.floor(disp/pitch+.5).astype(np.int64); low=int(bid.min()); high=int(bid.max())
    prof=np.bincount((bid-low).ravel(),weights=(img*frac).ravel(),minlength=high-low+1).astype(np.float64)
    bins=np.arange(low,high+1,dtype=np.float64)*pitch
    slope=float(item['metadata']['dispersion_um_per_nm'])
    if not np.isfinite(slope) or slope<=0: raise ValueError('positive local dispersion calibration required')
    fw=fwhm(bins,prof); dispersion_map=item['metadata'].get('branch_dispersion_map')
    if fw.get('fwhm_um') is None: fw['fwhm_nm']=None
    elif dispersion_map is not None:
        s_um=np.asarray(dispersion_map['s_um'],dtype=np.float64); lam_nm=np.asarray(dispersion_map['wavelength_nm'],dtype=np.float64)
        if s_um.ndim!=1 or lam_nm.shape!=s_um.shape or len(s_um)<2 or np.any(np.diff(s_um)<=0) or np.any(np.diff(lam_nm)<=0): raise ValueError('branch dispersion map must be strictly increasing in s and wavelength')
        from scipy.interpolate import PchipInterpolator
        lmap=PchipInterpolator(s_um,lam_nm,extrapolate=False)
        lleft=float(lmap(fw['left_um'])); lright=float(lmap(fw['right_um']))
        if not np.isfinite(lleft) or not np.isfinite(lright): fw['fwhm_nm']=None; fw['reason']='dispersion_map_extrapolation'
        else: fw['fwhm_nm']=abs(lright-lleft); fw['left_lambda_nm']=lleft; fw['right_lambda_nm']=lright; fw['dispersion_mapping']='frozen_branch_pchip'
    else:
        fw['fwhm_nm']=fw['fwhm_um']/slope; fw['dispersion_mapping']='local_linear_pilot'
    return {'bins_um':bins,'profile_power':prof,'fwhm':fw,'captured_fraction':float(np.sum(img*frac)/item['total']),'width_um':float(width_um),'background':'none','normalization':'none; cropped/lost power not renormalized','dispersion_um_per_nm':slope}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--operator-manifest',type=Path,required=True); ap.add_argument('--response-manifest',type=Path,required=True)
    ap.add_argument('--output-dir',type=Path,required=True); ap.add_argument('--allow-incomplete-branch-pilot',action='store_true')
    ap.add_argument('--resume',action='store_true'); a=ap.parse_args()
    op_path=a.operator_manifest.resolve(); rm_path=a.response_manifest.resolve(); op=json.loads(op_path.read_text(encoding='utf-8'))
    op_hash=sha256(op_path); runner_hash=sha256(Path(__file__))
    rows=[json.loads(line) for line in rm_path.read_text(encoding='utf-8').splitlines() if line.strip()]
    if not rows: raise ValueError('empty response manifest')
    expected_cal={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['calibration_rows']}
    expected_hold={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['holdout_rows']}
    grouped=defaultdict(list)
    for r in rows:
        key=(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id'))
        target=expected_hold if r['role'].endswith('holdout') else expected_cal
        if key not in target: raise ValueError(f'key not in bound operator manifest: {key}')
        grouped[(key[0],key[1])].append(r)
    a.output_dir.mkdir(parents=True,exist_ok=True); checkpoint=a.output_dir/'checkpoint.json'; summary_path=a.output_dir/'summary.json'
    state={'version':VERSION,'operator_manifest_sha256':op_hash,'response_manifest_sha256':sha256(rm_path),'runner_sha256':runner_hash,'records':{},'branch_widths':{}}
    if a.resume and checkpoint.exists():
        old=json.loads(checkpoint.read_text(encoding='utf-8'))
        bind=(old.get('operator_manifest_sha256'),old.get('response_manifest_sha256'),old.get('runner_sha256'))
        if bind!=(op_hash,state['response_manifest_sha256'],runner_hash): raise ValueError('checkpoint source/input/code hash binding mismatch')
        state=old
    all_branch_summaries=[]
    for branch,recs in sorted(grouped.items()):
        cal=[r for r in recs if not r['role'].endswith('holdout')]; hold=[r for r in recs if r['role'].endswith('holdout')]
        exp_cal={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in op['calibration_rows'] if (int(r['fiber']),int(r['order']))==branch}
        got_cal={(int(r['fiber']),int(r['order']),float(r['wavelength_nm']),r['role'],r.get('handoff_id')) for r in cal}
        missing=sorted(exp_cal-got_cal)
        if missing and not a.allow_incomplete_branch_pilot: raise ValueError(f'branch {branch} missing {len(missing)} calibration rows; refusing to freeze W')
        # Calibration is processed first and serially; only the current map is resident.
        wvals=[]
        for rec in sorted(cal,key=lambda r:float(r['wavelength_nm'])):
            key=canonical_sha({'fiber':rec['fiber'],'order':rec['order'],'wavelength_nm':rec['wavelength_nm'],'role':rec['role'],'handoff_id':rec.get('handoff_id')})
            cached=state['records'].get(key); out_npz=a.output_dir/(key+'.npz'); out_json=a.output_dir/(key+'.json')
            if a.resume and cached and out_npz.exists() and out_json.exists():
                item_summary=verify_resume_record(rec,cached,out_npz,out_json); wvals.append(float(item_summary['W90_i_um'])); continue
            item=read_and_reduce(rec); prof=profile_reduce(item,item['W90_um'])
            np.savez_compressed(out_npz,bins_um=prof['bins_um'],profile_power=prof['profile_power'])
            recsum={'key':key,'role':rec['role'],'fiber':branch[0],'order':branch[1],'wavelength_nm':float(rec['wavelength_nm']),'result_sha256':item['result_sha256'],'node_hash_set_sha256':item['node_hash_set_sha256'],'node_hashes':item['node_hashes'],'W90_i_um':item['W90_um'],'EE90_at_W90':item['EE90'],'roi_edge_perimeter_fraction':item['edge_perimeter_fraction'],'profile_npz':out_npz.name,'profile_npz_sha256':sha256(out_npz),'profile_fwhm':prof['fwhm'],'captured_fraction_at_W90':prof['captured_fraction'],'operator_manifest_sha256':op_hash,'runner_sha256':runner_hash,'not_acceptance':True}
            atomic_json(out_json,recsum); state['records'][key]={k:recsum[k] for k in ('result_sha256','profile_npz_sha256')}; state['records'][key]['summary_sha256']=sha256(out_json); atomic_json(checkpoint,state); wvals.append(item['W90_um'])
        branch_width=max(wvals) if wvals else None
        state['branch_widths'][f'{branch[0]}:{branch[1]}']={'W_branch_um':branch_width,'calibration_observed':len(cal),'calibration_expected':len(exp_cal),'missing_calibration':len(missing),'status':'pilot_observed_max_not_frozen' if missing else 'calibration_complete_candidate'}
        atomic_json(checkpoint,state)
        # Holdouts are consumed only after the width is determined from calibration rows.
        for rec in sorted(hold,key=lambda r:float(r['wavelength_nm'])):
            if missing: raise ValueError(f'holdouts for incomplete branch {branch} are blocked; calibration W is not frozen')
            key=canonical_sha({'fiber':rec['fiber'],'order':rec['order'],'wavelength_nm':rec['wavelength_nm'],'role':rec['role'],'handoff_id':rec.get('handoff_id')})
            cached=state['records'].get(key); out_npz=a.output_dir/(key+'.npz'); out_json=a.output_dir/(key+'.json')
            if a.resume and cached and out_npz.exists() and out_json.exists():
                verify_resume_record(rec,cached,out_npz,out_json)
                continue
            item=read_and_reduce(rec); prof=profile_reduce(item,branch_width)
            np.savez_compressed(out_npz,bins_um=prof['bins_um'],profile_power=prof['profile_power'])
            recsum={'key':key,'role':rec['role'],'fiber':branch[0],'order':branch[1],'wavelength_nm':float(rec['wavelength_nm']),'result_sha256':item['result_sha256'],'node_hash_set_sha256':item['node_hash_set_sha256'],'node_hashes':item['node_hashes'],'W90_i_um':item['W90_um'],'EE90_at_W90':item['EE90'],'W_branch_um_applied':branch_width,'roi_edge_perimeter_fraction':item['edge_perimeter_fraction'],'profile_npz':out_npz.name,'profile_npz_sha256':sha256(out_npz),'profile_fwhm':prof['fwhm'],'captured_fraction_at_fixed_W':prof['captured_fraction'],'operator_manifest_sha256':op_hash,'runner_sha256':runner_hash,'not_acceptance':True}
            atomic_json(out_json,recsum); state['records'][key]={k:recsum[k] for k in ('result_sha256','profile_npz_sha256')}; state['records'][key]['summary_sha256']=sha256(out_json); atomic_json(checkpoint,state)
        all_branch_summaries.append(state['branch_widths'][f'{branch[0]}:{branch[1]}'])
    final={'version':VERSION,'status':'PILOT_ONLY' if any(x['missing_calibration'] for x in state['branch_widths'].values()) else 'BRANCH_CALIBRATION_COMPLETE_NOT_FULL_ACCEPTANCE','operator_manifest_sha256':op_hash,'response_manifest_sha256':state['response_manifest_sha256'],'runner_sha256':runner_hash,'input_response_count':len(rows),'processed_response_count':len(state['records']),'branch_widths':state['branch_widths'],'checkpoint':str(checkpoint),'limitations':['consumer processes existing maps; propagation integration is not yet wired','per-response center/tangent/slope are accepted from response metadata and do not establish frozen branch PCHIP/full-band map','pilot branch cannot freeze W or assess holdouts','ROI loss and pixel subarea uniform-power assumption remain explicit','not a full-band acceptance result']}
    atomic_json(summary_path,final); print(json.dumps({'summary':str(summary_path),'status':final['status'],'processed':len(state['records']),'runner_sha256':runner_hash},ensure_ascii=False))
if __name__=='__main__': main()
