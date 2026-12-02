"""Direction-only candidate search; not native imaging or qualification.

Three finite-prism face directions are fixed for all wavelength/order/channel.
The search helps choose a native prescription; output has no PSF status.
"""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution
C=Path(__file__).resolve().parent; ROOT=C.parents[2]; OUT=ROOT/'work/04_results_and_datasets'/C.name
sys.path.insert(0,str(C.with_name('multifiber_echelle_zemax_20261101_v8')))
from native_common import material_block,index,dump
TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'; REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
MAT=material_block('HERAEUS','SUPRASIL_1_2A')
def norm(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def snell(d,n,ni,nt):
    dot=np.sum(d*n,axis=-1,keepdims=True); tang=(np.asarray(ni)/np.asarray(nt))[...,None]*(d-dot*n)
    val=1-np.sum(tang*tang,axis=-1,keepdims=True)
    return tang+np.sqrt(np.maximum(val,0))*n,val[...,0]>=0
alpha=np.deg2rad(63.435); Rg=np.array([[0,-np.cos(alpha),np.sin(alpha)],[1,0,0],[0,np.sin(alpha),np.cos(alpha)]])
def grating(w,m):
    t=-np.sin(alpha)+np.asarray(w)*np.asarray(m)*.079
    d=np.stack((np.zeros_like(t),t,np.sqrt(np.maximum(0,1-t*t))),axis=-1)@Rg.T
    return d,np.abs(t)<=1
D0=grating(np.array(.4),np.array(57))[0]
def prisms(x):
    faces=[]; d=D0.copy(); n0=index(MAT,.4); ey=np.array([0.,1.,0.])
    for A,off in zip(x[:3],x[3:]):
        sign=np.sign(A); a=np.deg2rad(A); i=sign*np.arcsin(n0*np.sin(abs(a)/2))+np.deg2rad(off)
        cross=norm(ey-d*(ey@d)); n1=np.cos(i)*d+np.sin(i)*cross; n2=np.cos(i-a)*d+np.sin(i-a)*cross
        inside,_=snell(d,n1,1,n0); out,ok=snell(inside,n2,n0,1)
        faces.append((n1,n2)); d=norm(out)
    cross=norm(ey-d*(ey@d)); disp=norm(np.cross(cross,d))
    return faces,d,disp,cross
W=np.arange(.2,.6000001,.002); ORD=np.rint(2*np.sin(alpha)/(W*.079)).astype(int)
def mapping(x,w=W,m=ORD):
    faces,ref,ex,ey=prisms(x); d,good=grating(w,m); n=np.asarray([index(MAT,float(t)) for t in np.ravel(w)]).reshape(np.shape(w))
    for n1,n2 in faces:
        d,g=snell(d,n1,1,n); good &= g
        d,g=snell(d,n2,n,1); good &= g
    den=d@ref; xy=350*np.stack((d@ex,d@ey),axis=-1)/den[...,None]
    good &= den>0
    return xy,good
def metrics(x):
    xy,g=mapping(x); nextxy,gn=mapping(x,W,ORD+1)
    if not np.all(g&gn) or not np.all(np.isfinite(xy)): return None
    # Same-wavelength order separation normal to main dispersion; fibers have 80um*.7=56um pitch.
    sep=np.abs(nextxy[:,1]-xy[:,1]); span=np.ptp(xy,axis=0)
    return {'span_mm':span.tolist(),'min_order_cross_separation_mm':float(sep.min()),'red_order_separation_mm':float(sep[-1]),'xy':xy,'order':ORD}
def objective(x):
    try: m=metrics(x)
    except Exception: return 1e8
    if m is None:return 1e8
    span=np.array(m['span_mm']); gap=m['min_order_cross_separation_mm']
    return max(span[0]-66,0)**2+max(span[1]-66,0)**2+1e5*max(.30-gap,0)**2+.001*np.sum(span*span)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'format_seed_search.json').exists():raise FileExistsError('preserve prior search')
    rows=[]
    for signs in [(1,1,-1),(1,-1,1),(1,1,1)]:
        bounds=[(25*s,65*s) if s>0 else (65*s,25*s) for s in signs]+[(-15,15)]*3
        r=differential_evolution(objective,bounds,popsize=12,maxiter=100,tol=1e-6,seed=20261101,polish=True,workers=1)
        m=metrics(r.x); row={'signs':signs,'x':r.x.tolist(),'objective':float(r.fun),'optimizer_success':bool(r.success),'nfev':r.nfev,
           'metrics':{k:v for k,v in m.items() if k not in ('xy','order')} if m else None}
        rows.append(row); dump(OUT/'search_checkpoint.json',{'task_id':TASK,'report_id':REPORT,'candidates':rows})
        print(json.dumps(row),flush=True)
    best=min(rows,key=lambda r:r['objective']); x=np.array(best['x']); faces,ref,ex,ey=prisms(x)
    report={'task_id':TASK,'report_id':REPORT,'phase':'P1 seed search only','source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
     'material':MAT,'candidates':rows,'best':best,'fixed_prism_normals':[[a.tolist(),b.tolist()] for a,b in faces],
     'camera_reference_direction':ref.tolist(),'camera_dispersion_axis':ex.tolist(),'camera_cross_axis':ey.tolist(),
     'limitations':['direction only, no native geometry/finite apertures/aberration/PSF qualification','working-order seed; actual all-reachable-order native scan remains required']}
    dump(OUT/'format_seed_search.json',report)
if __name__=='__main__':main()
