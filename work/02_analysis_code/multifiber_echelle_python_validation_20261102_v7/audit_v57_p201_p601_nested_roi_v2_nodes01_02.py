#!/usr/bin/env python3
"""Audit same-key p201/p601 nested maps for completed source nodes 1 and 2; diagnostic only."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np

ROOT=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7')
P201=ROOT/'v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61'
P601=ROOT/'v57_numba_fullcore_p601_v4_f5_365p5nm_m61'
OUT=ROOT/'v57_p201_p601_nested_roi_audit_v2_nodes01_02'
NODES=(1,2)
COMMON_INPUT_KEYS=('source_table','wavefront_model','zmx','numba_kernel_runner','same_key_p201_nr32_nphi64_node01_reference')

def sha(path:Path)->str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest().upper()

def crossings(x,y):
    x=np.asarray(x,dtype=np.float64); y=np.asarray(y,dtype=np.float64)
    if x.ndim!=1 or y.ndim!=1 or x.size!=y.size or x.size<2 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('invalid profile arrays')
    if not np.all(np.diff(x)>0): raise ValueError('profile coordinate must increase')
    peak=int(np.argmax(y)); half=float(y[peak])*0.5; cs=[]
    for i in range(y.size-1):
        a=float(y[i]-half); b=float(y[i+1]-half)
        if a==0: cs.append(float(x[i]))
        elif a*b<0:
            cs.append(float(x[i]+(half-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])))
    left=[v for v in cs if v<x[peak]]; right=[v for v in cs if v>x[peak]]
    xl=max(left) if left else None; xr=min(right) if right else None
    step=float(np.median(np.diff(x)))
    return {'peak_index':peak,'peak_x_um':float(x[peak]),'peak_value':float(y[peak]),'half_peak':half,
            'crossing_count':len(cs),'all_crossings_um':cs,'nearest_left_um':xl,'nearest_right_um':xr,
            'main_peak_span_um':(xr-xl) if xl is not None and xr is not None else None,
            'profile_x_min_um':float(x[0]),'profile_x_max_um':float(x[-1]),'bin_step_um':step,
            'left_gap_to_profile_edge_um':(xl-float(x[0])) if xl is not None else None,
            'right_gap_to_profile_edge_um':(float(x[-1])-xr) if xr is not None else None,
            'left_crossing_within_5_bins_of_edge':bool(xl is not None and xl-float(x[0])<=5*step),
            'right_crossing_within_5_bins_of_edge':bool(xr is not None and float(x[-1])-xr<=5*step),
            'boundary_limited_or_near_boundary':bool(xl is None or xr is None or xl-float(x[0])<=5*step or float(x[-1])-xr<=5*step)}

def load(directory,node):
    npz=directory/f'node_{node:02d}.npz'; meta_path=directory/f'node_{node:02d}.json'
    if not npz.is_file() or not meta_path.is_file(): raise FileNotFoundError(f'missing completed node {node}: {npz}')
    meta=json.loads(meta_path.read_text(encoding='utf-8')); actual=sha(npz)
    if meta.get('npz_sha256','').upper()!=actual: raise ValueError(f'NPZ SHA does not match metadata: {npz}')
    top=json.loads((directory/'checkpoint.json').read_text(encoding='utf-8'))
    record=top.get('completed_nodes',{}).get(str(node))
    if not record or record.get('npz_sha256','').upper()!=actual: raise ValueError(f'top checkpoint does not bind node {node} NPZ')
    z=np.load(npz,allow_pickle=False)
    image=z['pixel_map']; ix=np.asarray(z['pixel_x_index']); iy=np.asarray(z['pixel_y_index'])
    profile=np.asarray(z['profile']); x=np.asarray(z['profile_x_um'])
    if image.shape!=tuple(meta.get('pixel_map_shape',[])) or image.shape!=(len(iy),len(ix)): raise ValueError('map/index shape mismatch')
    if not np.isfinite(image).all() or (image<0).any(): raise ValueError('invalid intensity map')
    if not np.isfinite(profile).all() or (profile<0).any(): raise ValueError('invalid profile')
    fixed=meta.get('fixed_geometry',{})
    if len(ix)!=201 and directory==P201: raise ValueError('p201 expected 201 pixels per axis')
    if len(ix)!=601 and directory==P601: raise ValueError('p601 expected 601 pixels per axis')
    edge=float((image[0].sum()+image[-1].sum()+image[1:-1,0].sum()+image[1:-1,-1].sum())/image.sum())
    if abs(edge-float(meta['roi_edge_fraction']))>1e-12: raise ValueError('recomputed ROI edge fraction mismatch')
    return {'npz':npz,'meta_path':meta_path,'meta':meta,'image':image,'ix':ix,'iy':iy,'profile':profile,'x':x,'sha':actual,'fixed':fixed,'edge':edge,'profile_half':crossings(x,profile)}

def main():
    if OUT.exists(): raise FileExistsError(f'preserve existing audit output: {OUT}')
    rows=[]
    for node in NODES:
        a=load(P201,node); b=load(P601,node)
        ma,mb=a['meta'],b['meta']
        if ma['node']!=mb['node'] or ma['source_xy_mm']!=mb['source_xy_mm'] or ma['area_weight']!=mb['area_weight']:
            raise ValueError(f'physical source node mismatch {node}')
        common={k:ma.get('input_sha256',{}).get(k)==mb.get('input_sha256',{}).get(k) for k in COMMON_INPUT_KEYS}
        if not all(common.values()): raise ValueError(f'physical input hashes differ node {node}: {common}')
        if ma['fixed_geometry']['center_mm']!=mb['fixed_geometry']['center_mm'] or ma['fixed_geometry']['dispersion_unit']!=mb['fixed_geometry']['dispersion_unit']:
            raise ValueError(f'fixed calibration center/direction mismatch node {node}')
        if not np.all(np.diff(a['ix'])>0) or not np.all(np.diff(a['iy'])>0) or not np.all(np.diff(b['ix'])>0) or not np.all(np.diff(b['iy'])>0):
            raise ValueError('pixel indices are not ordered')
        xmap={int(v):i for i,v in enumerate(b['ix'])}; ymap={int(v):i for i,v in enumerate(b['iy'])}
        if not set(map(int,a['ix'])).issubset(xmap) or not set(map(int,a['iy'])).issubset(ymap): raise ValueError('small ROI pixel indices not subset of large ROI')
        sx=np.array([xmap[int(v)] for v in a['ix']],dtype=int); sy=np.array([ymap[int(v)] for v in a['iy']],dtype=int)
        sub=b['image'][np.ix_(sy,sx)]; delta=np.abs(a['image']-sub); total_small=float(a['image'].sum(dtype=np.float64)); total_large=float(b['image'].sum(dtype=np.float64))
        prof_a=a['profile_half']; prof_b=b['profile_half']
        rows.append({'source_node':node,'source_xy_mm':ma['source_xy_mm'],'area_weight':ma['area_weight'],
          'input_hashes_common_match':common,'orchestrator_hash_equal':ma['input_sha256'].get('fullcore_orchestrator')==mb['input_sha256'].get('fullcore_orchestrator'),
          'p201':{'npz_sha256':a['sha'],'shape':list(a['image'].shape),'sum':total_small,'edge_fraction':a['edge'],'profile_half_height':prof_a},
          'p601':{'npz_sha256':b['sha'],'shape':list(b['image'].shape),'sum':total_large,'edge_fraction':b['edge'],'profile_half_height':prof_b},
          'nested_map':{'common_pixel_count':int(a['image'].size),'bitwise_equal':bool(np.array_equal(a['image'],sub)),
            'max_abs_difference':float(delta.max()),'max_rel_difference_to_p201_peak':float(delta.max()/max(float(a['image'].max()),1e-300)),
            'p201_over_p601_total_sum':total_small/total_large,'p601_power_outside_p201_subarray_fraction':1-total_small/total_large,
            'p601_common_subarray_fraction':float(sub.sum(dtype=np.float64))/total_large}})
    OUT.mkdir(parents=True,exist_ok=False)
    result={'status':'TWO_NODE_NESTED_ROI_DIAGNOSTIC_ONLY_NOT_ACCEPTANCE','identity':{'fiber':5,'wavelength_nm':365.5,'order':61},
      'inputs':{'p201_directory':str(P201).replace('\\','/'),'p201_checkpoint_sha256':sha(P201/'checkpoint.json'),
        'p601_directory':str(P601).replace('\\','/'),'p601_checkpoint_sha256':sha(P601/'checkpoint.json')},
      'nodes':rows,'interpretation_limits':['Only source nodes 1 and 2 are compared; full37 is incomplete.',
        'p201 and p601 maps are compared at identical global sensor pixel indices; bitwise identity validates common-map reproduction but does not validate the physical wave model.',
        'The stored projected profiles use each ROI-specific projection-bin grid. Main-peak half-height crossings near the profile extent indicate the apparent width is ROI-limited; this is not a converged instrument LSF or frozen extraction.',
        'Finite pupil/core sampling and absent order efficiency/body obstruction remain unbounded.']}
    out=OUT/'result.json'; out.write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'result':str(out).replace('\\','/'),'result_sha256':sha(out),'nodes':[
      {'node':q['source_node'],'bitwise_equal':q['nested_map']['bitwise_equal'],'p201_over_p601':q['nested_map']['p201_over_p601_total_sum'],
       'p201_fwhm_um':q['p201']['profile_half_height']['main_peak_span_um'],'p601_fwhm_um':q['p601']['profile_half_height']['main_peak_span_um'],
       'p201_roi_near_boundary':q['p201']['profile_half_height']['boundary_limited_or_near_boundary'],'p601_roi_near_boundary':q['p601']['profile_half_height']['boundary_limited_or_near_boundary']} for q in rows]},indent=2))
if __name__=='__main__': main()
