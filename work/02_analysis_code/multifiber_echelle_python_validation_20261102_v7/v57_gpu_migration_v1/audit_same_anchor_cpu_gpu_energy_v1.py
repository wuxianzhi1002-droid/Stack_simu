from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def main():
    ap=argparse.ArgumentParser(description='Independent energy bookkeeping audit for one matched CPU/GPU response node.')
    ap.add_argument('--cpu-npz',required=True); ap.add_argument('--gpu-npz',required=True); ap.add_argument('--pixel-area-um2',type=float,default=81.0); ap.add_argument('--output',required=True)
    a=ap.parse_args(); cp=Path(a.cpu_npz); gp=Path(a.gpu_npz)
    with np.load(cp) as z:
        pc=np.asarray(z['pixel_map'],np.float64); yc=np.asarray(z['profile'],np.float64); xc=np.asarray(z['profile_x_um'],np.float64)
    with np.load(gp) as z:
        pg=np.asarray(z['pixel_map'],np.float64); yg=np.asarray(z['profile'],np.float64); xg=np.asarray(z['profile_x_um'],np.float64)
    if pc.shape!=pg.shape or yc.shape!=yg.shape or not np.allclose(xc,xg,rtol=0,atol=1e-10): raise SystemExit('array shape/profile-axis mismatch')
    ec=float(np.sum(pc,dtype=np.float64)*a.pixel_area_um2); eg=float(np.sum(pg,dtype=np.float64)*a.pixel_area_um2)
    yc_sum=float(np.sum(yc,dtype=np.float64)); yg_sum=float(np.sum(yg,dtype=np.float64))
    r={'status':'ENERGY_BOOKKEEPING_ONLY_NOT_ACCEPTANCE','pixel_map_shape':list(pc.shape),'profile_bins':len(yc),'pixel_area_um2':a.pixel_area_um2,'cpu_pixel_integrated_energy_roi':ec,'gpu_pixel_integrated_energy_roi':eg,'pixel_energy_abs_delta':abs(ec-eg),'pixel_energy_relative_delta':abs(ec-eg)/max(abs(ec),1e-300),'cpu_profile_energy_roi':yc_sum,'gpu_profile_energy_roi':yg_sum,'profile_energy_abs_delta':abs(yc_sum-yg_sum),'profile_energy_relative_delta':abs(yc_sum-yg_sum)/max(abs(yc_sum),1e-300),'cpu_profile_vs_pixel_energy_relative_residual':abs(yc_sum-ec)/max(abs(ec),1e-300),'gpu_profile_vs_pixel_energy_relative_residual':abs(yg_sum-eg)/max(abs(eg),1e-300),'pixel_map_max_abs_delta':float(np.max(np.abs(pc-pg))),'profile_max_abs_delta':float(np.max(np.abs(yc-yg))),'cpu_npz_sha256':sha(cp),'gpu_npz_sha256':sha(gp),'important_limit':'ROI energy is cropped 401x401 captured power and cannot bound total response or EE90 outside the ROI.'}
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(r,ensure_ascii=False,indent=2)); print('output_sha256',sha(out))
if __name__=='__main__': main()
