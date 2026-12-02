from __future__ import annotations
import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
s=importlib.util.spec_from_file_location("wave",HERE/"wavefront_huygens_pilot.py");w=importlib.util.module_from_spec(s);s.loader.exec_module(w)
RES=ROOT/"work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7";TAB=ROOT/"work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json";D=json.loads(TAB.read_text(encoding="utf-8"));src=next(x for x in D["nodes"] if int(x["fiber"])==5 and int(x["node"])==21);o=np.array([src["field_x_mm"],src["field_y_mm"],0.]);lam=365.5;order=61;p=w.pupil_data(o,lam,order,128,64);det=w.SURF["Fixed_8192_detector"];c=w.chief_detector(o,lam/1000,order);q0=det["P"]+np.r_[c["xy"],0.]@det["R"].T;W=p["opls"]+np.linalg.norm(q0[None,:]-p["points"],axis=1);W-=np.average(W,weights=p["weights"]);xy=p["local"][:,:2];scale=np.max(np.linalg.norm(xy,axis=1));u=xy[:,0]/scale;v=xy[:,1]/scale
# Deterministic azimuth-interleaved holdout: every fifth ray is excluded from each fit.
train=(np.arange(len(u))%5)!=0;test=~train
rows=[]
for deg in [2,3,4,5,6,8,10,12,14]:
 terms=[(i,j) for tot in range(deg+1) for i in range(tot,-1,-1) for j in [tot-i]];X=np.column_stack([u**i*v**j for i,j in terms]);coef=np.linalg.lstsq(X[train],W[train],rcond=None)[0];pred=X@coef;err=(pred-W)*1e6;eh=err[test];rows.append({"degree":deg,"terms":len(terms),"train_rms_nm":float(np.sqrt(np.mean(err[train]**2))),"holdout_rms_nm":float(np.sqrt(np.mean(eh**2))),"holdout_p95_abs_nm":float(np.percentile(abs(eh),95)),"holdout_max_abs_nm":float(np.max(abs(eh))),"fit_opd_rms_nm":float(np.sqrt(np.average(pred**2,weights=p["weights"])))})
res={"identity":"v57 actual OPD polynomial fit with deterministic held-out rays; not a PSF qualification","fiber":5,"source_node":21,"wavelength_nm":lam,"order":order,"angular_grid":[128,64],"rays":len(W),"projected_pupil_scale_mm":float(scale),"opd_rms_nm":float(np.sqrt(np.average(W**2,weights=p["weights"]))*1e6),"holdout_rule":"ray index modulo 5 equals zero held out","fits":rows,"runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest().upper(),"v60_source_sha256":hashlib.sha256(TAB.read_bytes()).hexdigest().upper()}
outdir=RES/"opd_polynomial_holdout_m61_f5_365p5";outdir.mkdir(parents=True,exist_ok=True);f=outdir/"result.json";f.write_text(json.dumps(res,indent=2)+"\n",encoding="utf-8");print(json.dumps(res));print("RESULT",f,hashlib.sha256(f.read_bytes()).hexdigest().upper())
