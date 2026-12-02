from pathlib import Path
import importlib.util,json,hashlib,numpy as np
OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('pf',OUT/'design_entrance_preflight_v1.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
p.disk_original=p.disk
base=p.solve(75.,64,256)
def disk_refined(nr,na,r):
 if r==.1:return p.disk_original(3,32,r)
 return p.disk_original(nr,na,r)
p.disk=disk_refined
fine=p.solve(75.,64,256)
f=75.;off=25.;rad=12.5;S=np.array([0.,0.,f]);C=np.array([off,0.,off**2/(4*f)]);axis=(C-S)/np.linalg.norm(C-S);ey=np.array([0.,1.,0.]);ex=np.cross(ey,axis);ex/=np.linalg.norm(ex)
th=np.deg2rad(-15);source=[]
# Full 400um outside diameter edges retained for entrance support / obscuration.
for cen in [-1.6,-.8,0.,.8,1.6]:
 for a in np.linspace(0,2*np.pi,257):
  u=cen+.2*np.cos(a);v=.2*np.sin(a);u,v=u*np.cos(th)-v*np.sin(th),u*np.sin(th)+v*np.cos(th);source.append(S+u*ex+v*ey)
a=np.linspace(0,2*np.pi,4097);x=off+rad*np.cos(a);y=rad*np.sin(a);mir=np.column_stack((x,y,(x*x+y*y)/(4*f)))
# Original input reference plane -20 upstream of grating, local z=off²/(4f)+100-20.
ref=np.column_stack((x,y,np.full_like(x,off**2/(4*f)+80)))
pts=np.vstack((source,mir,ref));lo=pts.min(0);hi=pts.max(0)
result={'core32':base['acceptance_per_fiber'],'core96':fine['acceptance_per_fiber'],'core_refinement_absolute':(np.array(fine['acceptance_per_fiber'])-base['acceptance_per_fiber']).tolist(),'nominal_front_support_parent_mm':{'lo':lo.tolist(),'hi':hi.tolist(),'span':(hi-lo).tolist()},'support_scope':'source outside diameter, clear reflecting patch, central parallel output support at old input plane only; off-field actual ray envelope and real mount must be measured from native run','provisional_reserved_box_parent_mm':{'lo':[-20,-30,-10],'hi':[55,30,110],'span':[75,60,120]},'reserved_box_scope':'Design allocation, not validated actual mechanical mount or complete external connectors CAD.'}
(OUT/'independent_design_support_v1.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
