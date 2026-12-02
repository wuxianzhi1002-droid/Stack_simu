"""One-time reserved validation; never used to fit or select anchor models."""
import json,hashlib
import numpy as np
from coupling_surrogate_v3 import Coupling,B
from coupling_second_v4 import Second
from fit_model import m
from pathlib import Path
R=Path(__file__).resolve().parents[3];waves=np.array([224.,349.]);first=Coupling();second=Second();design=json.loads((B/"calibration_final_holdout_design.json").read_text())["holdouts"];obs=np.load(R/"work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1/observation_parallel_aligned.npz");ww=obs["wavelength_nm"];idx=np.array([np.argmin(abs(ww-w)) for w in waves]);st=obs["standard_fft"][:,idx];sigma=obs["sigma_fixed"];r0,tt,rw=m.coefficients(waves,[30,10,40,40]);cases=[]
for a in design:
 paths=[]
 for order,model in [(1,first),(2,second)]:
  actual=np.array([np.load(B/"holdout"/a["id"]/f"{'first' if order==1 else 'second'}_overlap_{int(w)}.npz")["K"][:,order] for w in waves]).T;pred=model(waves,a["L_um"],a["beta_x_deg"],a["beta_y_deg"]);delta=pred-actual;co=tt*rw*(-r0*rw)**(order-1);sensitivity=abs(st*co[None,:]/sigma[:,None]);phase=np.angle(pred*np.conj(actual));safe=abs(actual)>0.05;phase=np.where(safe,phase,np.nan);slope=(np.unwrap(phase,axis=1)[:,1]-np.unwrap(phase,axis=1)[:,0])/(1/waves[1]-1/waves[0])/(4*np.pi);paths.append({"order":order,"abs_complex_error":abs(delta).tolist(),"actual_abs":abs(actual).tolist(),"phase_error_rad_masked":phase.tolist(),"two_frequency_phase_slope_equivalent_L_nm":slope.tolist(),"weighted_error_norm":float(np.linalg.norm(sensitivity*delta)),"weighted_path_norm":float(np.linalg.norm(sensitivity*actual)),"mask_actual_K_gt":.05})
 cases.append({"case":a["id"],"paths":paths})
(B/"calibration_final_holdout_raw.json").write_text(json.dumps({"purpose":"final held-out geometries and two new wavelengths, never used for model tuning","waves_nm":waves.tolist(),"warning":"two-frequency phase slope and nominal standard sensitivity only; not whole-band precision; masked weak K2","cases":cases},indent=2));print("reserved holdout diagnostic written; requires review before authorizing B/D")
