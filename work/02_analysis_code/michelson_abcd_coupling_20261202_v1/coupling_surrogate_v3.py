"""Known circular-aperture factor times sparse independent log-coupling correction."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from coupling_surrogate import B,disk
POWERS=[(i,j) for i in range(4) for j in range(4-i)]
def features(x,y):return np.array([x**i*y**j for i,j in POWERS])
class Coupling:
 def __init__(self,waves=(200,219,249,299,400,499,600)):
  self.waves=np.array(waves,float);self.co=[];spec=json.loads((B/"calibration_spectral_design.json").read_text());mandatory=spec["calibration"];
  for w in waves:
   for a in mandatory:
    f=B/"calibration"/a["id"]/f"first_overlap_{w}.npz"
    if not f.exists():raise FileNotFoundError(f"missing required independently propagated spectral anchor: {f}")
  self.mid=[];self.min_c0=np.inf;self.rank=[];self.min_k=np.inf
  a=json.loads((B/"calibration_design.json").read_text())["calibration"]+json.loads((B/"calibration_extra_design.json").read_text())["calibration"]
  for w in waves:
   ends=[];mid=[]
   for L in [95.,105.]:
    X=[];Y=[]
    for q in [v for v in a if v["L_um"]==L]:
     f=B/"calibration"/q["id"]/f"first_overlap_{w}.npz"
     if not f.exists():continue
     z=np.load(f);k=z["K"][:,1];self.min_c0=min(self.min_c0,np.min(abs(z["cross"][:,0])));self.min_k=min(self.min_k,np.min(abs(k)));D=disk(w,q["beta_x_deg"],q["beta_y_deg"]);assert D>.05 and np.min(abs(k))>.05;X.append(features(q["beta_x_deg"]/.015,q["beta_y_deg"]/.015));Y.append(np.log(abs(k/D))+1j*np.angle(k/D))
    X=np.array(X);self.rank.append(int(np.linalg.matrix_rank(X)));assert self.rank[-1]==len(POWERS);ends.append(np.linalg.lstsq(X,np.array(Y),rcond=None)[0])
   self.co.append(ends)
   for L in [95.,99.,103.,105.]:
    q=next(q for q in a if q["L_um"]==L and q["beta_x_deg"]==q["beta_y_deg"]==0);k=np.load(B/"calibration"/q["id"]/f"first_overlap_{w}.npz")["K"][:,1];mid.append(np.log(abs(k))+1j*np.angle(k))
   self.mid.append(mid)
  self.co=np.array(self.co);self.mid=np.array(self.mid)
 def __call__(self,w,L,bx,by):
  w=np.asarray(w);assert np.all((w>=self.waves.min())&(w<=self.waves.max())) and 95<=L<=105 and abs(bx)<=.01500001 and abs(by)<=.01500001
  v=features(bx/.015,by/.015);t=(L-95)/10;vals=[]
  for k in range(len(self.waves)):
   c=(1-t)*self.co[k,0]+t*self.co[k,1];center=CubicSpline([95,99,103,105],self.mid[k],axis=0)(L);vals.append(v[1:]@c[1:]+center)
  vals=np.array(vals);delta=np.array([np.interp(w,self.waves,vals[:,i].real)+1j*np.interp(w,self.waves,vals[:,i].imag) for i in range(5)]);return disk(w,bx,by)[None,:]*np.exp(delta)
