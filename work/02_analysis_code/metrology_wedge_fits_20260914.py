"""Paired noiseless local inversions for an explicitly limited wedge model."""
from pathlib import Path
import argparse
import json
import time
import numpy as np
from metrology_validation_20260914 import (
    DiagnosticModel, DATA, dump, table, digest, fit_structure,
)

class WedgeModel(DiagnosticModel):
    def __init__(self,config,beta_deg,width_um=100.,centroid_um=0.):
        super().__init__(config)
        self.beta=beta_deg;self.width=width_um;self.centroid=centroid_um
        self.slope=np.tan(np.deg2rad(beta_deg))
        self.moments=np.array([np.sinc(2*m*width_um*1000*self.slope/self.w) for m in range(1,17)])

    def raw(self,p,delta=None,jac=False,**kwargs):
        if self.beta==0:return super().raw(p,delta,jac)
        b,db=self.film_amplitude(p[1:],delta,jac)
        exp=np.exp(1j*self.k2*(p[0]+1000*self.centroid*self.slope))
        z=-self.a*b*exp
        B=np.abs(b)**2
        F=(1-self.a**2)*(1-B)/(1-self.a**2*B)
        S=np.ones_like(self.w);power=np.ones_like(z)
        if jac:
            dS=np.zeros((5,len(self.w)))
            dB=2*np.real(np.conj(b)*db)
            dF=-(1-self.a**2)**2/(1-self.a**2*B)**2*dB
        for m in range(1,17):
            power*=z;moment=self.moments[m-1]
            S+=2*np.real(power)*moment
            if jac:
                dS[0]+=2*np.real(power*1j*m*self.k2)*moment
                dS[1:]+=2*np.real(m*power/b*db)*moment
        if not jac:return 1-F*S,None
        dR=-F*dS;dR[1:]-=dF*S
        return 1-F*S,dR

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False);started=time.time()
    with np.load(sorted(DATA.glob('*.npz'))[0],allow_pickle=False) as d:config=json.loads(str(d['config_json']))
    ptrue=np.array([100012.,28.,11.,42.,39.])
    starts=np.array([[100040.,27.,8.,38.,44.],[99960.,34.,12.,44.,34.]])
    checkmodel=WedgeModel(config,.013)
    _,j=checkmodel.predict(ptrue,jac=True)
    jacerrors=[]
    for col in range(5):
        delta=np.zeros(5);delta[col]=.01
        fd=(checkmodel.predict(ptrue+delta)-checkmodel.predict(ptrue-delta))/.02
        jacerrors.append(float(np.linalg.norm(fd-j[:,col])/np.linalg.norm(fd)))
    assert max(jacerrors)<2e-5
    dump(out/'jacobian_checks.json',{'relative_errors':jacerrors,'pass':True})
    rows=[]
    cases=[(.01,100,0),(.03,100,0),(.1,100,0),(.1,200,0),(.1,100,1)]
    for beta,width,centroid in cases:
        generator=WedgeModel(config,beta,width,centroid)
        observed=generator.predict(ptrue)
        # First blind modes, then exact-geometry upper-bound diagnostic.
        modes=[('parallel_assumption',0.,width,0.),('tilt_measured_plus_0p01deg',beta+.01,width,0.),
               ('known_tilt_centroid_assumed_zero',beta,width,0.),('oracle_geometry',beta,width,centroid)]
        for name,fitbeta,fitwidth,fitcenter in modes:
            inverse=WedgeModel(config,fitbeta,fitwidth,fitcenter)
            fit=fit_structure(inverse,observed,None,starts)
            row={'true_tilt_deg':beta,'width_um':width,'true_centroid_um':centroid,'mode':name,
                 'fit_tilt_deg':fitbeta,'Air_error_nm':float(fit['parameters_nm'][0]-ptrue[0]),
                 'film_MAE_nm':float(np.mean(np.abs(fit['parameters_nm'][1:]-ptrue[1:]))),
                 'spectral_RMSE':fit['spectral_RMSE'],'success':fit['success'],
                 'parameters_nm':fit['parameters_nm'],'error_nm':fit['parameters_nm']-ptrue,
                 'candidate_parameter_spread_nm':fit['candidate_parameter_spread_nm']}
            rows.append(row);dump(out/'wedge_fit_cases.json',rows)
            print(f"beta={beta}, W={width}, centroid={centroid}, {name}: Air={row['Air_error_nm']:.6g} nm, film={row['film_MAE_nm']:.6g} nm",flush=True)
    fields=['true_tilt_deg','width_um','true_centroid_um','mode','fit_tilt_deg','Air_error_nm','film_MAE_nm','spectral_RMSE','success']
    table(out/'wedge_fit_table.csv',[{k:r[k] for k in fields} for r in rows])
    dump(out/'manifest.json',{'status':'complete','runtime_s':time.time()-started,'source_sha256':digest(__file__),
        'main_model_sha256':digest(Path(__file__).with_name('metrology_validation_20260914.py')),
        'assumptions':'No detector/material/wavelength errors; uniform ROI; local parallel-gap intensity averaging of exact cavity response; neglect tilt-dependent collection, walkoff, full 2D field, second-order return geometry. This tests inversion within a stated approximation, not exact tilted-plane Maxwell propagation.',
        'parameter_truth_nm':ptrue,'independent_starts_nm':starts,'case_count':len(rows),
        'oracle_isolation':'True tilt/centroid only supplied to explicitly named known/oracle geometry diagnostics, never to blind initialization or ranking.'})
    print('wedge inversions COMPLETE',flush=True)

if __name__=='__main__':main()
