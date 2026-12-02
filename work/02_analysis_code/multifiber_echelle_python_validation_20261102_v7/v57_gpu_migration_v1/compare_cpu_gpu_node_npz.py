from __future__ import annotations
import json
from pathlib import Path
import numpy as np
root=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6')
base='f5_365.5nm_m61_nr32_np64_p401_s3'
cpu=root/f'{base}_cpu/node_19.npz'; gpu=root/f'{base}_gpu/node_19.npz'
with np.load(cpu) as a, np.load(gpu) as b:
    p0=np.asarray(a['pixel_map'],dtype=np.float64); p1=np.asarray(b['pixel_map'],dtype=np.float64)
    y0=np.asarray(a['profile'],dtype=np.float64); y1=np.asarray(b['profile'],dtype=np.float64)
    x0=np.asarray(a['profile_x_um'],dtype=np.float64); x1=np.asarray(b['profile_x_um'],dtype=np.float64)
    ix0=np.asarray(a['pixel_x_index']); ix1=np.asarray(b['pixel_x_index']); iy0=np.asarray(a['pixel_y_index']); iy1=np.asarray(b['pixel_y_index'])
def fwhm(x,y):
    pk=int(np.argmax(y)); h=float(y[pk]/2)
    left=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None)
    right=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
    if left is None or right is None: return {'fwhm_um':None,'left_um':None,'right_um':None,'peak_index':pk}
    xl=float(x[left]+(h-y[left])*(x[left+1]-x[left])/(y[left+1]-y[left]))
    xr=float(x[right]+(y[right]-h)*(x[right+1]-x[right])/(y[right+1]-y[right]))
    return {'fwhm_um':xr-xl,'left_um':xl,'right_um':xr,'peak_index':pk}
assert p0.shape==p1.shape and y0.shape==y1.shape and np.max(np.abs(x0-x1))<=1e-8 and np.array_equal(ix0,ix1) and np.array_equal(iy0,iy1)
dp=np.abs(p0-p1); dy=np.abs(y0-y1); ppeak=max(float(np.max(np.abs(p0))),1e-300); ypeak=max(float(np.max(np.abs(y0))),1e-300); mask=np.abs(y0)>1e-8*ypeak
f0=fwhm(x0,y0); f1=fwhm(x1,y1); fd=abs(f0['fwhm_um']-f1['fwhm_um'])
summary={'cpu_npz_sha256':__import__('hashlib').sha256(cpu.read_bytes()).hexdigest().upper(),'gpu_npz_sha256':__import__('hashlib').sha256(gpu.read_bytes()).hexdigest().upper(),'pixel_shape':list(p0.shape),'profile_length':len(y0),'pixel_max_abs_error':float(dp.max()),'pixel_peak_relative_error':float(dp.max()/ppeak),'pixel_rmse_relative_to_peak':float(np.sqrt(np.mean(dp**2))/ppeak),'profile_max_abs_error':float(dy.max()),'profile_max_relative_error_above_1e-8_peak':float(np.max(dy[mask]/np.maximum(np.abs(y0[mask]),1e-300))),'profile_peak_relative_error':float(dy.max()/ypeak),'profile_x_max_abs_delta_um':float(np.max(np.abs(x0-x1))),'cpu_node_fwhm':f0,'gpu_node_fwhm':f1,'fwhm_delta_um':fd,'fwhm_delta_nm_at_5442p759_um_per_nm':fd/5442.759,'strict_semantic_gate_fwhm_um':1e-9,'strict_fwhm_gate_pass':bool(fd<=1e-9),'pixel_profile_gate_pass':bool(dp.max()/ppeak<=1e-10 and np.max(dy[mask]/np.maximum(np.abs(y0[mask]),1e-300))<=1e-9),'scientific_limit_delta_nm':0.001,'scientific_limit_equivalent_um_at_5442p759':5442.759*0.001,'status':'NUMERIC_PROFILE_CLOSURE_PASS_STRICT_FWHM_GATE_EXCEEDED' if dp.max()/ppeak<=1e-10 and np.max(dy[mask]/np.maximum(np.abs(y0[mask]),1e-300))<=1e-9 and fd>1e-9 else 'PASS' if dp.max()/ppeak<=1e-10 and np.max(dy[mask]/np.maximum(np.abs(y0[mask]),1e-300))<=1e-9 and fd<=1e-9 else 'FAIL'}
print(json.dumps(summary,indent=2))
