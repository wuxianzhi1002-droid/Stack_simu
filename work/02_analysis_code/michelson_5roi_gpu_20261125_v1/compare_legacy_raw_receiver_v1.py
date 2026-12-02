"""Separate comparison of historical unblurred receiver ratio and new physical arm A ratio."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];OLD=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/collection_20261021_111120/output/fullband_job_stream01/fullband_GH5.npz';R=ROOT/'work/04_results_and_datasets/michelson_5roi_gpu_20261125_v1/postproduction_final_01';NEW=R/'raw_spectrum_fullband_01/data.npz';O=R/'legacy_raw_receiver_comparison_01'
if O.exists():raise FileExistsError(O)
a=np.load(OLD);b=np.load(NEW);w=b['wavelength_nm'];oldw=a['internal_wavelength_nm'];assert w.min()>=oldw.min() and w.max()<=oldw.max();old=np.stack([np.interp(w,oldw,a['raw_sample'][i]/a['raw_reference'][i]) for i in range(5)],axis=1);new=b['sample_over_pec_arm_a'];diff=new-old;O.mkdir();np.savez_compressed(O/'data.npz',wavelength_nm=w,legacy_unconvolved_sample_over_reference=old,new_physical_arm_a_sample_over_pec=new,difference=diff)
fig,axes=plt.subplots(5,2,figsize=(14,14))
for i in range(5):
 for col,(lo,hi) in enumerate(((200,600),(399,401))):
  sel=(w>=lo)&(w<=hi);axes[i,col].plot(w[sel],old[sel,i],lw=.65,label='legacy raw receiver');axes[i,col].plot(w[sel],new[sel,i],lw=.65,label='new physical arm A');axes[i,col].set(xlim=(lo,hi),ylabel=f'ROI {i}');axes[i,col].grid(alpha=.2)
axes[0,1].legend(fontsize=8);axes[-1,0].set_xlabel('wavelength (nm)');axes[-1,1].set_xlabel('wavelength (nm)');fig.suptitle('Separate unblurred receiver comparison; different acceptance and optics');fig.tight_layout(rect=(0,0,1,.98));fig.savefig(O/'comparison.png',dpi=160);fig.savefig(O/'comparison.svg');plt.close(fig)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r={'scope':'Legacy raw_sample/raw_reference before Gaussian ILS vs new fixed physical FTS arm A/PEC. Receiver geometry, optical path, acceptance and normalization differ; this is NOT a numerical validation, and the old legacy return path was incomplete.','legacy_npz_sha256':sha(OLD),'new_npz_sha256':sha(NEW),'data_sha256':sha(O/'data.npz'),'max_abs_difference_per_channel':np.nanmax(abs(diff),axis=0).tolist(),'rms_difference_per_channel':np.sqrt(np.nanmean(diff**2,axis=0)).tolist()};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
