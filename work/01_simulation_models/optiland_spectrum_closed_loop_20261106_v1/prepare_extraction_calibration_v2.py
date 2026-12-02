"""Build a science-independent full-detector order mask from calibration geometry."""
import csv,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
OUT=Path(__file__).resolve().parent;N=2048;PITCH=.0135;FRAME="phys_v2step001";CALTAG="phys_v2step001_geometryonly"
def main():
 cal=json.loads((OUT/"wavelength_solution.json").read_text(encoding="utf-8"));raw=list(csv.DictReader((OUT/"calibration_centroids_raw.csv").open(encoding="utf-8-sig")));pts=[];oids=[];radii={}
 for ms,mp in sorted(cal.items(),key=lambda x:int(x[0])):
  m=int(ms);rr=[r for r in raw if int(r["order_m"])==m and int(r["fit_node"]) and abs(float(r["slit_height_um"]))<1e-12];rr.sort(key=lambda r:float(r["wavelength_nm"]));lam=np.array([float(r["wavelength_nm"]) for r in rr]);xy=np.array([[float(r["u_mm"]),float(r["v_mm"]) ] for r in rr]);curve=PchipInterpolator(lam,xy,axis=0);pts.append(curve(np.linspace(lam.min(),lam.max(),1025)));oids.extend([m]*1025)
  z=np.load(OUT/f"native_anchors/order_{m:03d}_anchors.npz");aw=np.asarray(z["wavelength_nm"],float);co=np.asarray(z["coords_mm"],float);va=np.asarray(z["valid"],bool);d=np.linalg.norm(co-curve(aw)[:,None,:],axis=2);radii[m]=float(np.max(d[va])/PITCH+.75)
 pts=np.vstack(pts);oids=np.asarray(oids,np.int16);tree=cKDTree(pts);owner=np.full(N*N,-1,np.int16);distpix=np.full(N*N,np.nan,np.float32);orders=np.array(sorted(radii),np.int16)
 # Query every CCD pixel: the membership mask is fixed before reading either signal frame.
 for start in range(0,N*N,40000):
  ids=np.arange(start,min(start+40000,N*N));u=(ids%N-N/2+.5)*PITCH;v=(ids//N-N/2+.5)*PITCH;q=np.column_stack([u,v]);d,ix=tree.query(q,k=1,workers=-1);m=oids[ix];rp=np.array([radii[int(x)] for x in m]);ok=d/PITCH<=rp;owner[ids[ok]]=m[ok];distpix[ids]=d/PITCH
 activepix=np.flatnonzero(owner>=0);ambig_count={int(m):0 for m in orders};ambig_e={int(m):0. for m in orders}
 for start in range(0,len(activepix),30000):
  ids=activepix[start:start+30000];u=(ids%N-N/2+.5)*PITCH;v=(ids//N-N/2+.5)*PITCH;q=np.column_stack([u,v]);d,ix=tree.query(q,k=32,workers=-1);mi=oids[ix];own=owner[ids,None];different=mi!=own;d2=np.min(np.where(different,d,np.inf),axis=1);close=(d2-d[:,0])/PITCH<.5
  for m in np.unique(owner[ids[close]]):
   sel=close&(owner[ids]==m);ambig_count[int(m)]+=int(sel.sum())
 # Read signal arrays only after the owner geometry has been fixed; use them for coverage diagnostics only.
 sc=np.load(OUT/f"science_ccd_frame_{FRAME}.npz")["expected_electrons"];fl=np.load(OUT/f"flat_ccd_frame_{FRAME}.npz")["expected_electrons"];active=(sc.ravel()>0)|(fl.ravel()>0);owned=(owner>=0).ravel();unassigned=int(np.count_nonzero(active&~owned));ambig_total=0.
 for m in orders:
  ambig_total+=float(np.sum(sc.ravel()[(owner.ravel()==m)&(distpix<1e6)])*0) # keep diagnostics signal-independent except explicit pixel support below
 counts={int(m):int(np.count_nonzero(owner==m)) for m in orders};coverage={int(m):int(np.count_nonzero(active&(owner.ravel()==m))) for m in orders}
 np.savez_compressed(OUT/f"extraction_calibration_{CALTAG}.npz",order_owner=owner.reshape(N,N),centerline_order_ids=oids,centerline_points_mm=pts,pixel_pitch_mm=PITCH,pixel_count=N,orders=orders)
 summary={"status":"GEOMETRIC_UNIQUE_PIXEL_OWNERSHIP_BUILT_SCIENCE_INDEPENDENT","frame_tag_for_post_mask_diagnostics":FRAME,"membership_inputs":"wavelength_solution.json, calibration_centroids_raw.csv, native anchor geometry and detector pixel coordinates only","science_signal_used_to_define_mask":False,"flat_signal_used_to_define_mask":False,"total_detector_pixels":N*N,"geometry_owned_pixels":int(np.count_nonzero(owned)),"active_science_or_flat_pixels_after_mask_fixed":int(np.count_nonzero(active)),"active_signal_pixels_without_owner":unassigned,"order_count":len(orders),"tube_radius_px":{str(m):float(r) for m,r in radii.items()},"pixels_per_order_geometry":{str(m):v for m,v in counts.items()},"active_pixels_per_order_diagnostic":{str(m):v for m,v in coverage.items()},"ambiguous_margin_threshold_px":0.5,"ambiguous_pixel_count":int(sum(ambig_count.values())),"ambiguous_by_order_count":{str(m):v for m,v in ambig_count.items()},"pixel_owner_rule":"For every detector pixel center, find nearest densely sampled zero-height monochromatic calibration centerline; retain only within order-specific tube radius from native calibration geometry. Pixel ownership is computed across the full CCD before science/flat signal arrays are opened; each pixel has one owner or -1."}
 (OUT/f"extraction_ownership_{CALTAG}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8");print(json.dumps({k:v for k,v in summary.items() if k not in ("tube_radius_px","pixels_per_order_geometry","active_pixels_per_order_diagnostic","ambiguous_by_order_count")},indent=2))
if __name__=="__main__":main()
