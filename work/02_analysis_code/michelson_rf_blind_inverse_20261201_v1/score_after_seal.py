"""Truth scoring is separate and refuses to run before all blind fits are sealed."""
import json,hashlib,csv
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from forward_model import Dataset,reflect
R=Path(__file__).resolve().parents[3];B=R/'work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1';D=B/'run_v2';cases=['wedge_full','parallel_full','wedge_cut'];files=[D/c/'sealed_fit.json' for c in cases]
if not all(p.exists() for p in files):raise SystemExit('All three sealed fits required; truth scoring not started')
hashes={p.parent.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files};(D/'pre_score_sealed_hashes.json').write_text(json.dumps(hashes,indent=2));fits={p.parent.name:json.loads(p.read_text()) for p in files}
# The model geometry is opened only AFTER the prior independent sealed-hash file.
geometry=json.loads((R/'work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/geometry_alignment.json').read_text());truth=geometry['case'];truth_u=np.array([truth['gap_um'],truth['beta_x_deg'],truth['beta_y_deg'],*truth['film_nm']]);rows=[]
for c in cases:
 f=fits[c];u=np.array(f['parameters']);src=B/('observation_parallel_aligned.npz' if c=='parallel_full' else 'observation_wedge.npz');band=(220.,580.) if c=='wedge_cut' else (200.,600.);d=Dataset(src,band=band,stride=1);pred=-d.standard*reflect(d.w,u);res=pred-d.sample;np.savez_compressed(D/c/'fit_full_grid.npz',wavelength_nm=d.w,frequency_per_mm=1e6/d.w,sample_fft=d.sample,standard_fft=d.standard,predicted_sample_fft=pred,residual_fft=res,sigma_fixed=d.sigma);rr={'case':c,'L_fit_um':u[0],'L_error_nm':(u[0]-truth_u[0])*1000,'beta_x_fit_deg':u[1],'beta_y_fit_deg':u[2],'film_nm':u[3:].tolist(),'native_weighted_objective':f['native_objective'],'n_local_candidates':f['n_local_candidates'],'nfev_final':f['nfev'],'success':f['success'],'full_native_points_per_roi':len(d.w),'FFT_residual_abs_rms':float(np.sqrt(np.mean(abs(res)**2))),'relative_residual_L2':float(np.linalg.norm(res)/np.linalg.norm(d.sample))};rows.append(rr)
 fig,ax=plt.subplots(5,2,figsize=(12,12),sharex=True)
 for j in range(5):
  t=slice(None,None,max(1,len(d.w)//2500));ax[j,0].plot(d.w[t],d.sample[j,t].real,lw=.45,label='observation');ax[j,0].plot(d.w[t],pred[j,t].real,lw=.45,label='fit');ax[j,1].plot(d.w[t],res[j,t].real/d.sigma[j],lw=.45,label='real');ax[j,1].plot(d.w[t],res[j,t].imag/d.sigma[j],lw=.45,label='imag');ax[j,0].set_ylabel(f'ROI {j}');ax[j,1].set_ylabel('residual / σ')
 ax[0,0].legend();ax[0,1].legend();ax[0,0].set_title('sample FFT real, raw units');ax[0,1].set_title('complex residual, fixed quadrature σ');ax[-1,0].set_xlabel('Wavelength (nm)');ax[-1,1].set_xlabel('Wavelength (nm)');fig.suptitle(c+' — native-grid fit (plotted decimation)',fontsize=13);fig.tight_layout();fig.savefig(D/c/'five_roi_fit_residual.png',dpi=150);plt.close(fig)
(D/'scored_results.json').write_text(json.dumps({'truth_source':'geometry_alignment.json case (read after all sealed hashes)','truth_parameters':truth_u.tolist(),'scoring':'L_error_nm=(L_fit_um-gap_um)*1000; not experimental accuracy','rows':rows},indent=2));
with (D/'comparison.csv').open('w',newline='',encoding='utf8') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
fig,ax=plt.subplots(figsize=(8,4));ax.bar([0,1,2],[r['L_error_nm'] for r in rows]);ax.set_xticks([0,1,2],['wedge 200–600','parallel 200–600','wedge 220–580']);ax.axhline(0,color='k',lw=.8);ax.set_ylabel('L estimate minus known geometry (nm)');fig.tight_layout();fig.savefig(D/'gap_bias_comparison.png',dpi=150);print(json.dumps(rows,indent=2))
