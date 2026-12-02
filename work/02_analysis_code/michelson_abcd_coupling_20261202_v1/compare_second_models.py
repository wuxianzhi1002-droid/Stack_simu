"""Compare angular interpolation on development geometry only; no final holdout."""
import json
import numpy as np
from scipy.interpolate import RBFInterpolator,CubicSpline
from coupling_second import disk2,B
base=json.loads((B/"calibration_design.json").read_text())["calibration"];extra=json.loads((B/"calibration_spectral_design.json").read_text())["calibration"];design=list({q["id"]:q for q in base+extra}.values());holds=json.loads((B/"calibration_design.json").read_text())["holdouts"];records=[]
for kernel,eps,deg in [("thin_plate_spline",None,1),("cubic",None,1),("quintic",None,2),("gaussian",.5,0),("gaussian",1.,0),("gaussian",2.,0),("multiquadric",1.,0),("linear",None,0)]:
 models=[];mid=[]
 for L in [95.,105.]:
  aa=[q for q in design if q["L_um"]==L];X=np.array([[q["beta_x_deg"]/.015,q["beta_y_deg"]/.015] for q in aa]);Y=np.array([np.load(B/"calibration"/q["id"]/"second_overlap_200.npz")["K"][:,2]-disk2(200,q["beta_x_deg"],q["beta_y_deg"]) for q in aa]);models.append(RBFInterpolator(X,np.c_[Y.real,Y.imag],kernel=kernel,epsilon=eps,degree=deg))
 for L in [95,99,103,105]:
  q=next(q for q in design if q["L_um"]==L and not q["beta_x_deg"] and not q["beta_y_deg"]);mid.append(np.load(B/"calibration"/q["id"]/"second_overlap_200.npz")["K"][:,2]-1)
 errors=[]
 for q in holds:
  x=np.array([[q["beta_x_deg"]/.015,q["beta_y_deg"]/.015]]);v=[]
  for model in models:
   a=model(x)[0]-model(np.zeros((1,2)))[0];v.append(a[:5]+1j*a[5:])
  t=(q["L_um"]-95)/10;pred=disk2(200,q["beta_x_deg"],q["beta_y_deg"])+(1-t)*v[0]+t*v[1]+CubicSpline([95,99,103,105],np.array(mid),axis=0)(q["L_um"]);true=np.load(B/"holdout"/q["id"]/"second_overlap_200.npz")["K"][:,2];errors.append(float(np.max(abs(pred-true))))
 records.append({"kernel":kernel,"epsilon":eps,"degree":deg,"per_holdout_max":errors,"worst":max(errors)})
(B/"second_200_development_rbf_reproduced.json").write_text(json.dumps({"scope":"development only, final holdouts remain unopened","records":records},indent=2));print("saved development model comparison")
