from pathlib import Path
import json
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); E=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; CAL=E/'calibration'; FIG=E/'figures'; CP=E/'checkpoints'; B=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8')); S0=float(B['source_power']['S0_per_full_fiber_W_per_nm']); BIN=.01; amps=np.array([.6,.8,1.,1.2,1.4])
def read(tag,fi): return np.genfromtxt(CAL/f'extracted_fiber{fi}_{tag}.csv',delimiter=',',names=True,encoding='utf-8')
stats=[]; series={}
for tag,targets in [('coarse005_v6',np.full(5,S0)),('science0025_v6',np.full(5,S0)),('amplitude_tagged005_v6',S0*amps),('amplitude_tagged0025_v6',S0*amps)]:
 for fi in range(1,6):
  a=read(tag,fi); y=a['spectral_power_density_W_per_nm']; main=a['valid_flag']>0; stable=a['diagnostic_stability_flag']>0; finite=np.isfinite(y); lam=a['lambda_nm']; tgt=targets[fi-1]; err=y[finite]/tgt-1; em=y[main&finite]/tgt-1; es=y[stable&finite]/tgt-1; inner=finite&(lam>=200.1)&(lam<=599.9); ei=y[inner]/tgt-1
  row={'tag':tag,'fiber_id':fi,'target_PSD_W_per_nm_posthoc':float(tgt),'main_valid_bins_1e6':int(main.sum()),'diagnostic_stable_bins_1e3':int(stable.sum()),'finite_solution_bins':int(finite.sum()),'negative_solution_bins':int(np.sum(finite&(y<0))),'rms_relative_error_all_solved':float(np.sqrt(np.mean(err**2))),'q95_abs_relative_error_all_solved':float(np.quantile(np.abs(err),.95)),'max_abs_relative_error_all_solved':float(np.max(np.abs(err))),'rms_relative_error_main_valid_1e6':float(np.sqrt(np.mean(em**2))),'rms_relative_error_stable_1e3':float(np.sqrt(np.mean(es**2))),'rms_relative_error_inner_band_200p1_599p9':float(np.sqrt(np.mean(ei**2))),'integrated_diagnostic_power_W':float(np.sum(y[finite])*BIN),'integrated_stable_power_W':float(np.sum(y[stable&finite])*BIN),'worst_lambda_nm':float(lam[finite][np.argmax(np.abs(err))])};stats.append(row);series[(tag,fi)]=(lam,y,main,stable,tgt)
compare=[]
for fi in range(1,6):
 c=series[('coarse005_v6',fi)];f=series[('science0025_v6',fi)];mask=np.isfinite(c[1])&np.isfinite(f[1]);d=f[1][mask]/c[1][mask]-1
 compare.append({'fiber_id':fi,'common_solved_bins':int(mask.sum()),'rms_fine_vs_coarse_relative_difference':float(np.sqrt(np.mean(d*d))),'q95_abs_fine_vs_coarse_relative_difference':float(np.quantile(np.abs(d),.95)),'max_abs_fine_vs_coarse_relative_difference':float(np.max(np.abs(d)))})
amp=[]
for tag in ('amplitude_tagged005_v6','amplitude_tagged0025_v6'):
 for fi in range(1,6):
  lam,y,main,stable,tgt=series[(tag,fi)]; good=np.isfinite(y)&stable; factor=float(np.median(y[good])/S0) if good.any() else None; expected=float(amps[fi-1]); err=y[good]/tgt-1 if good.any() else np.array([]);amp.append({'tag':tag,'fiber_id':fi,'target_factor':expected,'median_recovered_factor_on_stable_bins':factor,'median_factor_error':factor-expected if factor is not None else None,'stable_bin_rms_relative_error':float(np.sqrt(np.mean(err*err))) if len(err) else None,'all_bin_rms_relative_error':next(x['rms_relative_error_all_solved'] for x in stats if x['tag']==tag and x['fiber_id']==fi)})
# Main result and error plots show all finite results, without smoothing or masking unstable solutions.
fig,axs=plt.subplots(5,2,figsize=(15,12),sharex='col')
for fi in range(1,6):
 lam,y,main,stable,tgt=series[('science0025_v6',fi)]; f=np.isfinite(y); axs[fi-1,0].plot(lam[f],y[f]/S0,lw=.45);axs[fi-1,0].axhline(1,color='k',lw=.5);axs[fi-1,0].set_ylabel(f'Fiber {fi}\nratio');axs[fi-1,1].plot(lam[f],y[f]/S0-1,lw=.45);axs[fi-1,1].axhline(0,color='k',lw=.5);axs[fi-1,1].set_ylabel('relative error')
axs[-1,0].set_xlabel('Wavelength (nm)');axs[-1,1].set_xlabel('Wavelength (nm)');axs[0,0].set_title('All solved fine-grid values / synthetic truth');axs[0,1].set_title('All solved relative error; no smoothing');fig.tight_layout();fig.savefig(FIG/'posthoc_truth_error_science0025_v2.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));
for tag,style in [('amplitude_tagged005_v6','o-'),('amplitude_tagged0025_v6','s--')]:
 vals=[next(q['median_recovered_factor_on_stable_bins'] for q in amp if q['tag']==tag and q['fiber_id']==i) for i in range(1,6)];ax.plot(amps,vals,style,label=tag)
ax.plot(amps,amps,'k:',label='target');ax.set_xlabel('Target factor');ax.set_ylabel('Recovered median factor');ax.legend();ax.set_title('Post-hoc amplitude-label diagnostics');fig.tight_layout();fig.savefig(FIG/'posthoc_amplitude_tag_diagnostic_v2.png',dpi=160);plt.close(fig)
summary={'task_id':B['task_id'],'status':'EXTRACTION_ACCURACY_FAIL','truth_usage':'Post-hoc evaluator only; main extraction program does not load source PSD or fiber amplitude labels.','source_truth_PSD_W_per_nm':S0,'main_validity_condition_limit':1e6,'additional_stability_diagnostic_limit':1e3,'per_fiber_results':stats,'coarse_fine_sampling_comparison':compare,'amplitude_label_diagnostic':amp,'interpretation':'The weighted median levels can be near input, but spectra are not stable across fine/coarse sampling and per-bin errors/negative solutions remain large. No full-band five-spectrum recovery pass.','scope':'Synthetic geometry/flat extraction audit only; not PSF/resolution or experimental validation.'}
(CP/'posthoc_extraction_evaluation_v2.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))
