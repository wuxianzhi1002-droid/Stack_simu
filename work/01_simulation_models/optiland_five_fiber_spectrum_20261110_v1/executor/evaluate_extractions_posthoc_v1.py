from pathlib import Path
import json,csv
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path.cwd(); E=ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/executor'; CAL=E/'calibration'; FIG=E/'figures'; CP=E/'checkpoints'; B=json.loads((ROOT/'work/01_simulation_models/optiland_five_fiber_spectrum_20261110_v1/dispatch/frozen_baseline_v1.json').read_text(encoding='utf-8')); S0=float(B['source_power']['S0_per_full_fiber_W_per_nm']); BIN=.01; amps=np.array([.6,.8,1,1.2,1.4])
def read(tag,fi):
 a=np.genfromtxt(CAL/f'extracted_fiber{fi}_{tag}.csv',delimiter=',',names=True,encoding='utf-8'); return a
stats=[]; series={};
for tag,targets in [('coarse005_v5',np.full(5,S0)),('science0025_v5',np.full(5,S0)),('amplitude_tagged005_v5',S0*amps)]:
 for fi in range(1,6):
  a=read(tag,fi); y=a['spectral_power_density_W_per_nm']; v=a['valid_flag']>0; solved=np.isfinite(y); tgt=targets[fi-1]; rel=y[solved]/tgt-1; relv=y[v]/tgt-1; lam=a['lambda_nm']; inner=solved&(lam>=200.1)&(lam<=599.9); relin=y[inner]/tgt-1; cond=a['mixing_condition_number'];
  row={'tag':tag,'fiber_id':fi,'target_PSD_W_per_nm_posthoc':float(tgt),'valid_bins':int(v.sum()),'solved_bins':int(solved.sum()),'valid_fraction':float(v.mean()),'rms_relative_error_all_solved':float(np.sqrt(np.mean(rel**2))) if len(rel) else None,'max_abs_relative_error_all_solved':float(np.max(np.abs(rel))) if len(rel) else None,'q95_abs_relative_error_all_solved':float(np.quantile(np.abs(rel),.95)) if len(rel) else None,'rms_relative_error_condition_valid':float(np.sqrt(np.mean(relv**2))) if len(relv) else None,'max_abs_relative_error_condition_valid':float(np.max(np.abs(relv))) if len(relv) else None,'rms_relative_error_inner_200p1_599p9_all_solved':float(np.sqrt(np.mean(relin**2))) if len(relin) else None,'integrated_valid_power_W':float(np.nansum(np.where(v,y,np.nan))*BIN),'integrated_full_diagnostic_power_W':float(np.nansum(y)*BIN),'negative_solved_bins':int(np.sum(solved&(y<0))),'worst_lambda_nm':float(lam[np.nanargmax(np.abs(y/tgt-1))]) if solved.any() else None,'worst_cond':float(np.nanmax(cond))}
  stats.append(row);series[(tag,fi)]=(lam,y,v,tgt)
compare=[]
for fi in range(1,6):
 a=series[('coarse005_v5',fi)];b=series[('science0025_v5',fi)];mask=a[2]&b[2]&np.isfinite(a[1])&np.isfinite(b[1]);d=b[1][mask]/a[1][mask]-1
 compare.append({'fiber_id':fi,'common_valid_bins':int(mask.sum()),'rms_fine_vs_coarse_relative_difference':float(np.sqrt(np.mean(d*d))) if len(d) else None,'max_abs_fine_vs_coarse_relative_difference':float(np.max(np.abs(d))) if len(d) else None})
amp_diag=[]
for fi in range(1,6):
 q=next(r for r in stats if r['tag']=='amplitude_tagged005_v5' and r['fiber_id']==fi); amp_diag.append({'fiber_id':fi,'expected_amplitude_factor':float(amps[fi-1]),'median_recovered_over_true':float(q['target_PSD_W_per_nm_posthoc']/S0),'median_recovered_relative_to_expected':None if q['rms_relative_error_all_solved'] is None else None,'rms_relative_error':q['rms_relative_error_all_solved'],'valid_fraction':q['valid_fraction']})
# Correct amplitude medians directly from spectra.
for r in amp_diag:
 lam,y,v,tgt=series[('amplitude_tagged005_v5',r['fiber_id'])]; r['median_recovered_amplitude_factor']=float(np.nanmedian(y[v])/S0) if v.any() else None;r['median_factor_error']=r['median_recovered_amplitude_factor']-r['expected_amplitude_factor'] if r['median_recovered_amplitude_factor'] is not None else None
# Plots: true-vs-recovered and relative error for the main fine grid.
fig,axs=plt.subplots(5,2,figsize=(15,12),sharex='col')
for fi in range(1,6):
 lam,y,v,tgt=series[('science0025_v5',fi)]; solved=np.isfinite(y); axs[fi-1,0].plot(lam[solved],y[solved]/S0,lw=.5);axs[fi-1,0].axhline(1,color='k',lw=.6);axs[fi-1,0].set_ylabel(f'Fiber {fi} ratio');axs[fi-1,1].plot(lam[solved],y[solved]/S0-1,lw=.5);axs[fi-1,1].axhline(0,color='k',lw=.6);axs[fi-1,1].axhline(.01,color='r',lw=.4);axs[fi-1,1].axhline(-.01,color='r',lw=.4)
axs[-1,0].set_xlabel('Wavelength (nm)');axs[-1,1].set_xlabel('Wavelength (nm)');axs[0,0].set_title('Recovered / known flat input');axs[0,1].set_title('Relative error');fig.tight_layout();fig.savefig(FIG/'posthoc_truth_error_science0025_v1.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,5));ax.plot(amps,[r['median_recovered_amplitude_factor'] for r in amp_diag],'o-',label='recovered');ax.plot(amps,amps,'k--',label='target');ax.set_xlabel('Target amplitude factor');ax.set_ylabel('Recovered median factor');ax.legend();ax.set_title('Post-hoc fiber amplitude-label diagnostic');fig.tight_layout();fig.savefig(FIG/'posthoc_amplitude_tag_diagnostic_v1.png',dpi=160);plt.close(fig)
summary={'task_id':B['task_id'],'status':'PASS_COARSE_FINE_NUMERICAL_CHECK' if max((x['rms_relative_error_all_solved'] or 1) for x in stats if x['tag']=='science0025_v5')<.02 else 'EXTRACTION_ACCURACY_FAIL','truth_usage':'This evaluator only; the blind extraction program does not load the source PSD or amplitude labels.','source_truth_PSD_W_per_nm':S0,'condition_valid_gate':1e3,'per_fiber_results':stats,'coarse_fine_comparison':compare,'amplitude_label_diagnostic':amp_diag,'scope':'Post-hoc synthetic truth comparison; not resolution, detector PSF, or experimental validation.'}
(CP/'posthoc_extraction_evaluation_v1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(json.dumps(summary,ensure_ascii=False))
