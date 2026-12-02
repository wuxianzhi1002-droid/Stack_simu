import json,time
from pathlib import Path
import numpy as np
from forward_model import reflect,reflect_with_jac,FD,Dataset
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_rf_blind_inverse_20261201_v1';candidate=np.array([98.37,-.009,.004,27.,15.,36.,46.]);w=np.linspace(213,577,801);a=reflect(w,candidate);b,J=reflect_with_jac(w,candidate);jacerr=[]
for k in range(7):
 v=candidate.copy();v[k]+=FD[k];ap=reflect(w,v);v[k]-=2*FD[k];am=reflect(w,v);f=(ap-am)/(2*FD[k]);jacerr.append(float(np.linalg.norm(f-J[k])/np.linalg.norm(f)))
# Synthetic standard spectrum is independent of all generated sample and geometry truth.
dnu=1/32;N=400000;ii=np.arange(int(np.ceil((1/.0006)/dnu)),int(np.floor((1/.0002)/dnu))+1);nu=ii*dnu;wave=1e6/nu;theta=(wave-400)/400;standard=np.exp(-.5*((wave-400)/125)**2)*(1+.09*np.cos(wave/37))*np.exp(1j*(.21*theta+.08*theta**2));truth=reflect(wave,candidate);t=np.arange(-100000,100001);n=len(t)
def acquire(s):
 A=np.zeros((5,N),complex);A[:,ii]=s;A[:,-ii]=np.conj(s);scan=np.fft.fft(A,axis=1).real[:,t%N];return np.fft.fftshift(np.fft.ifft(np.fft.ifftshift(scan,axes=-1),axis=-1),axes=-1)*n
std=acquire(np.broadcast_to(standard,(5,len(wave))));obs=acquire(-standard[None,:]*truth);fq=np.fft.fftshift(np.fft.fftfreq(n,.00008));ok=(fq>=1/.0006)&(fq<=1/.0002);fq=fq[ok];wf=1e6/fq;std=std[:,ok];obs=obs[:,ok];good=(wf>=205)&(wf<=595);full=(wf>=200)&(wf<=600);right=reflect(wf,candidate);wrong=reflect(wf,candidate,phase_sign=-1);pert=candidate.copy();pert[0]+=.037;other=reflect(wf,pert)
def relative(model,mask):
 res=(obs+std*model)[:,mask];return float(np.linalg.norm(res)/np.linalg.norm(obs[:,mask]))
out={'candidate_nontruth_test':candidate.tolist(),'synthetic_source':'smooth independent analytic complex standard; no target sample propagation, no generated sample truth arrays','sample_model':'13-return disk coherent complex sum, direct -standard multiplication','scan':'±8 mm OPD, 80 nm OPD, 200001 points; quadrature step 1/32 per mm; no Gaussian ILS','model_vs_itself_relative':float(np.max(abs(a-b))),'jac_relative_errors':jacerr,'correct_sign_full_relative_residual':relative(right,full),'correct_sign_interior_relative_residual':relative(right,good),'wrong_sign_interior_relative_residual':relative(wrong,good),'gap_plus_0p037um_interior_relative_residual':relative(other,good),'warning':'finite-window effect evaluated for one independent synthetic proxy only; no spatial-coupling qualification'};(O/'forward_qualification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
