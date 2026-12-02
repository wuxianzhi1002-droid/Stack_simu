"""First-return response from independent geometric anchors; no blind sample input."""
import json
from pathlib import Path
import numpy as np
from scipy.special import j1
from scipy.interpolate import CubicSpline
R=Path(__file__).resolve().parents[3];B=R/"work/04_results_and_datasets/michelson_abcd_coupling_20261202_v1"
def disk(w,bx,by):
 slope=np.tan(np.deg2rad([bx,by]));x=4*np.pi/np.asarray(w)*100000*np.linalg.norm(slope);return np.where(np.abs(x)>1e-12,2*j1(x)/np.where(x==0,1,x),1.)
def feature(x,y):return np.array([1.,x,y,x*x,y*y,x*y])
class Coupling:
 def __init__(self,waves=(200,400,600)):
  self.waves=np.array(waves,float);self.coeff=[];self.central=[];self.min_c0=np.inf
  design=json.loads((B/"calibration_design.json").read_text())["calibration"]
  for w in waves:
   ends=[];zeros=[]
   for L in [95.,105.]:
    group=[a for a in design if a["L_um"]==L];X=[];Y=[]
    for a in group:
     z=np.load(B/"calibration"/a["id"]/f"first_overlap_{w}.npz");self.min_c0=min(self.min_c0,np.min(abs(z["cross"][:,0])));X.append(feature(a["beta_x_deg"]/.015,a["beta_y_deg"]/.015));Y.append(z["K"][:,1]-disk(w,a["beta_x_deg"],a["beta_y_deg"]))
    ends.append(np.linalg.lstsq(np.array(X),np.array(Y),rcond=None)[0])
   self.coeff.append(ends)
   for L in [95.,99.,103.,105.]:
    a=next(a for a in design if a["L_um"]==L and not a["beta_x_deg"] and not a["beta_y_deg"]);z=np.load(B/"calibration"/a["id"]/f"first_overlap_{w}.npz");zeros.append(z["K"][:,1]-1.)
   self.central.append(zeros)
  self.coeff=np.array(self.coeff);self.central=np.array(self.central)
 def __call__(self,w,L,bx,by):
  w=np.asarray(w);assert np.all((w>=self.waves.min())&(w<=self.waves.max())) and 95<=L<=105 and abs(bx)<=.01500001 and abs(by)<=.01500001
  x,y=bx/.015,by/.015;t=(L-95)/10;v=feature(x,y);vals=[]
  for k in range(len(self.waves)):
   c=(1-t)*self.coeff[k,0]+t*self.coeff[k,1];center=CubicSpline([95,99,103,105],self.central[k],axis=0)(L);vals.append(v[1:]@c[1:]+center)
  vals=np.array(vals);delta=np.array([np.interp(w,self.waves,vals[:,i].real)+1j*np.interp(w,self.waves,vals[:,i].imag) for i in range(5)]);return disk(w,bx,by)[None,:]+delta
