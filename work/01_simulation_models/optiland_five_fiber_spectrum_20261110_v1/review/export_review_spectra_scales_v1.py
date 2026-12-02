from pathlib import Path
import numpy as np,json,csv
R=Path(__file__).resolve().parent;P=R.parent;E=P/"executor";b=json.loads((P/"dispatch/frozen_baseline_v1.json").read_text());acc=b["source_power"]["entrance_acceptance_factor_estimate"];psd=[];flags=[];stable=[]
for fi in range(1,6):
 z=np.genfromtxt(E/"calibration"/f"extracted_fiber{fi}_science0025_v6.csv",names=True,delimiter=",",encoding="utf8");wl=z["lambda_nm"];s=z["spectral_power_density_W_per_nm"];v=z["valid_flag"].astype(bool);q=z["diagnostic_stability_flag"].astype(bool);psd.append(s);flags.append(v);stable.append(q)
 with (R/f"fiber{fi}_failed_spectrum_two_scales_v1.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.writer(f);w.writerow(["lambda_nm","fiber_output_reference_PSD_W_per_nm","fiber_output_reference_W_per_bin","entrance_accepted_reference_PSD_W_per_nm","entrance_accepted_reference_W_per_bin","numerically_solved_flag","diagnostic_stability_flag","scientific_quality_pass"])
  for row in zip(wl,s,s*.01,s*acc,s*acc*.01,v.astype(int),q.astype(int),np.zeros(len(s),int)):w.writerow(row)
s=np.array(psd);np.savez_compressed(R/"five_fiber_failed_spectra_two_scales_v1.npz",lambda_nm=wl,fiber_id=np.arange(1,6),fiber_output_reference_PSD_W_per_nm=s,fiber_output_reference_W_per_bin=s*.01,entrance_accepted_reference_PSD_W_per_nm=s*acc,entrance_accepted_reference_W_per_bin=s*acc*.01,numerically_solved_flag=np.array(flags),diagnostic_stability_flag=np.array(stable),scientific_quality_pass=np.array(False),bin_width_nm=np.array(.01),entrance_factor_assumed=np.array(acc))
print(json.dumps(dict(task_id=b["task_id"],operation="Unit/known-factor export of actual failed recovered spectra only; no new extraction, no truth reconstruction, all negative values retained",shape=list(s.shape),scientific_quality_pass=False)))
