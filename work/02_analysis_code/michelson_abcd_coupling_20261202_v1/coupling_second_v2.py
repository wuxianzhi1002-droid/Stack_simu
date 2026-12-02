"""Second return: model absolute complex residual, including near its zero."""
import json
import numpy as np
from scipy.special import j1
from scipy.interpolate import CubicSpline
from coupling_surrogate import B,feature
def disk2(w,bx,by):
 sl=np.tan(np.deg2rad([bx,by]));x=8*np.pi/np.asarray(w)*100000*np.linalg.norm(sl);return np.where(np.abs(x)>1e-12,2*j1(x)/np.where(x==0,1,x),1.)
class Second:
 def __init__(self,waves=(200,219,249,299,400,499,600)):
  self.waves=np.array(waves,float);self.co=[];self.mid=[];design=json.loads((B/"calibration_design.json").read_text())["calibration"];self.min_c0=np.inf
  for w in waves:
   ends=[];mid=[]
   for L in [95.,105.]:
    X=[];Y=[]
    for a in [a for a in design if a["L_um"]==L]:
     z=np.load(B/"calibration"/a["id"]/f"second_overlap_{w}.npz");self.min_c0=min(self.min_c0,np.min(abs(z["cross"][:,0])));X.append(feature(a["beta_x_deg"]/.015,a["beta_y_deg"]/.015));Y.append(z["K"][:,2]-disk2(w,a["beta_x_deg"],a["beta_y_deg"]))
    ends.append(np.linalg.lstsq(np.array(X),np.array(Y),rcond=None)[0])
   self.co.append(ends)
   for L in [95.,99.,103.,105.]:
    a=next(a for a in design if a["L_um"]==L and not a["beta_x_deg"] and not a["beta_y_deg"]);mid.append(np.load(B/"calibration"/a["id"]/f"second_overlap_{w}.npz")["K"][:,2]-1.)
   self.mid.append(mid)
  self.co=np.array(self.co);self.mid=np.array(self.mid)
 def __call__(self,w,L,bx,by):
  w=np.asarray(w);assert np.all((w>=self.waves.min())&(w<=self.waves.max())) and 95<=L<=105 and abs(bx)<=.01500001 and abs(by)<=.01500001
  v=feature(bx/.015,by/.015);t=(L-95)/10;vals=[]
  for k in range(len(self.waves)):
   c=(1-t)*self.co[k,0]+t*self.co[k,1];center=CubicSpline([95,99,103,105],self.mid[k],axis=0)(L);vals.append(v[1:]@c[1:]+center)
  vals=np.array(vals);delta=np.array([np.interp(w,self.waves,vals[:,i].real)+1j*np.interp(w,self.waves,vals[:,i].imag) for i in range(5)]);return disk2(w,bx,by)[None,:]+delta
