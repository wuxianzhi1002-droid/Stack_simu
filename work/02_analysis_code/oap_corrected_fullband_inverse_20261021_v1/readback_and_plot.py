"""Saved-array verification/figures only; never evaluates a new optical model.

Seal completed inverse outputs BEFORE reading generation settings for posterior
scoring. Keep unchanged physical/spectral convergence failures in the report.
"""
import argparse, hashlib, json, platform, sys
from pathlib import Path
import numpy as np
import scipy
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import HERE, OUT, sha, save, now

def main(collection, name):
    target=OUT/name;target.mkdir(exist_ok=False)
    output=collection/'output';inverse=output/'inverse_run01'
    assert (collection/'exit_code.txt').read_text().strip()=='0'
    stage=json.loads((output/'progress.json').read_text(encoding='utf-8'))
    assert stage['stage']=='completed' and stage['all_requested_finished']
    sealed={str(p.relative_to(collection)):sha(p) for p in sorted(inverse.rglob('*')) if p.is_file()}
    save(target/'frozen_inverse_outputs.json',{'time':now(),'files':sealed,'posterior_truth_not_read_yet':True})
    with np.load(inverse/'joint_spectra.npz',allow_pickle=False) as z:
        arrays={k:z[k].copy() for k in z.files}
    axis=arrays['wavelength_nm'];obs=arrays['observed'];pred=arrays['predicted'];res=arrays['residual']
    assert axis.shape==(20001,) and axis[0]==200 and axis[-1]==600
    assert np.max(abs(np.diff(axis)-.02))<1e-10
    assert all(a.dtype==np.float64 and np.isfinite(a).all() for a in arrays.values())
    assert obs.shape==pred.shape==res.shape==(5,20001)
    assert np.array_equal(res,pred-obs)
    with np.load(collection/'data/observations.npz',allow_pickle=False) as z:
        assert np.array_equal(z['wavelength_nm'],axis) and np.array_equal(z['spectra'],obs)
    full=next(output.glob('fullband_job_*/fullband_GH5.npz'))
    with np.load(full,allow_pickle=False) as z: f={k:z[k].copy() for k in z.files}
    assert np.array_equal(f['wavelength_nm'],axis) and np.array_equal(f['roi_spectra'],obs)
    assert all(np.isfinite(a).all() for a in f.values())
    assert f['raw_sample'].shape==f['raw_reference'].shape==(5,200147)
    assert (f['raw_sample']>=0).all() and (f['raw_reference']>0).all()
    assert np.max(abs(f['raw_node_Gram']-f['raw_node_Gram'].conj().swapaxes(-1,-2)))<1e-10
    instrument=json.loads((OUT/'data/instrument.json').read_text(encoding='utf-8'))
    with np.load(OUT/'data/instrument.npz',allow_pickle=False) as z:
        weight=z['electron_weight'];left=z['left'];alpha=z['alpha']
        assert np.array_equal(f['internal_wavelength_nm'],z['internal_nm'])
    def detect(power):
        v=gaussian_filter1d(power*weight,sigma=instrument['sigma_nm']/instrument['internal_step_nm'],axis=-1,
                            mode='nearest',truncate=instrument['truncate_sigma'])
        return v[...,left]+alpha*(v[...,left+1]-v[...,left])
    detector_errors={k:float(np.max(abs(detect(f['raw_'+k])-f['detected_'+k]))) for k in ('sample','reference')}
    assert max(detector_errors.values())<1e-9
    restored=instrument['exposure_ratio']*f['detected_sample']/f['detected_reference']
    ratio_error=float(np.max(abs(restored-obs)));assert ratio_error<1e-12
    csv=np.loadtxt(full.parent/'spectrum.csv',delimiter=',',skiprows=1)
    assert np.array_equal(csv[:,0],axis) and np.array_equal(csv[:,1:].T,obs)
    summary=json.loads((inverse/'summary.json').read_text(encoding='utf-8'))
    rmse=float(np.sqrt(np.mean(res**2)));maximum=float(np.max(abs(res)))
    assert np.isclose(rmse,summary['best']['RMSE'],rtol=1e-10,atol=1e-14)
    assert np.isclose(maximum,summary['best']['max_abs'],rtol=1e-10,atol=1e-14)
    manifest=json.loads((inverse/'manifest.json').read_text(encoding='utf-8'))
    lo,hi=np.array(manifest['bounds']);fit=np.array(summary['best']['parameters'])
    assert fit.shape==(7,) and np.isfinite(fit).all() and (fit>=lo).all() and (fit<=hi).all()
    # No generation settings enter a solver; this is posterior scoring ONLY.
    cfg=json.loads((HERE/'config.json').read_text(encoding='utf-8'));case=cfg['case']
    truth=np.array([case['gap_um'],case['beta_x_deg'],case['beta_y_deg'],*case['film_nm']])
    names=['L_um','beta_x_deg','beta_y_deg','hsq_nm','pss_nm','soc_nm','tio2_nm']
    score=[{'parameter':n,'generated_posterior_only':float(t),'recovered':float(p),'difference':float(p-t)}
           for n,t,p in zip(names,truth,fit)]
    per_roi=[{'roi':n,'RMSE':float(np.sqrt(np.mean(r*r))),'max_abs':float(np.max(abs(r)))}
             for n,r in zip(('C','X-','X+','Y-','Y+'),res)]
    report={'time':now(),'checks_pass':True,'shape':list(obs.shape),'arrays_finite':True,'residual_exact_closure':True,
            'observation_exact_match':True,'spectrum_csv_exact_match':True,'strict_detector_CPU_readback_max_abs':detector_errors,
            'ratio_closure_max_abs':ratio_error,'RMSE':rmse,'max_abs_residual':maximum,'per_roi':per_roi,
            'parameter_scores_posterior_only':score,'gap_error_nm':float((fit[0]-truth[0])*1000),
            'film_max_abs_error_nm':float(np.max(abs(fit[3:]-truth[3:]))),
            'global_optimizer':json.loads((inverse/'global.json').read_text(encoding='utf-8')),
            'local_candidates':json.loads((inverse/'local_candidates.json').read_text(encoding='utf-8')),
            'fullband_report':json.loads((full.parent/'fullband_report.json').read_text(encoding='utf-8')),
            'new_forward_qualification':json.loads((output/'qualification.json').read_text(encoding='utf-8')),
            'inverse_qualification':json.loads((inverse/'qualification.json').read_text(encoding='utf-8')),
            'engineering_status':json.loads((output/'engineering_status.json').read_text(encoding='utf-8')),
            'actual_apparatus_qualified':False,'finite_search_is_uniqueness_proof':False,
            'runtime':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,
                       'matplotlib':matplotlib.__version__,'platform':platform.platform()},
            'inputs':{'fullband':{'path':str(full),'sha256':sha(full)},'inverse_sealed':sealed,
                      'instrument_data_sha256':sha(OUT/'data/instrument.npz'),'config_sha256':sha(HERE/'config.json')}}
    save(target/'readback.json',report)
    np.savetxt(target/'fitted_spectra.csv',np.column_stack([axis,obs.T,pred.T,res.T]),delimiter=',',
               header='wavelength_nm,'+','.join(k+'_'+n for k in ('observed','predicted','residual') for n in ('C','Xm','Xp','Ym','Yp')),comments='')
    fig,axes=plt.subplots(5,2,figsize=(15,13),sharex=True,constrained_layout=True)
    for i,n in enumerate(('C','X-','X+','Y-','Y+')):
        axes[i,0].plot(axis,obs[i],lw=.65,label='Corrected OAP + Python engineering spectrum')
        axes[i,0].plot(axis,pred[i],lw=.5,alpha=.8,label='Seven-parameter approximate blind fit')
        axes[i,0].set_ylabel(n+' ratio');axes[i,1].plot(axis,res[i],lw=.6)
        axes[i,1].set_ylabel(n+' fit - input');axes[i,1].axhline(0,color='k',lw=.4)
        for a in axes[i]:a.grid(alpha=.2)
    axes[0,0].legend(fontsize=7);axes[0,1].set_title('Residual (no added noise)')
    axes[-1,0].set_xlabel('Wavelength (nm)');axes[-1,1].set_xlabel('Wavelength (nm)')
    fig.suptitle('Real-reflection OAP: engineering fullband and approximate inverse\n'
                 '3% field continuation gate; original convergence failures retained; not experimental accuracy',fontsize=12)
    fig.savefig(target/'inverse_spectra.png',dpi=150);plt.close(fig)
    save(target/'figure_sources.json',{'arrays':str(inverse/'joint_spectra.npz'),'sha256':sha(inverse/'joint_spectra.npz'),
                                      'code_sha256':sha(Path(__file__)),'optical_model_recomputed_locally':False})
    print(json.dumps({k:report[k] for k in ('checks_pass','RMSE','max_abs_residual','gap_error_nm','film_max_abs_error_nm')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--collection',type=Path,required=True);p.add_argument('--name',default='readback_01')
    a=p.parse_args();main(a.collection,a.name)
