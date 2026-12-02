"""Independent nominal optical propagation at 599.97 and 600.03nm, summed intensity."""
import json
from pathlib import Path
import numpy as np
from scipy.fft import rfft,rfftfreq,next_fast_len
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_two_line_physical_inside_600_01'
if O.exists():raise FileExistsError(O)
inputs=['goal1_pair_inside_line_0_01','goal1_angle_0055_600_01'];reps=[json.loads((R/n/'report.json').read_text()) for n in inputs]
if any(not x['local_gate_0p001_pass'] for x in reps):raise ValueError('independent line slow interpolation failed')
arrays=[]
for n in inputs:
 with np.load(R/n/'data.npz') as z:arrays.append((z['opd_m'].copy(),z['interferogram'].copy(),z['fringe'].copy()))
if not np.array_equal(arrays[0][0],arrays[1][0]):raise ValueError('different OPD grids')
opd=arrays[0][0];I=(arrays[0][1]+arrays[1][1])*.5;fringe=(arrays[0][2]+arrays[1][2])*.5;L=next_fast_len(8*len(opd));freq=rfftfreq(L,80e-9);wave=1e9/freq[1:];Y=abs(rfft(fringe,n=L,axis=0))[1:];ix=np.argsort(wave);wave=wave[ix];Y=Y[ix];rows=[]
for ch in range(5):
 left=np.flatnonzero((wave>599.93)&(wave<599.97));right=np.flatnonzero((wave>599.99)&(wave<600.03));i=left[np.argmax(Y[left,ch])];j=right[np.argmax(Y[right,ch])];lo,hi=sorted((i,j));rows.append({'channel':ch,'peaks_nm':[float(wave[i]),float(wave[j])],'valley_over_smaller_peak':float(np.min(Y[lo:hi+1,ch])/min(Y[i,ch],Y[j,ch]))})
O.mkdir();sel=abs(wave-600)<.15
with (O/'data.npz').open('xb') as f:np.savez_compressed(f,opd_m=opd,interferogram=I,wavelength_nm=wave[sel],spectrum=Y[sel])
r={'scope':'Two independent 599.94/600.00nm C79-80 Fresnel/Optiland and fixed-relay propagations, common prescribed Gaussian P0 angle, summed incoherent line powers with equal input power. Nominal material model, no actual source narrow lines or ghost; Both input wavelengths lie within 200–600nm.','inputs':inputs,'rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
