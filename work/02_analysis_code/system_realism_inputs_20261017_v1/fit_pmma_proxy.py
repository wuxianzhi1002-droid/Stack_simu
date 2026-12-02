"""CPU preprocessing: passive Lorentz hypothesis fitted to author PMMA data.

This is NOT a measured extrapolation, optical-production run, or film inverse.
Uniform residual scales are engineering weights, not independent error bars.
"""
from pathlib import Path
import hashlib,json,platform
import numpy as np
from scipy.optimize import least_squares
OUT=Path(__file__).resolve().parents[3]/'work/04_results_and_datasets/system_realism_inputs_20261017_v1'
def nk(w,p):
    E=1239.8419843320026/np.asarray(w)
    eps=np.full(E.shape,p[0],dtype=complex)
    for j in range(3):
        strength,center,width=p[1+3*j:4+3*j]
        eps+=strength/(center*center-E*E-1j*width*E)
    return np.sqrt(eps)
def main():
    path=OUT/'PMMA_passive_fit.json'
    if path.exists():raise RuntimeError('Preserve earlier fit')
    source=OUT/'PMMA_Hong2023.csv';data=np.loadtxt(source,delimiter=',',skiprows=1)
    a=data[(data[:,0]>=200-1e-8)&(data[:,0]<=600+1e-8)]
    w=a[:,0];target=a[:,1]+1j*a[:,2]
    training=np.arange(len(w))%2==0;holdout=~training
    lo=[1.,0.,4.5,.001,0.,6.25,.001,0.,7.5,.001]
    hi=[4.,20.,6.2,3.,100.,7.5,3.,300.,20.,10.]
    starts=[np.array([2.,.015,5.5,.4,4.,6.8,.03,10.,10.,.3]),
            np.array([2.1,.005,5.7,.3,2.,6.5,.02,5.,12.,1.]),
            np.array([1.9,.02,5.6,.7,8.,7.1,.1,15.,15.,2.])]
    def residual(p):
        d=nk(w[training],p)-target[training]
        return np.r_[d.real/.03,d.imag/.001]
    candidates=[]
    for first in starts:
        fit=least_squares(residual,first,bounds=(lo,hi),max_nfev=3000,ftol=1e-11,xtol=1e-11,gtol=1e-10)
        pred=nk(w,fit.x);diff=pred-target
        candidates.append(dict(parameters=fit.x.tolist(),cost=float(fit.cost),success=bool(fit.success),nfev=fit.nfev,
          training_n_RMSE=float(np.sqrt(np.mean(diff.real[training]**2))),
          training_k_RMSE=float(np.sqrt(np.mean(diff.imag[training]**2))),
          holdout_n_RMSE=float(np.sqrt(np.mean(diff.real[holdout]**2))),
          holdout_k_RMSE=float(np.sqrt(np.mean(diff.imag[holdout]**2))),
          holdout_n_max_abs=float(abs(diff.real[holdout]).max()),holdout_k_max_abs=float(abs(diff.imag[holdout]).max())))
    best=min(candidates,key=lambda r:r['cost']);p=np.array(best['parameters']);grid=np.linspace(199,601,201001);pred=nk(grid,p)
    assert np.isfinite(pred).all() and (pred.real>0).all() and (pred.imag>=0).all()
    np.savez_compressed(OUT/'PMMA_passive_fit.npz',wavelength_nm=grid,n=pred.real,k=pred.imag,
        author_wavelength_nm=w,author_nk=target,fit_nk=nk(w,p),training_mask=training)
    result=dict(kind='Passive analytic design hypothesis; source-data fit only',python=platform.python_version(),
       source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),source_url='https://github.com/qmat-group/IMMAD_refractive-index',
       equation='epsilon=epsilon_inf+sum(A/(E0^2-E^2-i*Gamma*E)); E=1239.8419843320026/wavelength_nm; n+ik=sqrt(epsilon)',
       parameter_order=['epsilon_inf','A1_eV2','E01_eV','Gamma1_eV','A2_eV2','E02_eV','Gamma2_eV','A3_eV2','E03_eV','Gamma3_eV'],
       engineering_residual_scales=dict(n=.03,k=.001),training='alternating 1 nm source rows; other rows held out',
       candidates=candidates,best=best,analytic_grid_nm=[199,601,.002],passive_and_finite=True,
       release=False,limitations=['Not PSS identification or nm-resist calibration','No measured data below 200 nm: 199–200 analytic continuation is an explicit hypothesis, not new data',
       'Finite candidates do not establish unique oscillator parameters','Source uncertainty has unknown wavelength correlations; not a measured ensemble',
       'Must compare raw-table and analytic hypotheses on full instrument/spatial outputs before adoption; fit residual is model discrepancy, not spatial quadrature error'])
    path.write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
