from pathlib import Path
import json, math
import numpy as np
OUT=Path(__file__).resolve().parent
NA=.22; D=25.; off=25.
def disk(nr,na,r):
 return np.array([(r*np.sqrt((i+.5)/nr)*np.cos(2*np.pi*j/na),r*np.sqrt((i+.5)/nr)*np.sin(2*np.pi*j/na)) for i in range(nr) for j in range(na)])
def solve(f,nr,na):
 p=disk(nr,na,D/2); x=p[:,0]+off; y=p[:,1]; z=(x*x+y*y)/(4*f); P=np.column_stack((x,y,z)); N=np.column_stack((-x/(2*f),-y/(2*f),np.ones(len(x))))
 S0=np.array([0.,0.,f]); C=np.array([off,0.,off*off/(4*f)]); ax=(C-S0)/np.linalg.norm(C-S0); ey=np.array([0.,1.,0.]); ex=np.cross(ey,ax); ex/=np.linalg.norm(ex)
 th=np.deg2rad(-15); core=disk(4,8,.1); ff=[]
 for cen in [-1.6,-.8,0.,.8,1.6]:
  sums=[]
  for u0,v0 in core:
   u=cen+u0; v=v0; u,v=u*np.cos(th)-v*np.sin(th),u*np.sin(th)+v*np.cos(th); S=S0+u*ex+v*ey
   d=P-S; r=np.linalg.norm(d,axis=1); dr=d/r[:,None]; cs=dr@ax; inside=(cs>=np.sqrt(1-NA*NA)); jac=cs*np.sum(N*(-d),axis=1)/(r**3)
   sums.append(np.mean(np.where(inside,jac,0.))*np.pi*(D/2)**2/(np.pi*NA**2))
  ff.append(float(np.mean(sums)))
 return {'f_parent_mm':f,'R_mm':2*f,'k':-1.,'aperture_D_mm':D,'offset_mm':off,'axis_to_focus_distance_mm':float(np.linalg.norm(C-S0)),'acceptance_per_fiber':ff,'minimum_acceptance':min(ff),'mirror_xy_grid':[nr,na],'weighting':'uniform fiber area and uniform radiance: cos(theta_source)*dOmega; full NA=.22 denominator'}
def main():
 rows=[solve(f,32,128) for f in [70.,75.,80.,85.]]
 fine=solve(75.,64,256)
 out={'candidates':rows,'selected':fine,'fine_minus_coarse':(np.array(fine['acceptance_per_fiber'])-np.array(rows[1]['acceptance_per_fiber'])).tolist(),'scope':'Independent solid-angle integration only; native mirror and downstream not yet run.'}
 (OUT/'entrance_preflight_v1.json').write_text(json.dumps(out,indent=2),encoding='utf8'); print(json.dumps(out,indent=2))
if __name__=='__main__': main()
