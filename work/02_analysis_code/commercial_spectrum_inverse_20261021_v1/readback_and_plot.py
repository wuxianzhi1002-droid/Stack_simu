"""Post-fit arrays only; never performs local optical computation or changes fitting inputs."""
import argparse,ast,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import HERE,ROOT,OUT,sha,save

def main(collection):
    run=collection/'output/run01'
    summary=json.loads((run/'summary.json').read_text(encoding='utf-8'))
    assert summary['stage']=='completed' and (collection/'exit_code.txt').read_text().strip()=='0'
    qualification=json.loads((run/'qualification.json').read_text(encoding='utf-8'));assert qualification['passed']
    # Freeze all inverse-output hashes BEFORE reading generating parameters for scoring.
    result=OUT/'readback_01';result.mkdir(exist_ok=False)
    save(result/'frozen_inverse_outputs.json',{p.name:sha(p) for p in sorted(run.iterdir()) if p.is_file()})
    with np.load(run/'joint_spectra.npz') as d,np.load(OUT/'data/observations.npz') as original:
        assert set(d.files)=={'wavelength_nm','observed','predicted','residual'}
        w=d['wavelength_nm'].copy();observed=d['observed'].copy();predicted=d['predicted'].copy();residual=d['residual'].copy()
        assert np.array_equal(w,original['wavelength_nm']) and np.array_equal(observed,original['spectra'])
        assert w.shape==(20001,) and observed.shape==predicted.shape==residual.shape==(5,20001)
        assert all(np.isfinite(x).all() and x.dtype==np.float64 for x in (w,observed,predicted,residual))
        assert np.array_equal(residual,predicted-observed)
        rmse=float(np.sqrt(np.mean(residual**2)));maximum=float(abs(residual).max())
        assert np.isclose(rmse,summary['best']['RMSE'],rtol=1e-12,atol=1e-14)
    source=ROOT/'work/02_analysis_code/commercial_optical_train_cloud_20261020_v5/config.json'
    generated=json.loads(source.read_text(encoding='utf-8'))['case']
    truth=np.array([generated['gap_um'],generated['beta_x_deg'],generated['beta_y_deg'],*generated['film_nm']])
    fitted=np.array(summary['best']['parameters']);error=fitted-truth
    low=np.array([95,-.05,-.05,20,1,30,30]);high=np.array([105,.05,.05,40,20,50,50])
    bounds_hit=(np.minimum(abs(fitted-low),abs(high-fitted))<1e-6*(high-low))
    rows=json.loads((run/'local_candidates.json').read_text(encoding='utf-8'))
    audit={'array_readback_pass':True,'observations_exact':True,'residual_closure_exact':True,
           'joint_spectra_sha256':sha(run/'joint_spectra.npz'),'qualification':qualification,
           'parameter_names':['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm'],
           'fitted':fitted.tolist(),'generating_parameters_postfit_only':truth.tolist(),'errors':error.tolist(),
           'generating_config_sha256_postfit_only':sha(source),'bounds_hit':bounds_hit.tolist(),
           'RMSE':rmse,'max_abs_residual':maximum,'ROI_RMSE':np.sqrt(np.mean(residual**2,axis=1)).tolist(),
           'ROI_max_abs':np.max(abs(residual),axis=1).tolist(),
           'residual_under_source_2e_5_comparison':maximum<2e-5,
           'source_quadrature_converged':False,'scientifically_qualified':False,
           'local_candidates':len(rows),'local_success_count':sum(r['success'] for r in rows),
           'timing':{k:summary[k] for k in ('total_seconds','setup_and_qualification_seconds','global_DE_seconds','local_fit_seconds')},
           'scope':'One seed, finite-budget approximate TMM inverse, deterministic engineering spectrum; NOT experimental accuracy or uniqueness'}
    save(result/'readback.json',audit)
    columns=[w]
    headers=['wavelength_nm']
    for i,label in enumerate(('C','Xm','Xp','Ym','Yp')):
        columns.extend((observed[i],predicted[i],residual[i]));headers.extend((label+'_observed',label+'_fitted',label+'_residual'))
    csv=result/'fitted_spectra.csv'
    np.savetxt(csv,np.column_stack(columns),delimiter=',',header=','.join(headers),comments='',fmt='%.17g')
    csv_data=np.loadtxt(csv,delimiter=',',skiprows=1)
    assert np.array_equal(csv_data,np.column_stack(columns))
    fig,axes=plt.subplots(3,1,figsize=(12,9),layout='constrained')
    axes[0].plot(w,observed[0],label='Engineering spectrum (C)',lw=.6)
    axes[0].plot(w,predicted[0],label='TMM approximate fit (C)',lw=.6,alpha=.8)
    axes[0].set(ylabel='Detected ratio',xlim=(200,600));axes[0].legend()
    mask=(w>=400)&(w<=402)
    axes[1].plot(w[mask],observed[0,mask],label='Observed',lw=1)
    axes[1].plot(w[mask],predicted[0,mask],label='Fit',lw=1)
    axes[1].set(ylabel='Detected ratio',xlim=(400,402));axes[1].legend()
    for i,label in enumerate(('C','X-','X+','Y-','Y+')):axes[2].plot(w,residual[i],label=label,lw=.55,alpha=.7)
    axes[2].set(xlabel='Wavelength (nm)',ylabel='Fit - observed',xlim=(200,600));axes[2].legend(ncol=5)
    fig.suptitle(f'Exploratory 7-parameter inverse | RMSE={rmse:.6g} | source quadrature NOT converged')
    fig.savefig(result/'inverse_spectra.png',dpi=180);plt.close(fig)
    print(json.dumps(audit,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collection',type=lambda s:__import__('pathlib').Path(s),required=True)
    main(p.parse_args().collection)
