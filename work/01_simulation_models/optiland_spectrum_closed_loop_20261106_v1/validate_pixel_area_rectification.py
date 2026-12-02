"""Reproduce the 588.388647 nm pixel-area rectification convergence control."""
import csv, json
from pathlib import Path
import numpy as np
from pixel_area_rectification import redistribute_pixel_area
ROOT=Path(__file__).resolve().parents[3]
NEW=Path(__file__).resolve().parent
OLD=ROOT/"work/01_simulation_models/optiland_paper_camera_20261106_v1"
rows=[r for r in csv.DictReader((NEW/"calibration_centroids_raw.csv").open(encoding="utf-8-sig")) if int(r["order_m"])==44 and int(r["fit_node"])==1]
xy=np.array([[float(r["u_mm"]),float(r["v_mm"])] for r in rows]); lam=np.array([float(r["wavelength_nm"]) for r in rows])
origin=xy.mean(axis=0); scale=np.ptp(xy,axis=0)/2; lc=(lam.min()+lam.max())/2; ls=(lam.max()-lam.min())/2
terms=[(i,j) for i in range(4) for j in range(4-i)]
def design(q):
 q=(q-origin)/scale; return np.column_stack([q[:,0]**i*q[:,1]**j for i,j in terms])
coef=np.linalg.lstsq(design(xy),(lam-lc)/ls,rcond=None)[0]
def inverse(q): return design(q)@coef*ls+lc
z=np.load(OLD/"line_profile_dense_44_588nm.npz"); ix=z["refined_pixel_i"]; iy=z["refined_pixel_j"]; w=z["refined_weights"]*z["refined_intensity"]
ids=iy*2048+ix; unique,rev=np.unique(ids,return_inverse=True); energy=np.bincount(rev,weights=w)
centers=np.column_stack([(unique%2048-1023.5)*.0135,(unique//2048-1023.5)*.0135]); truth=588.3886472901999
edges=np.arange(truth-.3,truth+.3000001,.001); out=[]
for n in (1,2,4,8):
 prof,resid=redistribute_pixel_area(centers,energy,inverse,edges,subdivisions=n); half=prof.max()/2; above=np.flatnonzero(prof>=half); a,b=above[[0,-1]]
 left=(a-1)+(half-prof[a-1])/(prof[a]-prof[a-1]); right=b+(half-prof[b])/(prof[b+1]-prof[b]); fw=(right-left)*.001
 out.append({"subdivisions":n,"FWHM_nm":float(fw),"energy_relative_residual":resid,"centroid_nm":float(np.dot((edges[:-1]+edges[1:])/2,prof)/prof.sum()),"contiguous_half_max":bool(np.all(np.diff(above)==1))})
report={"status":"PIXEL_AREA_RECTIFICATION_CONTROL","source":"Frozen 588.3886472901999 nm order-44 CCD hit data; independent calibration fit uses 9-node x 5-height calibration centers from this task.","rays":int(len(w)),"occupied_pixels":int(len(unique)),"results":out,"last_step_FWHM_change_nm":abs(out[-1]["FWHM_nm"]-out[-2]["FWHM_nm"]),"interpretation":"Convergence control for the area-redistribution algorithm only; not a camera measurement or full-band resolution qualification."}
(NEW/"pixel_area_rectification_control.json").write_text(json.dumps(report,indent=2),encoding="utf-8"); print(json.dumps(report,indent=2))
