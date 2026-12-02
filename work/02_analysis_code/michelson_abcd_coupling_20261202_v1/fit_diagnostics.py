"""Observed/predicted sample FFT diagnostics; reads no private sample truth."""
import sys,json,csv
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use("Agg");import matplotlib.pyplot as plt
from fit_model import Model
from shared_fts import SharedFTS
from coupling_surrogate_v3 import Coupling
from coupling_second_v4 import Second
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1";cases=["blind_1","blind_2","blind_3"];groups="ABCD";coupling=Coupling();second=Second();rows=[]
for case in cases:
 obs=B/"blind_observations"/case/"observation.npz";z=np.load(obs);op=SharedFTS(z["standard_fft_full"]);w=z["wavelength_nm"];sample=z["sample_fft"];standard=z["standard_fft"];sig=z["sigma_fixed"]
 for group in groups:
  D=B/"fits"/case/group;p=D/"sealed_fit.json"
  if not p.exists():raise RuntimeError("sealed fit missing: "+str(p))
  u=np.array(json.loads(p.read_text())["parameters"]);d=Model(obs,group,coupling if group in "BD" else None,1,second=second if group in "BD" else None);pred=op.project(d.reflect(op.wave,u));res=sample-pred;phase=np.angle(pred*np.conj(sample));mask=(abs(standard)>=.1*np.max(abs(standard),axis=1)[:,None]) & (abs(sample)>=5*sig[:,None]);np.savez_compressed(D/"fit_spectra_diagnostics.npz",wavelength_nm=w,sample_fft=sample,predicted_fft=pred,residual_fft=res,phase_residual_rad=phase,trusted_mask=mask);fig,axes=plt.subplots(5,2,figsize=(13,13),sharex=True)
  for i in range(5):
   val=mask[i];weight=abs(sample[i,val])**2;pr=phase[i,val];rms=float(np.sqrt(np.average(pr**2,weights=weight))) if len(pr) and weight.sum()>0 else None;rows.append({"case":case,"group":group,"roi":i,"trusted_fraction":float(np.mean(val)),"weighted_phase_rms_rad":rms,"relative_residual_L2":float(np.linalg.norm(res[i])/np.linalg.norm(sample[i]))});take=slice(None,None,12);axes[i,0].plot(w[take],abs(sample[i,take]),label="sample",lw=.7);axes[i,0].plot(w[take],abs(pred[i,take]),label="prediction",lw=.7);axes[i,0].set_ylabel(f"ROI {i} |FFT|");axes[i,1].plot(w[take],np.where(val,phase[i],np.nan)[take],lw=.6);axes[i,1].set_ylabel("phase residual rad")
  axes[0,0].legend();axes[-1,0].set_xlabel("wavelength nm");axes[-1,1].set_xlabel("wavelength nm");fig.suptitle(case+" "+group+"; independent standard; masked low confidence");fig.tight_layout();fig.savefig(D/"fit_and_residual.png",dpi=150);plt.close(fig)
with (B/"five_roi_fit_diagnostics.csv").open("w",newline="",encoding="utf-8-sig") as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
(B/"fit_diagnostics_method.json").write_text(json.dumps({"mask":"per ROI |standard FFT| >=10% of band maximum AND |sample FFT| >=5x fixed single-component FFT noise sigma","phase_residual":"arg(predicted_sample_fft * conjugate(observed_sample_fft)); sample-amplitude-squared weighting","scope":"noiseless observed sample; nominal noise mask; not actual hardware accuracy","rows":len(rows)},indent=2));print("public observation diagnostics complete")
