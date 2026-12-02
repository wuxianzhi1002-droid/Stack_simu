"""Research prototype: independent v57 chiefs plus validated single-point PSF translation for 37/91/181 core quadratures."""
from __future__ import annotations
import json,hashlib,sys,time
from pathlib import Path
import numpy as np
from scipy.ndimage import shift
ROOT=Path(__file__).resolve().parents[3];CODE=Path(__file__).resolve().parent;OUT=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7"
sys.path.insert(0,str(CODE));import wavefront_huygens_pilot as w
R=OUT/"python_psf_raster_v57_400nm_order56_f01_n21_16x64_sub0.5um.npz"
TABLES={37:ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json",91:ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68/source_node_table.json",181:ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71/source_node_table.json"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fwhm(x,y):
 y=np.asarray(y,float);x=np.asarray(x,float);pk=int(np.argmax(y));h=y[pk]/2
 L=next((i for i in range(pk-1,-1,-1) if y[i]<h<=y[i+1]),None);Rr=next((i for i in range(pk,len(y)-1) if y[i]>=h>y[i+1]),None)
 if L is None or Rr is None:return None
 xl=x[L]+(h-y[L])*(x[L+1]-x[L])/(y[L+1]-y[L]);xr=x[Rr]+(h-y[Rr])*(x[Rr+1]-x[Rr])/(y[Rr+1]-y[Rr]);return float(xr-xl)
def main():
 with np.load(R) as z: raw=z["intensity_yx"].astype(float);xs=z["x_um"];ys=z["y_um"];center=np.asarray(z["chief_local_mm"])*1000;disp=np.asarray(z["dispersion_local_um_per_nm"]);sub=float(z["subpixel_um"])
 dhat=disp/np.linalg.norm(disp);pix=9.;nsub=round(pix/sub);nx=len(xs);ny=len(ys);core_results=[]
 for n,path in TABLES.items():
  tab=json.loads(path.read_text(encoding="utf-8-sig"));nodes=[q for q in tab["nodes"] if q["fiber"]==1];nodes.sort(key=lambda q:q["node"]);assert len(nodes)==n
  weights=np.asarray([q["area_weight"] for q in nodes]);assert abs(weights.sum()-1)<1e-10
  acc=np.zeros_like(raw);chief_rows=[];clipw=0.;native_geom_error=[]
  for q,weight in zip(nodes,weights):
   org=np.array([q["field_x_mm"],q["field_y_mm"],0.]);c=w.chief_detector(org,.4,56)
   if c["status"]!="ok":raise RuntimeError({"fiber":1,"node":q["node"],"status":c})
   cxy=np.asarray(c["xy"]);dxy=(cxy-center/1000)*1000
   moved=shift(raw,shift=(dxy[1]/sub,dxy[0]/sub),order=1,mode="constant",cval=0.,prefilter=False)
   acc+=weight*moved;clipw+=weight*(1-float(moved.sum())/float(raw.sum()))
   native=np.asarray(q["chief_detector_local_mm"][:2]);native_geom_error.append(float(np.linalg.norm(cxy-native)))
   chief_rows.append({"node":q["node"],"source_xy_mm":org[:2].tolist(),"area_weight":float(weight),"python_chief_mm":cxy.tolist(),"native_chief_mm":native.tolist(),"chief_delta_vs_reference_um":dxy.tolist(),"python_native_chief_error_um":float(np.linalg.norm(cxy-native)*1000)})
  patch=nx//nsub;pixmap=acc.reshape(patch,nsub,patch,nsub).sum(axis=(1,3))*sub**2;xp=xs.reshape(patch,nsub).mean(axis=1);yp=ys.reshape(patch,nsub).mean(axis=1);PX,PY=np.meshgrid(xp,yp);s=(PX-center[0])*dhat[0]+(PY-center[1])*dhat[1];bins=np.floor((s+pix/2)/pix).astype(int);ids=np.arange(bins.min(),bins.max()+1);profile=np.asarray([pixmap[bins==b].sum() for b in ids]);fw=fwhm(ids*pix,profile);fw_nm=None if fw is None else fw/np.linalg.norm(disp)
  core_results.append({"core_nodes":n,"source_sampling_sha256":sha(path),"nodes_for_fiber1":len(nodes),"area_weight_sum":float(weights.sum()),"pixel_integrated_lsf_fwhm_um":fw,"pixel_integrated_lsf_fwhm_nm":fw_nm,"shifted_raster_clip_fraction_weighted":clipw,"max_python_vs_native_chief_error_um":max(native_geom_error),"profile_bins":ids.tolist(),"profile_power":profile.tolist(),"chiefs":chief_rows,"scope":"conditional on shape-translation approximation; not direct full-core diffraction"})
 out={"task_id":"TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","report_id":"REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01","version":"v7-core-translation-prototype","candidate":"v57 only","wavelength_nm":400,"order":56,"fiber":1,"basis_psf_raster":{"path":str(R.relative_to(ROOT)),"sha256":sha(R),"grid_yx":list(raw.shape),"subpixel_um":sub,"chief_local_mm":(center/1000).tolist(),"dispersion_um_per_nm":disp.tolist()},"fixed_extraction":{"aperture_pixels_yx":[int(nx/nsub),int(ny/nsub)],"pixel_pitch_um":9,"pixel_projection_direction_unit":dhat.tolist(),"wavelength_scale_um_per_nm":float(np.linalg.norm(disp)),"note":"engineering prototype fixed 81x81um patch around node21 chief; not a task-approved calibrated extraction window"},"core_quadrature_comparison":core_results,"limitations":["Intensity PSF for every core node is translated from a direct scalar point-source PSF; node-dependent amplitude/aberration is omitted.","Direct center-near(node21) and near-edge(node37) checks bound local FWHM variation only for fiber1; not a full spatial-field error bound.","Only one fiber, one wavelength and one order; physical prism hull, sensor package and multi-fiber crosstalk omitted.","Pixel integration sampled at 0.5um; fixed patch not yet calibrated with independent wavelength solutions."]}
 (OUT/"full_core_shift_convolution_400nm_f01.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");print(json.dumps([{k:x[k] for k in ("core_nodes","pixel_integrated_lsf_fwhm_nm","shifted_raster_clip_fraction_weighted","max_python_vs_native_chief_error_um")} for x in core_results],ensure_ascii=False,indent=2))
if __name__=="__main__":main()
