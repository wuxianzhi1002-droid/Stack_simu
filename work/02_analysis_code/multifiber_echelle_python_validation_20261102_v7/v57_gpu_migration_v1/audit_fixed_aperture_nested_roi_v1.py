from pathlib import Path
import argparse, hashlib, importlib.util, json
import numpy as np

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):
            h.update(block)
    return h.hexdigest().upper()

def load_run(path):
    path=Path(path)
    result=json.loads((path/'result.json').read_text(encoding='utf-8'))
    checkpoint=json.loads((path/'checkpoint.json').read_text(encoding='utf-8'))
    z=np.load(path/'weighted_fullcore_virtual_roi.npz')
    virtual=np.asarray(z['pixel_map'],dtype=np.float64)
    mask=np.asarray(z['active_mask'],dtype=bool)
    active=np.asarray(result['weighted_fullcore_pixel_map'],dtype=np.float64)
    expected={int(x['node']):x['node_npz_sha256'] for x in checkpoint['node_results']}
    actual={i:sha(path/f'node_{i:02d}.npz') for i in range(1,38)}
    if result.get('n_completed')!=37 or len(result.get('completed_nodes',[]))!=37 or len(expected)!=37:
        raise ValueError(f'not 37/37: {path}')
    if any(expected[i]!=actual[i] for i in expected):
        raise ValueError(f'node hash mismatch: {path}')
    if virtual.shape!=mask.shape or virtual.shape!=active.shape:
        raise ValueError(f'virtual/mask/active shape mismatch: {path}')
    if np.any(active[~mask]!=0) or not np.array_equal(active[mask],virtual[mask]):
        raise ValueError(f'active sensor mask/map mismatch: {path}')
    return {'path':path,'result':result,'checkpoint':checkpoint,'virtual':virtual,'mask':mask,'active':active,
            'result_sha256':sha(path/'result.json'),'checkpoint_sha256':sha(path/'checkpoint.json'),
            'virtual_npz_sha256':sha(path/'weighted_fullcore_virtual_roi.npz'),
            'node_hash_match':True}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--p401',type=Path,required=True)
    ap.add_argument('--p601',type=Path,required=True)
    ap.add_argument('--operator-manifest',type=Path,required=True)
    ap.add_argument('--analysis-module',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    a=load_run(args.p401); b=load_run(args.p601)
    opsha=sha(args.operator_manifest)
    if a['result']['metadata']['operator_manifest_sha256']!=opsha or b['result']['metadata']['operator_manifest_sha256']!=opsha:
        raise ValueError('operator manifest hash mismatch')
    spec=importlib.util.spec_from_file_location('fixedmod',args.analysis_module)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    def item(run):
        rec={'fiber':5,'order':110,'wavelength_nm':200.0,'role':'calibration_nominal',
             'result_path':str(run['path']/'result.json'),'result_sha256':run['result_sha256']}
        return mod.read_response(rec)
    def virtual_w90(item,virtual):
        cross=item['cross']; pitch=float(item['meta']['pixel_pitch_um'])
        aa=pitch*abs(item['normal'][0]); bb=pitch*abs(item['normal'][1]); total=float(virtual.sum())
        def captured(radius):
            frac=mod.cdf_centered_square_projection(radius-cross,aa,bb)-mod.cdf_centered_square_projection(-radius-cross,aa,bb)
            return float(np.sum(virtual*np.clip(frac,0.,1.)))
        low=0.; high=float(np.max(np.abs(cross))+pitch)
        for _ in range(60):
            mid=(low+high)/2
            if captured(mid)>=.9*total: high=mid
            else: low=mid
        radius=(low+high)/2
        edge=virtual[[0,-1],:].sum()+virtual[:,[0,-1]].sum()-virtual[[0,-1],:][:,[0,-1]].sum()
        return {'W90_um':2*radius,'EE90':captured(radius)/total,'virtual_roi_power':total,
                'virtual_roi_edge_fraction':float(edge/total)}
    ia=item(a); ib=item(b)
    wa=virtual_w90(ia,a['virtual']); wb=virtual_w90(ib,b['virtual'])
    width=max(wa['W90_um'],wb['W90_um'])
    pa=mod.fixed_profile(ia,width); pb=mod.fixed_profile(ib,width)
    k=(b['active'].shape[0]-a['active'].shape[0])//2
    def diff(x,y):
        delta=np.abs(x-y); denom=np.maximum(np.abs(x),np.abs(y))
        return {'max_abs':float(delta.max()),'max_rel':float((delta[denom>0]/denom[denom>0]).max()),
                'exact_mismatch_count':int(np.count_nonzero(delta))}
    rows={}
    for label,r,w,p in [('p401',a,wa,pa),('p601',b,wb,pb)]:
        rr=r['result']; virtual=r['virtual']; active=r['active']
        rows[label]={'result_sha256':r['result_sha256'],'checkpoint_sha256':r['checkpoint_sha256'],
            'virtual_npz_sha256':r['virtual_npz_sha256'],'all_37_node_hashes_match':r['node_hash_match'],
            'roi_px':int(virtual.shape[0]),'virtual_roi_power':float(virtual.sum()),
            'active_detector_power':float(active.sum()),'off_detector_power':float(virtual.sum()-active.sum()),
            'off_detector_fraction_in_virtual_roi':float(1-active.sum()/virtual.sum()),
            'weighted_active_roi_edge_fraction':rr['weighted_roi_edge_fraction'],
            'weighted_virtual_roi_edge_fraction':rr['weighted_virtual_roi_edge_fraction'],
            'virtual_W90':w,'fixed_aperture_profile':p}
    audit={'status':'PILOT_FIXED_WIDTH_ONLY_NOT_ACCEPTANCE',
        'operator_manifest_path':str(args.operator_manifest),'operator_manifest_sha256':opsha,
        'pixel_semantics':'W90 uses the unmasked local virtual ROI map; signal profile uses the detector-active map (virtual map multiplied by active_mask), with no renormalization.',
        'p401':rows['p401'],'p601':rows['p601'],
        'common_center_crop_601_to_401':{'offset_px':k,
            'virtual':diff(a['virtual'],b['virtual'][k:k+a['virtual'].shape[0],k:k+a['virtual'].shape[1]]),
            'active':diff(a['active'],b['active'][k:k+a['active'].shape[0],k:k+a['active'].shape[1]]),
            'p401_virtual_power_share_of_p601':float(a['virtual'].sum()/b['virtual'].sum())},
        'pilot_width_um':width,
        'pilot_rule':'max(p401 local-ROI W90, p601 local-ROI W90), applied identically to both active detector maps.',
        'limitations':['only one f5/200nm/m110 anchor; branch calibration schedule is incomplete',
            'W90 values are within finite local ROIs and are not full-plane converged',
            'sensor-edge clipping is severe at this anchor',
            'pupil quadrature and pixel subpixel quadrature convergence remain open']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(args.output),'output_sha256':sha(args.output),
        'status':audit['status'],'operator_sha256':opsha,'W90_p401_um':wa['W90_um'],
        'W90_p601_um':wb['W90_um'],'pilot_width_um':width,
        'FWHM_p401_nm':pa['fwhm']['fwhm_nm'],'FWHM_p601_nm':pb['fwhm']['fwhm_nm'],
        'common_active_mismatches':audit['common_center_crop_601_to_401']['active']['exact_mismatch_count'],
        'common_virtual_mismatches':audit['common_center_crop_601_to_401']['virtual']['exact_mismatch_count']}))
if __name__=='__main__': main()

