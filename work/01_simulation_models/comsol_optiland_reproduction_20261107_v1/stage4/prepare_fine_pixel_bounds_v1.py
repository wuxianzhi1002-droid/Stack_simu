from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import numpy as np,json,sys
P=Path(__file__).resolve().parent;root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';sys.path.insert(0,str(old));from extract_spectrum_v7 import _lambda_xy
S=P.parent/'stage3';T=P.parent/'stage2';domain=sys.argv[1];calpath=S/'comsol_geometry_calibration_v1.npz' if domain=='comsol' else old/'extraction_calibration_phys_v2step001_geometryonly.npz';solpath=T/'wavelength_solution.json' if domain=='comsol' else old/'wavelength_solution.json';owner=np.load(calpath)['order_owner'];sol=json.loads(solpath.read_text());ids=np.flatnonzero(owner.ravel()>=0);row=ids//2048;col=ids%2048;u=(col-1024+.5)*.0135;v=(row-1024+.5)*.0135;lo=np.empty(len(ids));hi=np.empty(len(ids));half=.0135/2
for ms,mp in sol.items():
 mask=owner.ravel()[ids]==int(ms)
 if not mask.any():continue
 coords=np.stack([np.column_stack([u[mask]-half,v[mask]-half]),np.column_stack([u[mask]+half,v[mask]-half]),np.column_stack([u[mask]+half,v[mask]+half]),np.column_stack([u[mask]-half,v[mask]+half])],axis=1).reshape(-1,2);l=_lambda_xy(coords,mp).reshape(-1,4);lo[mask]=l.min(axis=1);hi[mask]=l.max(axis=1)
np.savez_compressed(P/f'fine_pixel_bounds_{domain}_v1.npz',pixel_id=ids.astype(np.uint32),lambda_min_nm=lo,lambda_max_nm=hi);print(domain,len(ids),flush=True)
