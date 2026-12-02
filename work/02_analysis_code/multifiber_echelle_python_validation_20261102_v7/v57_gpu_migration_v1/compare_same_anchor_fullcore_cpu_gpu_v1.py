from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def fwhm(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); pk=int(np.argmax(y)); h=float(y[pk]/2)
    L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
    R=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
    if L is None or R is None: return {'fwhm_um':None,'left_um':None,'right_um':None,'peak_index':pk}
    xl=float(x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]))
    xr=float(x[R]+(y[R]-h)*(x[R+1]-x[R])/(y[R]-y[R+1]))
    return {'fwhm_um':xr-xl,'left_um':xl,'right_um':xr,'peak_index':pk}
def load(d):
    d=Path(d); cp=json.loads((d/'checkpoint.json').read_text(encoding='utf-8')); rs=json.loads((d/'result.json').read_text(encoding='utf-8'))
    return d,cp,rs,cp['metadata']
def main():
    ap=argparse.ArgumentParser(description='Same-runner CPU/GPU full-core direct-RS map/profile closure; FWHM is diagnostic only.')
    ap.add_argument('--cpu-dir',required=True); ap.add_argument('--gpu-dir',required=True); ap.add_argument('--output',required=True); ap.add_argument('--expected-node',type=int,default=None)
    a=ap.parse_args(); cd,cc,cr,cm=load(a.cpu_dir); gd,gc,gr,gm=load(a.gpu_dir)
    stable=('fiber','wavelength_nm','order','core_nodes_total','pixel_pitch_um','pixel_area_um2','pixel_center_indices','fixed_roi_pixel_shape','requested_roi_pixel_shape','subpixel_gauss_order','dispersion_vector_local','dispersion_um_per_nm','independent_calibration_wavelengths_nm','calibration_wavelength_step_nm','target_wavelength_excluded_from_fit','calibration_center_holdout_residual_um','fit_pupil_grid','propagation_pupil_grid','pupil_model','fixed_operator','input_sha256','operator_manifest_sha256')
    diffs={k:{'cpu':cm.get(k),'gpu':gm.get(k)} for k in stable if cm.get(k)!=gm.get(k)}
    cn=sorted(int(x) for x in cc['completed_nodes']); gn=sorted(int(x) for x in gc['completed_nodes'])
    if diffs: raise SystemExit('Scientific metadata mismatch: '+json.dumps(diffs,ensure_ascii=False))
    if cn!=gn: raise SystemExit(f'Completed node mismatch cpu={cn} gpu={gn}')
    if a.expected_node is not None and cn!=[a.expected_node]: raise SystemExit(f'Expected only node {a.expected_node}, got {cn}')
    if a.expected_node is None and (len(cn)!=37 or cn!=list(range(1,38))): raise SystemExit('Full-core mode requires nodes 1..37; pass --expected-node for one-node closure.')
    rows=[]
    for n in cn:
        cp=cd/f'node_{n:02d}.npz'; gp=gd/f'node_{n:02d}.npz'
        with np.load(cp) as x, np.load(gp) as y:
            p0=np.asarray(x['pixel_map'],np.float64); p1=np.asarray(y['pixel_map'],np.float64)
            q0=np.asarray(x['profile'],np.float64); q1=np.asarray(y['profile'],np.float64)
            x0=np.asarray(x['profile_x_um'],np.float64); x1=np.asarray(y['profile_x_um'],np.float64)
            ix0=np.asarray(x['pixel_x_index']); ix1=np.asarray(y['pixel_x_index']); iy0=np.asarray(x['pixel_y_index']); iy1=np.asarray(y['pixel_y_index'])
        if p0.shape!=p1.shape or q0.shape!=q1.shape or not np.array_equal(ix0,ix1) or not np.array_equal(iy0,iy1) or not np.allclose(x0,x1,rtol=0,atol=1e-10): raise SystemExit(f'Grid mismatch at node {n}')
        dp=np.abs(p0-p1); dq=np.abs(q0-q1); pp=max(float(np.max(np.abs(p0))),1e-300); qp=max(float(np.max(np.abs(q0))),1e-300); mask=np.abs(q0)>1e-8*qp
        f0=fwhm(x0,q0); f1=fwhm(x1,q1); dnm=None
        if f0['fwhm_um'] is not None and f1['fwhm_um'] is not None: dnm=abs(f0['fwhm_um']-f1['fwhm_um'])/float(cm['dispersion_um_per_nm'])
        rows.append({'node':n,'cpu_npz_sha256':sha(cp),'gpu_npz_sha256':sha(gp),'pixel_shape':list(p0.shape),'pixel_max_relative_peak':float(dp.max()/pp),'pixel_rmse_relative_peak':float(np.sqrt(np.mean(dp**2))/pp),'profile_max_relative_mask':float(np.max(dq[mask]/np.maximum(np.abs(q0[mask]),1e-300))) if mask.any() else None,'profile_rmse_relative_peak':float(np.sqrt(np.mean(dq**2))/qp),'profile_axis_max_delta_um':float(np.max(np.abs(x0-x1))),'cpu_projection_fwhm_diagnostic_nm':None if f0['fwhm_um'] is None else f0['fwhm_um']/float(cm['dispersion_um_per_nm']),'gpu_projection_fwhm_diagnostic_nm':None if f1['fwhm_um'] is None else f1['fwhm_um']/float(gm['dispersion_um_per_nm']),'projection_fwhm_delta_nm_diagnostic':dnm})
    summary={'status':'CPU_GPU_SAME_ANCHOR_PIXELMAP_PROFILE_COMPARISON','acceptance':False,'note':'This only qualifies backend semantic closure for the bound anchor/grid. Projection FWHM is diagnostic, not the frozen W90 extraction or instrument resolution.','cpu_dir':str(cd),'gpu_dir':str(gd),'input_sha256':cm['input_sha256'],'operator_manifest_sha256':cm['operator_manifest_sha256'],'fiber':cm['fiber'],'wavelength_nm':cm['wavelength_nm'],'order':cm['order'],'requested_roi_pixel_shape':cm['requested_roi_pixel_shape'],'propagation_pupil_grid':cm['propagation_pupil_grid'],'nodes':cn,'n_nodes':len(cn),'node_max_pixel_relative_peak':max(r['pixel_max_relative_peak'] for r in rows),'node_max_profile_relative_mask':max((r['profile_max_relative_mask'] or 0) for r in rows),'node_max_projection_fwhm_delta_nm_diagnostic':max((r['projection_fwhm_delta_nm_diagnostic'] or 0) for r in rows),'cpu_checkpoint_sha256':sha(cd/'checkpoint.json'),'gpu_checkpoint_sha256':sha(gd/'checkpoint.json'),'cpu_result_sha256':sha(cd/'result.json'),'gpu_result_sha256':sha(gd/'result.json'),'node_rows':rows}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='node_rows'},ensure_ascii=False,indent=2)); print('output_sha256',sha(out))
if __name__=='__main__': main()
