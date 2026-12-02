from pathlib import Path
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='4'
import json,csv,sys,hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parent;S=P.parent/'stage2';root=P.parents[3];old=root/'work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1';sys.path.insert(0,str(old))
from extract_spectrum_v7 import build_sparse_transfer
N=2048; pitch=.0135
sol=json.loads((S/'wavelength_solution.json').read_text());rows=list(csv.DictReader((S/'stage2_calibration_centroids_v3.csv').open(encoding='utf8')));pts=[];orders=[];radii={};candidate=np.zeros((N,N),bool)
for m in range(44,132):
 rr=sorted((r for r in rows if int(r['order_m'])==m and int(r['fit_node']) and abs(float(r['slit_height_um']))<1e-12),key=lambda r:float(r['wavelength_nm']));lam=np.array([float(r['wavelength_nm']) for r in rr]);xy=np.array([[float(r['u_mm']),float(r['v_mm'])] for r in rr]);curve=PchipInterpolator(lam,xy,axis=0);dense=curve(np.linspace(lam.min(),lam.max(),1025));pts.append(dense);orders.extend([m]*len(dense));name='order_044_native_merged_v1.npz' if m==44 else ('order_045_native_v2p3.npz' if m==45 else f'order_{m:03d}_native_v4p3.npz');z=np.load(S/name);coords=z['coords_mm'];valid=z['valid'];cc=curve(z['wavelength_nm']);dist=np.linalg.norm(coords-cc[:,None,:],axis=2);r=float(np.max(dist[valid])/pitch+.75);radii[m]=r
 # Candidate mask derives only from centerline geometry and its frozen ray-envelope radius.
 for q in dense[::8]:
  rad=int(np.ceil(r))+2; ix=int(np.floor(q[0]/pitch+N/2));iy=int(np.floor(q[1]/pitch+N/2));candidate[max(0,iy-rad):min(N,iy+rad+1),max(0,ix-rad):min(N,ix+rad+1)]=True
 # Bounding rectangles join the sparse centerline samples without gaps.
 for a,b in zip(dense[::8][:-1],dense[::8][1:]):
  lo=np.floor(np.minimum(a,b)/pitch+N/2-r-2).astype(int);hi=np.ceil(np.maximum(a,b)/pitch+N/2+r+2).astype(int);candidate[max(0,lo[1]):min(N,hi[1]+1),max(0,lo[0]):min(N,hi[0]+1)]=True
points=np.vstack(pts);orderid=np.array(orders,np.int16);tree=cKDTree(points);active=np.flatnonzero(candidate.ravel());owner=np.full(N*N,-1,np.int16)
for s in range(0,len(active),40000):
 ids=active[s:s+40000];xy=np.column_stack(((ids%N-N/2+.5)*pitch,(ids//N-N/2+.5)*pitch));dist,idx=tree.query(xy,k=1,workers=4);own=orderid[idx];accept=dist/pitch<=np.array([radii[int(m)] for m in own]);owner[ids[accept]]=own[accept]
np.savez_compressed(P/'comsol_geometry_calibration_v1.npz',order_owner=owner.reshape(N,N),centerline_order_ids=orderid,centerline_points_mm=points,pixel_pitch_mm=pitch,pixel_count=N)
settings={'pixel_count':N,'pixel_pitch_mm':pitch,'lambda_min_nm':200.,'delta_lambda_nm':.01,'n_lambda_bins':40000,'science_exposure_s':.1,'flat_exposure_s':.1,'flat_W_per_nm':1e-12,'minimum_response_e_per_J':0.,'dark_e_per_pixel_s':.02,'read_noise_e_rms':3.,'wavelength_solution_path':str(S/'wavelength_solution.json')}
(P/'settings_v1.json').write_text(json.dumps(settings,indent=2));cal,stats=build_sparse_transfer(P/'comsol_geometry_calibration_v1.npz',settings);np.savez_compressed(P/'comsol_pixel_transfer_v1.npz',**cal);(P/'ownership_summary_v1.json').write_text(json.dumps({'candidate_pixels':len(active),'owned_pixels':int((owner>=0).sum()),'owner_source':'COMSOL calibration centroid curve and COMSOL native ray geometry only','tube_radius_pixels':radii,'transfer_stats':stats},indent=2));print(json.dumps(stats,indent=2),flush=True)
