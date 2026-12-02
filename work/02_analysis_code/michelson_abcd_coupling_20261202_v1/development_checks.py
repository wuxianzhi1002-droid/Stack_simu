"""Reproduce completed first-return development comparisons; never read final holdouts."""
import json
import numpy as np
from pathlib import Path
from coupling_surrogate_v3 import Coupling,B
from fit_model import m
R=Path(__file__).resolve().parents[3];cal=Coupling();cases=json.loads((B/"calibration_design.json").read_text())["holdouts"];obs=np.load(R/"work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/observation_parallel_aligned.npz");waves=np.array([200.,229.,249.,324.,400.,449.,600.]);idx=[np.argmin(abs(obs["wavelength_nm"]-w)) for w in waves];_,tt,rw=m.coefficients(waves,[30,10,40,40]);weights=abs(obs["standard_fft"][:,idx]*tt[None,:]*rw[None,:]/obs["sigma_fixed"][:,None])**2;rows=[]
for a in cases:
 truth=np.array([np.load(B/"holdout"/a["id"]/f"first_overlap_{int(w)}.npz")["K"][:,1] for w in waves]).T;pred=cal(waves,a["L_um"],a["beta_x_deg"],a["beta_y_deg"]);phase=np.unwrap(np.angle(pred*np.conj(truth)),axis=1);slope=[];x=1/waves
 for i in range(5):
  w=weights[i];xm=np.average(x,weights=w);ym=np.average(phase[i],weights=w);slope.append(float(np.sum(w*(x-xm)*(phase[i]-ym))/np.sum(w*(x-xm)**2)/(4*np.pi)))
 rows.append({"case":a["id"],"absolute_error_per_roi_wave":abs(pred-truth).tolist(),"phase_error_per_roi_wave":phase.tolist(),"sensitivity_weights_per_roi_wave":weights.tolist(),"phase_slope_equivalent_L_nm_per_roi":slope})
(B/"development_checks_reproduced.json").write_text(json.dumps({"scope":"development geometry; 229, 324 and 449 held out from spectral fit; 224/349 untouched; seven sparse wavelengths are not fullband","waves_nm":waves.tolist(),"rows":rows},indent=2));print("development diagnostic saved")
