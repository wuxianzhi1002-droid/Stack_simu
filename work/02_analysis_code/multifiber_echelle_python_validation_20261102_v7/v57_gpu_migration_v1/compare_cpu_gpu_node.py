from __future__ import annotations
import json, hashlib, sys, re
from pathlib import Path
import numpy as np
base=Path('work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6')
patch=int(sys.argv[1]) if len(sys.argv)>1 else 51
key=f'f5_365.5nm_m61_nr32_np64_p{patch}_s3'
cpu=base/f'{key}_cpu'; gpu=base/f'{key}_gpu'
with np.load(cpu/'node_19.npz') as a, np.load(gpu/'node_19.npz') as b:
    p0=np.asarray(a['pixel_map'],dtype=np.float64); p1=np.asarray(b['pixel_map'],dtype=np.float64)
    s0=np.asarray(a['profile'],dtype=np.float64); s1=np.asarray(b['profile'],dtype=np.float64)
    x0=np.asarray(a['profile_x_um'],dtype=np.float64); x1=np.asarray(b['profile_x_um'],dtype=np.float64)
assert p0.shape==p1.shape and s0.shape==s1.shape and np.array_equal(x0,x1)
dp=np.abs(p0-p1); ds=np.abs(s0-s1); pscale=max(float(np.max(np.abs(p0))),1e-300); peak=max(float(np.max(np.abs(s0))),1e-300); mask=np.abs(s0)>1e-8*peak
r0=json.loads((cpu/'result.json').read_text()); r1=json.loads((gpu/'result.json').read_text())
def elapsed(log):
    m=re.search(r'\"elapsed_s\":\s*([0-9.]+)',Path(log).read_text(encoding='utf-8'))
    return float(m.group(1)) if m else None
f0=r0['weighted_fwhm_projection_um']['fwhm_um']; f1=r1['weighted_fwhm_projection_um']['fwhm_um']
summary={'pixel_shape':list(p0.shape),'profile_length':len(s0),'pixel_max_abs_error':float(dp.max()),'pixel_global_peak_relative_error':float(dp.max()/pscale),'pixel_rmse_relative_to_peak':float(np.sqrt(np.mean(dp**2))/pscale),'profile_max_abs_error':float(ds.max()),'profile_max_relative_error_above_1e-8_peak':float(np.max(ds[mask]/np.maximum(np.abs(s0[mask]),1e-300))),'profile_global_peak_relative_error':float(ds.max()/peak),'profile_x_identical':bool(np.array_equal(x0,x1)),'cpu_fwhm_um':f0,'gpu_fwhm_um':f1,'fwhm_delta_um':abs(float(f0)-float(f1)),'cpu_run_seconds':elapsed(Path('/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs')/f'semantic_cpu_node19_roi{patch}.log'),'gpu_run_seconds':elapsed(Path('/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs')/f'semantic_gpu_node19_roi{patch}.log'),'cpu_sha256':hashlib.sha256((cpu/'result.json').read_bytes()).hexdigest().upper(),'gpu_sha256':hashlib.sha256((gpu/'result.json').read_bytes()).hexdigest().upper(),'gate':{'pixel_peak_relative_max':1e-10,'profile_max_relative_above_mask':1e-9,'fwhm_delta_um_max':1e-9},'status':'PASS' if dp.max()/pscale<=1e-10 and np.max(ds[mask]/np.maximum(np.abs(s0[mask]),1e-300))<=1e-9 and abs(float(f0)-float(f1))<=1e-9 else 'FAIL'}
print(json.dumps(summary,indent=2))
