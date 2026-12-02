"""Second-return absolute residual with Gaussian radial basis; development-selected."""
import json
import numpy as np
from scipy.interpolate import RBFInterpolator,CubicSpline
from coupling_surrogate import B
from coupling_second import disk2 as disk
class Second:
 def __init__(self,waves=(200,219,249,299,400,499,600)):
  self.waves=np.array(waves,float);self.f=[];self.mid=[];spec=json.loads((B/"calibration_spectral_design.json").read_text());mandatory=spec["calibration"];base=json.loads((B/"calibration_design.json").read_text())["calibration"];extras=json.loads((B/"calibration_extra_design.json").read_text())["calibration"];allcases={a["id"]:a for a in base+extras};self.min_c0=np.inf
  for w in waves:
   for a in mandatory:
    path=B/"calibration"/a["id"]/f"second_overlap_{w}.npz"
    if not path.exists():raise FileNotFoundError(f"missing required second-return spectral anchor: {path}")
   ends=[];mid=[]
   for L in [95.,105.]:
    cases=[a for a in allcases.values() if a["L_um"]==L and (B/"calibration"/a["id"]/f"second_overlap_{w}.npz").exists()];X=[];Y=[]
    for a in cases:
     z=np.load(B/"calibration"/a["id"]/f"second_overlap_{w}.npz");self.min_c0=min(self.min_c0,np.min(abs(z["cross"][:,0])));X.append([a["beta_x_deg"]/.015,a["beta_y_deg"]/.015]);Y.append(z["K"][:,2]-disk(w,a["beta_x_deg"],a["beta_y_deg"]))
    Y=np.array(Y);ends.append(RBFInterpolator(np.array(X),np.c_[Y.real,Y.imag],kernel="gaussian",epsilon=1.,degree=0))
   self.f.append(ends)
   for L in [95.,99.,103.,105.]:
    a=next(a for a in base if a["L_um"]==L and a["beta_x_deg"]==a["beta_y_deg"]==0);mid.append(np.load(B/"calibration"/a["id"]/f"second_overlap_{w}.npz")["K"][:,2]-1)
   self.mid.append(mid)
  self.mid=np.array(self.mid)
 def __call__(self,w,L,bx,by):
  w=np.asarray(w);assert np.all((w>=self.waves.min())&(w<=self.waves.max())) and 95<=L<=105 and abs(bx)<=.01500001 and abs(by)<=.01500001;x=np.array([[bx/.015,by/.015]]);t=(L-95)/10;vals=[]
  for k in range(len(self.waves)):
   arr=[]
   for F in self.f[k]:
    v=F(x)[0]-F(np.zeros((1,2)))[0];arr.append(v[:5]+1j*v[5:])
   center=CubicSpline([95,99,103,105],self.mid[k],axis=0)(L);vals.append((1-t)*arr[0]+t*arr[1]+center)
  vals=np.array(vals);delta=np.array([np.interp(w,self.waves,vals[:,i].real)+1j*np.interp(w,self.waves,vals[:,i].imag) for i in range(5)]);return disk(w,bx,by)[None,:]+delta
