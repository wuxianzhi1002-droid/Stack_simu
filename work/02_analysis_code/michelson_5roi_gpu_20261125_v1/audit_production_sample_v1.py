"""Read-only representative check of dependency audit on one completed wavelength."""
import hashlib,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];D=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data';P=ROOT/'output/gpu_fullband_01';meta=json.loads((D/'field_199.000000.json').read_text());seen=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for point in meta['source_tables']['5']:
 d=P/'wave_00199p000'/point['id'];r=json.loads((d/'report.json').read_text());m=json.loads((d/'manifest.json').read_text());assert r['wavelength_nm']==199 and r['mode']==point['id'] and m['dtype']=='float64/complex128'
 for pol in (0,1):
  rec=json.loads((d/f'pol{pol}.json').read_text());f=d/f'pol{pol}.npz';assert sha(f)==rec['checkpoint_sha256'] and rec['attempts'][-1]['max_error']<1e-3 and rec['svd_sample_relative']<=1e-6 and rec['svd_frobenius_relative_estimate']<=1e-6
  with np.load(f) as z:
   n=len(z['slow_opd_m']);assert n in (5,9,17,33) and z['gram_b'].shape==(n,5,13,13) and z['gram_cross_slow'].shape==(n,5,13,13) and all(np.all(np.isfinite(z[k])) for k in z.files)
  seen.append(n)
print(json.dumps({'wavelength_nm':199.,'mode_polarizations':len(seen),'node_counts':sorted(set(seen)),'pass':len(seen)==50}))
