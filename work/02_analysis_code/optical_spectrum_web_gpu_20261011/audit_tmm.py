"""Audit persisted full-band TMM results; no forward simulation here."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/tmm_only_1688228'
truth=np.array([100.173,.0011,-.0007])
centers=np.array([[0,0],[-250,0],[250,0],[0,-250],[0,250]])
audit={}
arrays={}
for backend in ('gpu','cpu'):
    folder=OUT/backend
    if not (folder/'summary.json').exists():continue
    s=json.loads((folder/'summary.json').read_text())
    with np.load(folder/'joint_spectra.npz') as a: d={k:a[k].copy() for k in a.files}
    assert d['predicted'].shape==(5,20001)
    assert np.allclose(d['wavelength_nm'],np.linspace(200,600,20001),rtol=0,atol=1e-10)
    assert all(np.all(np.isfinite(v)) for v in d.values())
    assert np.array_equal(d['residual'],d['predicted']-d['observed'])
    rmse=float(np.sqrt(np.mean(d['residual']**2)))
    assert abs(rmse-s['joint']['RMSE'])<1e-14
    u=np.array(s['joint']['parameters'])
    height=lambda x:x[0]+centers@np.tan(np.deg2rad(x[1:]))
    rows=json.loads((folder/'search.json').read_text())['rows']
    audit[backend]=dict(summary=s,bias_gap_nm=float((u[0]-truth[0])*1000),
        bias_beta_deg=(u[1:]-truth[1:]).tolist(),roi_center_gap_bias_nm=((height(u)-height(truth))*1000).tolist(),
        per_roi_RMSE=np.sqrt(np.mean(d['residual']**2,axis=1)).tolist(),
        per_roi_max_abs=np.max(abs(d['residual']),axis=1).tolist(),
        optimizer_success_count=sum(bool(r['success']) for r in rows),shape=list(d['predicted'].shape))
    arrays[backend]=d
if 'cpu' in arrays:
    audit['comparison']=dict(prediction_max_abs=float(np.max(abs(arrays['cpu']['predicted']-arrays['gpu']['predicted']))),
        parameter_difference=(np.array(audit['cpu']['summary']['joint']['parameters'])-np.array(audit['gpu']['summary']['joint']['parameters'])).tolist(),
        compute_speedup=audit['cpu']['summary']['elapsed_seconds']/audit['gpu']['summary']['elapsed_seconds'])
d=arrays['gpu']; w=d['wavelength_nm']
fig,axes=plt.subplots(2,1,figsize=(11,7))
for i,label in enumerate(('C','X-','X+','Y-','Y+')):
    axes[0].plot(w,d['residual'][i],lw=.45,label=label)
    keep=(w>=399)&(w<=401)
    axes[1].plot(w[keep],d['residual'][i,keep],lw=1,label=label)
axes[0].legend(ncol=5); axes[0].set_title('TMM-only fit to full spatial observations: residuals')
for ax in axes:ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Predicted - observed');ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'tmm_residuals.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(11,4));keep=(w>=399)&(w<=401)
ax.plot(w[keep],d['observed'][0,keep],label='Full spatial observed / C',lw=2)
ax.plot(w[keep],d['predicted'][0,keep],'--',label='TMM-only predicted / C',lw=1.2)
ax.legend();ax.set_xlabel('Wavelength (nm)');ax.set_ylabel('Instrument spectrum');ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(OUT/'tmm_spectrum_zoom.png',dpi=160);plt.close(fig)
(OUT/'audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
