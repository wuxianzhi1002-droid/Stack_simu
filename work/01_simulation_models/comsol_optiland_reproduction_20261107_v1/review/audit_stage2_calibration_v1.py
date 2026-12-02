"""Independent stage2 calibration provenance, train/held-out split, and inverse wavelength-map audit."""
from pathlib import Path
import argparse,csv,hashlib,json
import numpy as np
p=Path(__file__).resolve().parent;task=p.parent;stage=task/"stage2"
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def design(xy,mp,terms):
 q=(xy-np.array(mp["origin"]))/np.array(mp["scale"])
 return np.column_stack([q[:,0]**i*q[:,1]**j for i,j in terms])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);args=ap.parse_args()
 solpath=stage/"wavelength_solution.json";maps=json.loads(solpath.read_text(encoding="utf-8"))
 checks={"all_88_order_maps":set(map(int,maps))==set(range(44,132))};metrics=[]
 csvpath=stage/"stage2_calibration_centroids_v3.csv"
 with csvpath.open(encoding="utf-8",newline="") as fp:rows=list(csv.DictReader(fp))
 fitrows={}
 for r in rows:fitrows.setdefault(int(r["order_m"]),[]).append(r)
 checks["88_calibration_tables"]=set(fitrows)==set(range(44,132))
 cal_source=np.loadtxt(stage/"stage2_calibration_source_v1.csv",delimiter=",",skiprows=1)
 source_heights=cal_source[:,-1].reshape(5,96)[:,0]
 for m in range(44,132):
  prefix=f"m{m}:";cache=stage/(f"order_044_native_merged_v1.npz" if m==44 else f"order_045_native_v2p3.npz" if m==45 else f"order_{m:03d}_native_v4p3.npz")
  z=np.load(cache,allow_pickle=False);w=z["wavelength_nm"];xy=z["calibration_coords_mm"].reshape(17,5,96,2)
  weights=z["calibration_pupil_weights"].reshape(5,96);heights=z["calibration_height_um"].reshape(5,96)
  checks[prefix+"native_cal_valid"]=z["calibration_valid"].all()
  checks[prefix+"pupil_normalization"]=np.max(abs(weights.sum(axis=1)-1))<1e-12
  checks[prefix+"known_height_sources"]=np.array_equal(heights,cal_source[:,-1].reshape(5,96)) and np.array_equal(source_heights,np.array([0.,-15.,-7.5,7.5,15.]))
  centroid=np.sum(xy*weights[None,:,:,None],axis=2)
  train=np.arange(0,17,2);held=np.arange(1,17,2);tx=centroid[train].reshape(-1,2);tl=np.repeat(w[train],5)
  mp=maps[str(m)];terms=[tuple(t) for t in mp["terms"]];coef=np.array(mp["coef"])
  checks[prefix+"cubic_terms"]=len(terms)==10 and set(terms)=={(i,j) for i in range(4) for j in range(4-i)} and coef.shape==(10,) and np.isfinite(coef).all()
  checks[prefix+"train_only_origin_scale"]=np.max(abs(np.array(mp["origin"])-tx.mean(axis=0)))<1e-10 and np.max(abs(np.array(mp["scale"])-np.ptp(tx,axis=0)/2))<1e-10
  checks[prefix+"train_only_lambda_scale"]=abs(mp["lambda_center"]-(tl.min()+tl.max())/2)<1e-10 and abs(mp["lambda_scale"]-(tl.max()-tl.min())/2)<1e-10
  X=design(tx,mp,terms);own,_,rank,_=np.linalg.lstsq(X,(tl-mp["lambda_center"])/mp["lambda_scale"],rcond=None)
  checks[prefix+"fit_rank_10"]=rank==10
  allxy=centroid.reshape(-1,2);B=design(allxy,mp,terms);pred=(B@coef*mp["lambda_scale"]+mp["lambda_center"]).reshape(17,5)
  ownpred=B@own*mp["lambda_scale"]+mp["lambda_center"]
  checks[prefix+"independent_refit_predictions"]=np.max(abs(ownpred-pred.ravel()))<1e-6
  err=pred-w[:,None];held_err=err[held];scaled=(allxy-np.array(mp["origin"]))/np.array(mp["scale"]);grad=np.zeros((85,2))
  for c,(i,j) in zip(coef,terms):
   if i:grad[:,0]+=c*i*scaled[:,0]**(i-1)*scaled[:,1]**j/mp["scale"][0]*mp["lambda_scale"]
   if j:grad[:,1]+=c*j*scaled[:,0]**i*scaled[:,1]**(j-1)/mp["scale"][1]*mp["lambda_scale"]
  pix=(err.ravel()/(.0135*np.linalg.norm(grad,axis=1))).reshape(17,5)
  checks[prefix+"heldout_residual_budget"]=np.max(abs(held_err))<.002 and np.max(abs(pix[held]))<.05
  rr=fitrows[m]
  checks[prefix+"85_rows_45_train_40_held"]=len(rr)==85 and sum(int(r["fit_node"]) for r in rr)==45
  rowok=True
  for r in rr:
   k=int(r["node_index"]);h=int(np.argmin(abs(source_heights-float(r["slit_height_um"]))))
   rowok &= int(r["fit_node"])==int(k%2==0) and abs(float(r["wavelength_nm"])-w[k])<1e-10 and np.linalg.norm(np.array([float(r["u_mm"]),float(r["v_mm"])])-centroid[k,h])<1e-10 and abs(float(r["lambda_pred_nm"])-pred[k,h])<1e-7
  checks[prefix+"centroid_rows_and_heldout_labels"]=rowok
  metrics.append({"order":m,"fit_points":45,"heldout_points":40,"heldout_max_nm":float(abs(held_err).max()),"heldout_max_normal_pixel":float(abs(pix[held]).max()),"cache":cache.name,"cache_sha256":sha(cache)})
 checks={k:bool(v) for k,v in checks.items()};ok=all(checks.values())
 report={"task_id":"TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01","status":"PASS_STAGE2_INDEPENDENT_CALIBRATION_AUDIT" if ok else "FAIL_STAGE2_INDEPENDENT_CALIBRATION_AUDIT","checks":checks,"orders":metrics,"solution_sha256":sha(solpath),"centroid_csv_sha256":sha(csvpath),"scope":"Known monochromatic COMSOL calibration inputs only,45 fit and40 heldout centroids/order; checks inverse map and legacy extractor interface. Does not use science truth or certify real hardware calibration."}
 out=p/args.output
 if out.parent!=p or out.exists():raise ValueError("new scoped output required")
 out.write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps({"status":report["status"],"checks":len(checks),"failed":[k for k,v in checks.items() if not v],"max_heldout_nm":max(x["heldout_max_nm"] for x in metrics),"max_heldout_normal_pixel":max(x["heldout_max_normal_pixel"] for x in metrics)},indent=2))
 raise SystemExit(0 if ok else 1)
if __name__=="__main__":main()
