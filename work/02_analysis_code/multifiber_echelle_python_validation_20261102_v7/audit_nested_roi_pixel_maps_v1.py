#!/usr/bin/env python3
"""Compare nested p101/p201 direct-RS maps on checkpoint-committed common core nodes."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha_file(p: Path) -> str:
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20), b''): h.update(b)
    return h.hexdigest().upper()

def read_json(p): return json.loads(p.read_text(encoding='utf-8'))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--p101-checkpoint',type=Path,required=True)
    ap.add_argument('--p101-dir',type=Path,required=True)
    ap.add_argument('--p201-checkpoint',type=Path,required=True)
    ap.add_argument('--p201-dir',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args()
    cps=[a.p101_checkpoint.read_bytes(),a.p201_checkpoint.read_bytes()]
    d101,d201=[json.loads(b.decode('utf-8')) for b in cps]
    m101,m201=d101['metadata'],d201['metadata']
    require_same=['fiber','wavelength_nm','order','core_nodes_total','physical_fiber_center_mm','detector_active_shape','pixel_pitch_um','pixel_area_um2','pixel_center_indices','subpixel_gauss_order','dispersion_vector_local','cross_dispersion_vector_local','coarse_detector_center_local_mm','dispersion_um_per_nm']
    mismatch={k:(m101.get(k),m201.get(k)) for k in require_same if m101.get(k)!=m201.get(k)}
    if mismatch: raise SystemExit('non-ROI input mismatch: '+json.dumps(mismatch,ensure_ascii=False))
    if m101['fixed_roi_pixel_shape']!=[101,101] or m201['fixed_roi_pixel_shape']!=[201,201]: raise SystemExit('unexpected ROI dimensions')
    committed101=set(map(int,d101['completed_nodes'])); committed201=set(map(int,d201['completed_nodes']))
    common=sorted(committed101 & committed201)
    if not common: raise SystemExit('no common committed nodes')
    # Require the serialized checkpoint results and node NPZs to agree exactly.
    cp_nodes=[]
    for d in (d101,d201):
        nr=d.get('node_results',[])
        cp_nodes.append({int(x['node']):x for x in nr})
    weighted_inner=weighted_outer=weighted_p101=weighted_p201=0.0
    edge101=[];edge201=[]; node_rows=[]
    max_abs=0.0; max_rel=0.0; n_pixels=0
    file_hashes={"p101":{},"p201":{}}
    for node in common:
        files=[]; arrays=[]
        for label,directory,cpmap in [('p101',a.p101_dir,cp_nodes[0]),('p201',a.p201_dir,cp_nodes[1])]:
            fp=directory/f'node_{node:02d}.npz'
            if not fp.is_file(): raise SystemExit(f'missing committed node file: {fp}')
            file_hashes[label][str(node)]=sha_file(fp)
            with np.load(fp) as z:
                pm=np.asarray(z['pixel_map'],dtype=np.float64)
                xi=np.asarray(z['pixel_x_index'],dtype=np.int64)
                yi=np.asarray(z['pixel_y_index'],dtype=np.int64)
                aw=float(z['area_weight'])
            cr=cpmap.get(node)
            if cr is None: raise SystemExit(f'checkpoint lacks node_results for node {node}')
            cpm=np.asarray(cr['pixel_map'],dtype=np.float64)
            if cpm.shape!=pm.shape or not np.array_equal(cpm,pm): raise SystemExit(f'{label} NPZ differs from checkpoint node {node}')
            files.append((xi,yi,aw)); arrays.append(pm)
        x1,y1,w1=files[0]; x2,y2,w2=files[1]; p1,p2=arrays
        if not np.isclose(w1,w2,rtol=0,atol=1e-15): raise SystemExit(f'area weight mismatch node {node}')
        if not np.all(np.isin(x1,x2)) or not np.all(np.isin(y1,y2)): raise SystemExit(f'p101 pixel centers not nested in p201 at node {node}')
        xidx=np.searchsorted(x2,x1); yidx=np.searchsorted(y2,y1)
        if not np.array_equal(x2[xidx],x1) or not np.array_equal(y2[yidx],y1): raise SystemExit(f'pixel index alignment mismatch node {node}')
        inner=p2[np.ix_(yidx,xidx)]
        delta=np.abs(p1-inner); denom=np.maximum(np.maximum(np.abs(p1),np.abs(inner)),1e-30)
        max_abs=max(max_abs,float(delta.max(initial=0))); max_rel=max(max_rel,float((delta/denom).max(initial=0))); n_pixels+=delta.size
        s1=float(p1.sum()); si=float(inner.sum()); s2=float(p2.sum()); outside=s2-si
        if outside < -1e-8*max(s2,1): raise SystemExit(f'negative outer-ring power node {node}')
        weighted_p101+=w1*s1; weighted_inner+=w1*si; weighted_outer+=w1*max(outside,0); weighted_p201+=w1*s2
        edge101.append(float((p1[0,:].sum()+p1[-1,:].sum()+p1[1:-1,0].sum()+p1[1:-1,-1].sum())/s1))
        edge201.append(float((p2[0,:].sum()+p2[-1,:].sum()+p2[1:-1,0].sum()+p2[1:-1,-1].sum())/s2))
        node_rows.append({'node':node,'area_weight':w1,'p101_sum':s1,'p201_inner_101_sum':si,'p201_full_sum':s2,'p201_outer_ring_sum':max(outside,0),'p201_inner_fraction':si/s2 if s2 else None})
    # Check no checkpoint changed while the bounded subset was read.
    if sha_file(a.p101_checkpoint)!=hashlib.sha256(cps[0]).hexdigest().upper() or sha_file(a.p201_checkpoint)!=hashlib.sha256(cps[1]).hexdigest().upper(): raise SystemExit('checkpoint changed during audit; result not stable')
    result={'status':'PARTIAL_NESTED_ROI_PIXEL_MAP_DIAGNOSTIC','identity':{k:m101.get(k) for k in require_same},'roi_shapes_px':{'p101':m101['fixed_roi_pixel_shape'],'p201':m201['fixed_roi_pixel_shape']},'checkpoint_sha256':{'p101':hashlib.sha256(cps[0]).hexdigest().upper(),'p201':hashlib.sha256(cps[1]).hexdigest().upper()},'checkpoint_committed_nodes':{'p101':len(committed101),'p201':len(committed201),'common_nodes':common},'npz_sha256':file_hashes,'common_pixel_alignment':{'compared_pixels':n_pixels,'max_abs_difference':max_abs,'max_relative_difference':max_rel},'area_weighted_energy':{'p101_roi':weighted_p101,'p201_same_inner_roi':weighted_inner,'p201_outer_ring':weighted_outer,'p201_full_roi':weighted_p201,'p201_fraction_in_p101_roi':weighted_inner/weighted_p201 if weighted_p201 else None,'p201_outer_ring_fraction':weighted_outer/weighted_p201 if weighted_p201 else None},'mean_node_edge_pixel_fraction':{'p101':float(np.mean(edge101)),'p201':float(np.mean(edge201))},'node_results':node_rows,'limitations':['Only common checkpoint-committed nodes are included; current p201 is partial.','p201 is still a finite 201x201 crop; energy outside p201 is unbounded by this audit.','This is crop/map consistency only; it does not freeze W90, establish extracted FWHM, or provide full-band acceptance.']}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ['status','checkpoint_committed_nodes','common_pixel_alignment','area_weighted_energy','mean_node_edge_pixel_fraction']},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
