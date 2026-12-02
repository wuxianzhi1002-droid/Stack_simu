"""Development-only first-return complex errors and weighted phase-slope diagnostics."""
import json
import numpy as np
from coupling_surrogate_v2 import Coupling,B
from fit_model import m
from pathlib import Path
R=Path(__file__).resolve().parents[3];waves=np.array([200.,400.,600.]);cal=Coupling(tuple(int(w) for w in waves));design=json.loads((B/"calibration_design.json").read_text())["holdouts"];obs=np.load(R/"work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/observation_parallel_aligned.npz");std=obs["standard_fft"];ww=obs["wavelength_nm"];sigma=obs["sigma_fixed"];idx=np.array([np.argmin(abs(ww-w)) for w in waves]);_,tt,rw=m.coefficients(waves,[30,10,40,40]);weights=abs(std[:,idx]*tt[None,:]*rw[None,:]/sigma[:,None])**2;records=[]
for a in design:
 actual=np.array([np.load(B/"holdout"/a["id"]/f"first_overlap_{int(w)}.npz")["K"][:,1] for w in waves]).T;pred=cal(waves,a["L_um"],a["beta_x_deg"],a["beta_y_deg"]);phase=np.unwrap(np.angle(pred*np.conj(actual)),axis=1);errors=abs(pred-actual);Ls=[]
 for i in range(5):
  x=1/waves;wg=weights[i];xm=np.sum(wg*x)/np.sum(wg);ym=np.sum(wg*phase[i])/np.sum(wg);slope=np.sum(wg*(x-xm)*(phase[i]-ym))/np.sum(wg*(x-xm)**2);Ls.append(float(slope/(4*np.pi)))
 records.append({"case":a["id"],"absolute_error_per_roi_wave":errors.tolist(),"phase_error_rad_per_roi_wave":phase.tolist(),"phase_slope_equivalent_L_nm_per_roi":Ls,"sensitivity_weights_per_roi_wave":weights.tolist()})
(B/"calibration_development_slope.json").write_text(json.dumps({"role":"development only, three sparse independent wavelengths; weighted linear phase slope is diagnostic not fullband hardware accuracy","weights":"independent standard FFT amplitude and example film first-return derivative proxy, fixed noise scale","waves_nm":waves.tolist(),"records":records},indent=2));print("development phase slopes written")
