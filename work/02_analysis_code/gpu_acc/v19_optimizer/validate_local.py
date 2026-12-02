"""Local CPU and pure-math gates for V19."""
from __future__ import annotations
import argparse,json,sys
from pathlib import Path
import numpy as np

GPU_ROOT = Path(__file__).resolve().parents[1]
ANALYSIS_ROOT = GPU_ROOT.parent
for entry in (GPU_ROOT, ANALYSIS_ROOT):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))
from v16_optimizer.eq99x_spectrometer import Eq99xNumpyStrictSpectrometerBackend
from v19_optimizer.marginalized import stable_weighted_logsumexp,marginalized_nuisance_log_likelihood
from v19_optimizer.wavelength_profile_backend import (
    PROFILE_CURVE_BOUND_NM,NumpyWavelengthProfileBackend,
    coefficients_to_curve,controls_to_coefficients,controls_to_curve,normalized_coordinate)

def scalar(d,key):return np.asarray(d[key]).item()
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--npz",type=Path,required=True);args=ap.parse_args()
    rng=np.random.default_rng(20260908);controls=rng.uniform(-PROFILE_CURVE_BOUND_NM,PROFILE_CURVE_BOUND_NM,size=(1000,3))
    x=np.linspace(-1,1,1001);coeff=controls_to_coefficients(controls);curves=controls_to_curve(controls,x)
    if float(np.max(np.abs(curves)))>PROFILE_CURVE_BOUND_NM+1e-15:raise RuntimeError("Bernstein curve bound failed")
    if not np.allclose(curves,coefficients_to_curve(coeff,x),rtol=0,atol=1e-15):raise RuntimeError("basis conversion failed")
    values=np.array([-1000.0,-1001.0,-1002.0]);got=stable_weighted_logsumexp(values,[0.2,0.3,0.5])
    expected=-1000.0+np.log(0.2+0.3*np.exp(-1)+0.5*np.exp(-2))
    if not np.isclose(got,expected,rtol=0,atol=2e-13):raise RuntimeError("logsumexp failed")
    calls={}
    def predictor(p,a):calls["shape"]=(p.shape,a.shape);return np.c_[a[:,0],a[:,1]]
    def conditional(pred):return -np.sum(pred*pred,axis=1)
    marginalized_nuisance_log_likelihood(np.ones(6),np.array([[0.,0.,0.],[1.,0.,0.]]),predictor,conditional,[0.75,0.25])
    if calls["shape"]!=((2,6),(2,3)):raise RuntimeError("marginalized interface failed")
    with np.load(args.npz,allow_pickle=False) as data:
        wavelengths=np.asarray(data["wavelengths"],dtype=np.float64);config=json.loads(str(scalar(data,"config_json")))
        margin=float(scalar(data,"internal_wavelength_margin_nm"));names=[str(v) for v in np.asarray(data["layer_names"])]
        layers=dict(zip(names,np.asarray(data["layer_thickness_um"],dtype=np.float64)))
        full=np.array([layers["Air"],layers["HSQ"]*1000,layers["PSS"]*1000,layers["SOC"]*1000,layers["TiO2"]*1000,float(scalar(data,"measured_reflector_angle_deg"))])
    frozen=Eq99xNumpyStrictSpectrometerBackend(wavelengths,config,margin);new=NumpyWavelengthProfileBackend(wavelengths,config,margin)
    y0=frozen.predict(full);y1=new.predict(full);y2=new.predict_batch_profile(full[None,:],np.zeros((1,3)))[0]
    for name,y in (("new-baseline",y1),("zero-profile",y2)):
        delta=y-y0;rmse=float(np.sqrt(np.mean(delta*delta)));mx=float(np.max(np.abs(delta)))
        if rmse>1e-12 or mx>1e-10:raise RuntimeError(f"{name} closure failed: {rmse}, {mx}")
    xx,center,half=normalized_coordinate(wavelengths*1000)
    print(json.dumps({"overall":"PASS","curve_peak_max_nm":float(np.max(np.abs(curves))),
        "baseline_cpu_rmse":float(np.sqrt(np.mean((y1-y0)**2))),"zero_profile_cpu_max_abs":float(np.max(np.abs(y2-y0))),
        "lambda0_nm":center,"delta_lambda_nm":half,"x_min":float(xx[0]),"x_max":float(xx[-1]),
        "marginalized_interface":"PASS"},indent=2))
if __name__=="__main__":main()
