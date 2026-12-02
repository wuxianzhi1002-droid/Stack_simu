"""Independent full-CCD owner audit from raw COMSOL calibration and native geometry."""
from pathlib import Path
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='4'
import json,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
p=Path(__file__).resolve().parent;s=p.parent/'stage2';d=p.parent/'stage3'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def cp(m):return s/('order_044_native_merged_v1.npz' if m==44 else 'order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz')
pts=[];ids=[];radii={};checks={};sources=[]
for m in range(44,132):
 f=cp(m)
 with np.load(f) as z:
  xy=z['calibration_coords_mm'].reshape(17,5,96,2);ww=z['calibration_pupil_weights'].reshape(5,96);hh=z['calibration_height_um'].reshape(5,96)[:,0];j=int(np.flatnonzero(hh==0)[0]);cent=np.sum(xy[:,j]*ww[j,None,:,None],axis=1);train=np.arange(0,17,2);w=z['wavelength_nm'];curve=PchipInterpolator(w[train],cent[train],axis=0);pts.append(curve(np.linspace(w.min(),w.max(),1025)));ids.extend([m]*1025);dist=np.linalg.norm(z['coords_mm']-curve(w)[:,None,:],axis=2);radii[m]=float(dist[z['valid']].max()/.0135+.75);sources.append({'order':m,'cache_sha256':sha(f)})
points=np.vstack(pts);order=np.array(ids,np.int16);tree=cKDTree(points)
f=d/'comsol_geometry_calibration_v1.npz'
with np.load(f) as z:
 actual=z['order_owner'].ravel();checks['90200_new_centers']=points.shape==(90200,2) and np.max(abs(points-z['centerline_points_mm']))<1e-10;checks['center_order_ids']=np.array_equal(order,z['centerline_order_ids'])
expected=np.full(2048**2,-1,np.int16)
for start in range(0,len(expected),50000):
 pix=np.arange(start,min(start+50000,len(expected)));xy=np.column_stack(((pix%2048-1024+.5)*.0135,(pix//2048-1024+.5)*.0135));dd,ix=tree.query(xy,k=1,workers=4);oo=order[ix];keep=dd/.0135<=np.array([radii[int(m)] for m in oo]);expected[pix[keep]]=oo[keep]
wrong=np.flatnonzero(expected!=actual);checks['full_detector_owner_matches']=len(wrong)==0;checks['all88_owners_present']=set(np.unique(actual))=={-1,*range(44,132)}
r={'status':'PASS_STAGE3_SCIENCE_INDEPENDENT_OWNER' if all(checks.values()) else 'FAIL_STAGE3_SCIENCE_INDEPENDENT_OWNER','checks':{k:bool(v) for k,v in checks.items()},'owned_pixels':int((actual>=0).sum()),'owner_mismatches':len(wrong),'first_mismatches':wrong[:20].tolist(),'geometry_calibration_sha256':sha(f),'source_cache_hashes':sources,'scope':'Recompute all4194304 pixel owners from COMSOL calibration/native geometry, no science or flat arrays read. Confirms candidate optimization equals full-detector algorithm; not a throughput/line-width claim.'}
f=p/'stage3_owner_audit_v1.json'
if f.exists():raise FileExistsError(f)
f.write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps({k:r[k] for k in ['status','checks','owned_pixels','owner_mismatches']},indent=2));raise SystemExit(0 if all(checks.values()) else 1)
