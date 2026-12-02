from pathlib import Path
import json,numpy as np
OUT=Path(__file__).resolve().parent
f=75.;off=25.;NA=.22
axis=np.array([off,0,off*off/(4*f)-f]);axis/=np.linalg.norm(axis);ey=np.array([0,1,0.]);ex=np.cross(ey,axis);ex/=np.linalg.norm(ex)
def disk(nr,na,r):return np.array([(r*np.sqrt((i+.5)/nr)*np.cos(2*np.pi*j/na),r*np.sqrt((i+.5)/nr)*np.sin(2*np.pi*j/na)) for i in range(nr) for j in range(na)])
def solve(nr,na):
 uv=disk(nr,na,NA);dirs=uv[:,0,None]*ex+uv[:,1,None]*ey+np.sqrt(1-np.sum(uv**2,axis=1))[:,None]*axis
 out=[];core=disk(4,8,.1);th=np.deg2rad(-15)
 for cen in [-1.6,-.8,0,.8,1.6]:
  counts=0
  for cu,cv in core:
   u=cen+cu;v=cv;u,v=u*np.cos(th)-v*np.sin(th),u*np.sin(th)+v*np.cos(th);S=np.array([0,0,f])+u*ex+v*ey
   A=dirs[:,0]**2+dirs[:,1]**2;B=2*(S[0]*dirs[:,0]+S[1]*dirs[:,1])-4*f*dirs[:,2];C=S[0]**2+S[1]**2-4*f*S[2]
   t=-2*C/(B+np.sqrt(B**2-4*A*C));hit=S+t[:,None]*dirs;inside=(t>0)&((hit[:,0]-off)**2+hit[:,1]**2<=12.5**2)
   counts+=int(inside.sum())
  out.append(counts/(len(core)*len(dirs)))
 return out
coarse=solve(16,128);fine=solve(32,256);area=json.loads((OUT/'entrance_preflight_v1.json').read_text())['selected']['acceptance_per_fiber']
x={'scope':'Independent analytic quadratic intersection benchmark, not Optiland output','coarse2048':coarse,'fine8192':fine,'fine_minus_coarse':(np.array(fine)-coarse).tolist(),'fine_minus_area_integral':(np.array(fine)-area).tolist(),'maximum_absolute_fine_area_difference':float(np.max(np.abs(np.array(fine)-area)))}
(OUT/'independent_full_NA_benchmark_v1.json').write_text(json.dumps(x,indent=2),encoding='utf8');print(json.dumps(x,indent=2))
