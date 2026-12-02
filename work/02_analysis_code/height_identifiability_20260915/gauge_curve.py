"""Direct full-spectrum check of the continuous coordinate/reference gauge."""
import argparse,json
from pathlib import Path
import numpy as np
from model import NAMES
from run import inputs,dump,csvout

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--pairs',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.device='cpu_numba';a.chunk=8
    from cpu_kernels import configure
    configure(1);m=inputs(a);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    records=json.loads(a.pairs.read_text(encoding='utf-8'))
    # Select the largest numerically identical geometry witness, not the
    # larger but only statistically indistinguishable composite witness.
    r=max((r for r in records if r['stage']=='geometry' and r['rho']<1e-7),key=lambda r:r['Dh_nm'])
    pa=np.array([r['parameters_a'][n] for n in NAMES]);pb=np.array([r['parameters_b'][n] for n in NAMES])
    ts=np.linspace(0,1,51);ps=pa[None,:]+ts[:,None]*(pb-pa)[None,:];ys=m.predict(ps,'geometry');res=ys-ys[0]
    rows=[{'fraction':float(t),'Air_nm':float(p[0]),'ROI_center_um':float(p[19]),'reference_delay_nm':float(p[22]),
           'rho_from_first':float(np.linalg.norm(d/m.sigma)),'max_abs_spectral_difference':float(np.max(abs(d)))} for t,p,d in zip(ts,ps,res)]
    csvout(out/'continuous_height_support.csv',rows)
    np.savez_compressed(out/'continuous_height_support_spectra.npz',wavelength_nm=m.axis,parameters=ps,spectra=ys,residual_from_first=res)
    result={'source_pair':r['name'],'height_min_nm':float(min(ps[:,0])),'height_max_nm':float(max(ps[:,0])),'span_nm':float(np.ptp(ps[:,0])),
            'sampled_points':len(ps),'largest_rho_from_first':max(z['rho_from_first'] for z in rows),
            'proof':'beta, width and all material/axis parameters stay fixed. L0 + r_ref + 1000*xc*tan(beta) is exactly constant along the entire affine path, hence every local gap and the full model prediction are identical.',
            'coverage_consequence':'Under identical prediction and covariance, any procedure with >=95% coverage at each endpoint must include both endpoints with >=90% probability (union bound). Such an interval cannot always be narrower than this span.',
            'scope':'exact within stated local-gap measurement model; not complete finite-pupil wedge optics or a confidence calibration across real instrument errors'}
    dump(out/'continuous_gauge_proof.json',result);print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
