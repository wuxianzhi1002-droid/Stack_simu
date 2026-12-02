"""Propagate saved finite-window first-ghost fragment through fixed relay to five cores.
This is not a leakage bound; input ghost is numerically clipped in space/frequency.
"""
import json
from pathlib import Path
import numpy as np
from fast_relay_operator_v1 import FastRelay
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';O=R/'ghost_fiber_partial_400_01'
if O.exists():raise FileExistsError(O)
meta=json.loads((D/'field_400.000000.json').read_text());relay=FastRelay(meta,R/'vector_fts_400_16mm_01/transfer.npz');
with np.load(R/'p0_main_zoom2_pad16_01/p0_main_field.npz') as z:main=z['fields'][:,:2].copy()
with np.load(R/'p0_ghost_zoom_pad16_01/p0_ghost_400.npz') as z:ghost=z['fields'][:,:2].copy()
rows=[]
for pol in range(2):
 fields=[]
 for src in (main[pol],ghost[pol]):
  x=np.zeros((2,1024,1024),complex);x[:,256:768,256:768]=src;fa,fb=relay.spectral(x);fields.append((relay.apply(fa),fb))
 mA,mB=fields[0];gA,gB=fields[1];pm=relay.powers(mA);pg=relay.powers(gA);total=relay.powers(mA+gA)
 for s in (-.008,0.,.008):
  mb=relay.apply(mB*np.exp(1j*relay.k*relay.qz*s));gb=relay.apply(gB*np.exp(1j*relay.k*relay.qz*s));cm=relay.crosses(mA,mb)*np.exp(1j*relay.k*s);ct=relay.crosses(mA+gA,mb+gb)*np.exp(1j*relay.k*s);rows.append({'pol':pol,'opd_m':s,'main_arm_a':pm.tolist(),'ghost_fragment_arm_a':pg.tolist(),'ghost_fragment_power_relative_to_main':(pg/np.maximum(pm,1e-300)).tolist(),'coherent_arm_a_change_relative_to_main':((total-pm)/np.maximum(pm,1e-300)).tolist(),'complex_cross_change_abs_over_main_arm_a':(abs(ct-cm)/np.maximum(pm,1e-300)).tolist()})
O.mkdir();r={'scope':'400nm central GH5 mode, main and first-ghost SAME coherent RF field, two independent polarizations, P0 8mm fragment zero-extended to 16mm; finite-window and 26mm pupil engineering relay. Input ghost has substantial edge and spectral truncation; zero extension introduces artificial diffraction. This is a partial-field sensitivity probe, not a total ghost leakage bound or instrument qualification.','rows':rows};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
