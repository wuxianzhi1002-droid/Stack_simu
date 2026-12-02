from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()

def main():
    ap=argparse.ArgumentParser(description='Compare p101 maps with the centered 101x101 crop of p201 for common completed source nodes.')
    ap.add_argument('--base',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    v1=args.base/'v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/checkpoint.json'
    v2=args.base/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/checkpoint.json'
    b1=v1.read_bytes(); b2=v2.read_bytes()
    d1=json.loads(b1); d2=json.loads(b2)
    m1=d1['metadata']; m2=d2['metadata']
    # Strict shared binding and sensor grid checks; ROI size and runner identity are expected to differ.
    shared=['fiber','wavelength_nm','order','core_nodes_source','core_nodes_total','physical_fiber_center_mm','detector_active_shape','pixel_pitch_um','pixel_area_um2','pixel_center_indices','dispersion_vector_local','cross_dispersion_vector_local','coarse_detector_center_local_mm','dispersion_um_per_nm','independent_calibration_wavelengths_nm','calibration_wavelength_step_nm','target_wavelength_excluded_from_fit','calibration_center_holdout_residual_um','fit_pupil_grid','propagation_pupil_grid','pupil_model']
    mismatches={k:{'p101':m1.get(k),'p201':m2.get(k)} for k in shared if m1.get(k)!=m2.get(k)}
    if mismatches: raise RuntimeError('physics/sensor binding differs: '+json.dumps(mismatches,ensure_ascii=False))
    if m1['fixed_roi_pixel_shape'] != [101,101] or m2['fixed_roi_pixel_shape'] != [201,201]:
        raise RuntimeError('unexpected ROI shapes')
    r1={int(x['node']):np.asarray(x['pixel_map'],dtype=np.float64) for x in d1['node_results']}
    r2={int(x['node']):np.asarray(x['pixel_map'],dtype=np.float64) for x in d2['node_results']}
    common=sorted(set(r1)&set(r2))
    rows=[]
    for node in common:
        a=r1[node]; b=r2[node]
        if a.shape!=(101,101) or b.shape!=(201,201): raise RuntimeError(f'node {node}: shape mismatch {a.shape}/{b.shape}')
        c=b[50:151,50:151]
        delta=c-a
        sa=float(np.sum(a,dtype=np.float64)); sc=float(np.sum(c,dtype=np.float64)); sb=float(np.sum(b,dtype=np.float64))
        rows.append({'node':node,'p101_sum':sa,'p201_center_crop_sum':sc,'p201_total_sum':sb,
          'crop_to_p101_energy_ratio':sc/sa if sa else None,'p201_center_crop_to_full_ratio':sc/sb if sb else None,
          'p201_outside_p101_crop_fraction':(sb-sc)/sb if sb else None,
          'max_abs_pixel_delta':float(np.max(np.abs(delta))),
          'rms_pixel_delta':float(np.sqrt(np.mean(delta*delta))),
          'max_abs_delta_over_node_peak':float(np.max(np.abs(delta))/max(float(np.max(np.abs(a))),1e-300)),
          'allclose_rtol_1e-12_atol_1e-12':bool(np.allclose(a,c,rtol=1e-12,atol=1e-12)),
          'p101_perimeter_fraction':float((a[0].sum()+a[-1].sum()+a[1:-1,0].sum()+a[1:-1,-1].sum())/sa) if sa else None,
          'p201_perimeter_fraction':float((b[0].sum()+b[-1].sum()+b[1:-1,0].sum()+b[1:-1,-1].sum())/sb) if sb else None})
    summary={'schema':'v57-nested-roi-pixel-map-audit-v1','classification':'PARTIAL_COMMON_NODE_AUDIT' if len(common)<37 else 'FULL_COMMON_NODE_AUDIT',
      'scope':'f5 400nm m56; p101 versus centered p201 crop; pixel intensity nesting check only; not W90/FWHM acceptance',
      'inputs':{'p101_checkpoint':str(v1),'p101_checkpoint_sha256':sha_bytes(b1),'p201_checkpoint':str(v2),'p201_checkpoint_sha256':sha_bytes(b2),
        'p101_completed_nodes':sorted(r1),'p201_completed_nodes':sorted(r2),'common_nodes':common,
        'roi_shapes':[m1['fixed_roi_pixel_shape'],m2['fixed_roi_pixel_shape']],'p201_crop_slice':'[50:151,50:151]'},
      'shared_binding_mismatch_count':len(mismatches),'shared_binding_mismatches':mismatches,
      'aggregate':{'n_common_nodes':len(common),'mean_p101_perimeter_fraction':float(np.mean([x['p101_perimeter_fraction'] for x in rows])) if rows else None,
        'mean_p201_perimeter_fraction':float(np.mean([x['p201_perimeter_fraction'] for x in rows])) if rows else None,
        'mean_p201_outside_p101_crop_fraction':float(np.mean([x['p201_outside_p101_crop_fraction'] for x in rows])) if rows else None,
        'max_pixel_delta_over_peak':float(max((x['max_abs_delta_over_node_peak'] for x in rows),default=0)),
        'all_nodes_crop_equal_within_1e-12':bool(rows) and all(x['allclose_rtol_1e-12_atol_1e-12'] for x in rows)},
      'per_node':rows,'limitations':['p201 may be partial; rerun against its completed immutable checkpoint for all 37 nodes','pixel-map agreement only validates nested ROI coordinate/evaluation consistency, not physical ROI convergence','pixel-map sums use same saved response arrays; no W90 freeze or FWHM acceptance implied','no renormalization applied']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(args.output),'output_sha256':sha_bytes(args.output.read_bytes()),'status':summary['classification'],'common_nodes':len(common),'max_pixel_delta_over_peak':summary['aggregate']['max_pixel_delta_over_peak'],'mean_outside_fraction':summary['aggregate']['mean_p201_outside_p101_crop_fraction']},ensure_ascii=False))
if __name__=='__main__': main()
