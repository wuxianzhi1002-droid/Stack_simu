"""Build first RF SVD mode for each independent input polarization."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'rf_svd_basis0_01';O.mkdir(parents=True,exist_ok=False)
with np.load(R/'rf_path_basis_400_01/rf_path_basis.npz') as z:paths=z['paths'].copy();x=z['x_m'].copy();y=z['y_m'].copy();carrier=z['carrier'].copy()
with np.load(R/'rf_svd_400_01/basis_coefficients.npz') as z:U=z['U'].copy()
field=np.stack([np.einsum('j,jcyx->cyx',U[pol,:,0].conj(),paths[pol]) for pol in range(2)])
np.savez_compressed(O/'rf_return_central_400nm.npz',field=field,x_m=x,y_m=y,carrier=carrier,wavelength_nm=400.)
r={'scope':'First RF SVD basis vector per independent polarization, not physical standalone source. Used to independently verify basis propagation linearity.','output_sha256':hashlib.sha256((O/'rf_return_central_400nm.npz').read_bytes()).hexdigest()};(O/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))
