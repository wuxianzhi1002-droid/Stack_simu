"""Build unique CCD pixel order ownership from calibration and flat geometry only."""
import csv,json
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
OUT=Path(__file__).resolve().parent; N=2048; PITCH=.0135; TAG="phys_v2step001"
def main():
 cal=json.loads((OUT/"wavelength_solution.json").read_text(encoding="utf-8")); raw=list(csv.DictReader((OUT/"calibration_centroids_raw.csv").open(encoding="utf-8-sig"))); tree_pts=[];tree_orders=[];radii={};order_meta={}
 for ms,mp in sorted(cal.items(),key=lambda x:int(x[0])):
  m=int(ms);rr=[r for r in raw if int(r["order_m"])==m and int(r["fit_node"]) and abs(float(r["slit_height_um"]))<1e-12];rr.sort(key=lambda r:float(r["wavelength_nm"]));lam=np.array([float(r["wavelength_nm"]) for r in rr]);xy=np.array([[float(r["u_mm"]),float(r["v_mm"])] for r in rr]);curve=PchipInterpolator(lam,xy,axis=0);dense=curve(np.linspace(lam.min(),lam.max(),1025));tree_pts.append(dense);tree_orders.extend([m]*len(dense));order_meta[m]={"lambda_lo_nm":float(lam.min()),"lambda_hi_nm":float(lam.max())}
  az=np.load(OUT/f"native_anchors/order_{m:03d}_anchors.npz");aw=np.asarray(az["wavelength_nm"],float);coords=np.asarray(az["coords_mm"],float);valid=np.asarray(az["valid"],bool);cc=curve(aw);dist=np.linalg.norm(coords-cc[:,None,:],axis=2);radii[m]=float(np.max(dist[valid])/PITCH+0.75)
 tree_pts=np.vstack(tree_pts);tree_orders=np.asarray(tree_orders,np.int16);tree=cKDTree(tree_pts)
 s=np.load(OUT/f"science_ccd_frame_{TAG}.npz");f=np.load(OUT/f"flat_ccd_frame_{TAG}.npz");se=s["expected_electrons"];fe=f["expected_electrons"];active=np.flatnonzero((se.ravel()>0)|(fe.ravel()>0));u=(active%N-N/2+.5)*PITCH;v=(active//N-N/2+.5)*PITCH;pts=np.column_stack([u,v]);owner=np.full(N*N,-1,np.int16);nearest=np.full(N*N,np.nan,np.float32);margin=np.full(N*N,np.nan,np.float32);ambig_by={m:0. for m in order_meta};ambig_count={m:0 for m in order_meta};unassigned=0
 for start in range(0,len(active),40000):
  q=pts[start:start+40000];d,ii=tree.query(q,k=32,workers=-1);oids=tree_orders[ii];own=oids[:,0];nearest[start:start+len(q)]=d[:,0]/PITCH
  different=oids!=own[:,None];d2=np.min(np.where(different,d,np.inf),axis=1);mg=(d2-d[:,0])/PITCH;margin[active[start:start+len(q)]]=mg
  accepted=d[:,0]/PITCH <= np.array([radii[int(m)] for m in own]);unassigned+=int(np.count_nonzero(~accepted));owner[active[start:start+len(q)][accepted]]=own[accepted]
  close=accepted&(mg<0.5)
  for m in np.unique(own[close]):
   mask=close&(own==m);ambig_count[int(m)]+=int(mask.sum());ambig_by[int(m)]+=float(np.sum(se.ravel()[active[start:start+len(q)][mask]]+fe.ravel()[active[start:start+len(q)][mask]]))
 owner=owner.reshape(N,N);np.savez_compressed(OUT/f"extraction_calibration_{TAG}.npz",order_owner=owner,centerline_order_ids=tree_orders,centerline_points_mm=tree_pts,pixel_pitch_mm=PITCH,pixel_count=N)
 summary={"status":"GEOMETRIC_UNIQUE_PIXEL_OWNERSHIP_BUILT","source":"wavelength_solution.json, calibration_centroids_raw.csv and frozen native anchor geometry; no science truth spectrum used","frame_tag":TAG,"active_pixels":int(len(active)),"owned_pixels":int(np.count_nonzero(owner>=0)),"unassigned_active_pixels":unassigned,"order_count":len(order_meta),"tube_radius_px":{str(m):r for m,r in radii.items()},"ambiguous_margin_threshold_px":0.5,"ambiguous_pixel_count":int(sum(ambig_count.values())),"ambiguous_signal_electrons_science_plus_flat":float(sum(ambig_by.values())),"ambiguous_by_order_count":{str(m):v for m,v in ambig_count.items()},"ambiguous_by_order_electrons":{str(m):v for m,v in ambig_by.items()},"pixel_owner_rule":"Nearest densely sampled monochromatic zero-height calibration centerline among all orders; retain active science/flat pixels only within order-specific radius derived from native geometric anchor extent; ties resolved by KD-tree nearest point; each pixel stores one order id or -1."}
 (OUT/f"extraction_ownership_{TAG}.json").write_text(json.dumps(summary,indent=2),encoding="utf-8");print(json.dumps({k:v for k,v in summary.items() if k not in ("tube_radius_px","ambiguous_by_order_count","ambiguous_by_order_electrons")},indent=2))
if __name__=="__main__":main()
