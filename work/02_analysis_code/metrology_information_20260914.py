"""Declared local uncertainty budgets and gauge tests; no accuracy forecast."""
import argparse
from pathlib import Path
import json
import numpy as np
from metrology_validation_20260914 import DiagnosticModel, ReferenceCalibration, STANDARDS, P0, DATA, SIGMA_R, dump, table, digest
from metrology_wedge_fits_20260914 import WedgeModel

def jn(model,p):
    cols=[]
    for c in range(4):
        d=np.zeros(4);d[c]=1e-4
        cols.append((model.predict(p,delta=d)-model.predict(p,delta=-d))/(2e-4))
    return np.array(cols).T*.001

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    with np.load(sorted(DATA.glob('*.npz'))[0],allow_pickle=False) as d:config=json.loads(str(d['config_json']))
    m=DiagnosticModel(config);refs=ReferenceCalibration(m,STANDARDS);sr=ReferenceCalibration(m,[P0])
    _,js=m.predict(P0,jac=True);_,jq=sr.evaluate(np.zeros(21),0);ns=jn(m,P0)
    g=np.linalg.pinv(js);rows=[];matrices=[]
    for index,p in enumerate(STANDARDS):
        _,q=refs.evaluate(np.zeros(21),index)
        matrices.append(np.hstack([q*.001,jn(m,p)]))
    for count in [1,2]:
        for unknown_material in [False,True]:
            a=np.vstack(matrices[:count]);target=np.hstack([jq*.001,ns])
            if not unknown_material:a=a[:,:21];target=target[:,:21]
            _,s,vt=np.linalg.svd(a,full_matrices=False)
            cov=(vt.T/s**2)@vt*SIGMA_R**2
            transfer=g@target
            u=np.sqrt(np.maximum(np.diag(transfer@cov@transfer.T),0))
            rows.append({'reference_count':count,'material_real_n_also_estimated':unknown_material,
                         'condition_with_declared_column_scaling':float(s[0]/s[-1]),
                         'calibration_only_u_Air_nm':float(u[0]),'calibration_only_u_films_nm':u[1:]})
    dump(out/'joint_wavelength_material_information.json',{'rows':rows,'scope':'Local covariance under independent Gaussian detector sigma_R=0.002 only; calibrated reference gaps and film thicknesses exact; n-real discrepancies shared across standards and sample; wavelength knot units 1 pm and n units 0.1%. Does not assume a wavelength residual probability distribution.'})
    tilted=[]
    for width in [100.,200.]:
        for beta in [.01,.03,.1]:
            mm=WedgeModel(config,beta,width)
            _,jp=mm.predict(P0,jac=True)
            h=1e-4
            dy=(WedgeModel(config,beta+h,width).predict(P0)-WedgeModel(config,beta-h,width).predict(P0))/(2*h)
            response=-np.linalg.pinv(jp)@dy
            tilted.append({'width_um':width,'tilt_deg':beta,'u_Air_nm_for_sigma_beta_0p01deg_centered':float(abs(response[0])*.01),
                           'u_films_nm_for_sigma_beta_0p01deg_centered':np.abs(response[1:])*.01,
                           'geometric_u_nm_at_centroid_lever_50um':50000*np.deg2rad(.01)/np.cos(np.deg2rad(beta))**2,
                           'common_observation_plane_first_return_phase_bias_nm':-100000*np.sin(np.deg2rad(beta))**2,
                           'common_plane_phase_angle_u_nm':100000*abs(np.sin(2*np.deg2rad(beta)))*np.deg2rad(.01)})
    dump(out/'tilt_local_uncertainty.json',{'rows':tilted,'scope':'First three uncertainties use local-gap spatial-averaging model. Last two are a separate exact first-return plane-wave phase geometry at z=0 with normally incident illumination; do not add models indiscriminately.'})
    step_rows=[]
    for step_um in [.1,1.,10.,50.]:
        for step_uncertainty_nm in [.1,1.]:
            step_rows.append({'known_geometric_step_um':step_um,'step_standard_uncertainty_nm':step_uncertainty_nm,
                              'u_Air_nm_at_100um':100000*step_uncertainty_nm/(step_um*1000)})
    table(out/'known_step_scale_budget.csv',step_rows)
    dump(out/'manifest.json',{'status':'complete','source_sha256':digest(__file__),'classification':'local sensitivity and analytic budgets, not new global inversion or real instrument precision'})
    print('information and geometry budgets COMPLETE',flush=True)

if __name__=='__main__':main()
