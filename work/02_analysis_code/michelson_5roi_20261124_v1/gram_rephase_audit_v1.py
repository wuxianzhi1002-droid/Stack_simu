"""Independent incoherent carrier rephase closure from two real saved modes."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'gram_rephase_audit_01'
if O.exists():raise FileExistsError(O)
inputs=['batch_gram_00400p000_0_0','batch_gram_00400p000_0_1'];G=None;direct=None;phi0=None;total_weight=0
for name in inputs:
 for pol in (0,1):
  rec=json.loads((R/name/f'pol{pol}.json').read_text());w=rec['source_weight_including_polarization']
  with np.load(R/name/f'pol{pol}.npz') as z:g=z['gram_cross_slow'];phi=float(z['phi'])
  if phi0 is None:phi0=phi
  v=np.exp(1j*np.arange(13)*phi);r=np.exp(1j*np.arange(13)*(phi-phi0));x=w*g*r[:,None]*r.conj()[None,:];y=w*np.einsum('i,srij,j->sr',v,g,v.conj());G=x if G is None else G+x;direct=y if direct is None else direct+y;total_weight+=w
v0=np.exp(1j*np.arange(13)*phi0);reconstructed=np.einsum('i,srij,j->sr',v0,G,v0.conj());err=float(np.max(abs(reconstructed-direct))/np.max(abs(direct)));O.mkdir();r={'scope':'Four independent actual per-mode/polarization saved Gram contributions from 400nm, partial GH5 weight only; checks carrier rephasing algebra, not full-band physical validity.','inputs':inputs,'weight_sum':total_weight,'max_complex_error_relative_to_max_signal':err,'pass':bool(err<1e-12)};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2));
if not r['pass']:raise ValueError('closure failed')
