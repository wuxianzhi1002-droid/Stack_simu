"""Corrected seed metric compares adjacent orders at equal grating angle.

v11 same-wavelength order comparison is preserved as an inadequate diagnostic;
the nearest overlapping order instead has lambda'=m*lambda/(m+1).
"""
import sys,json,hashlib,importlib.util
from pathlib import Path
import numpy as np
from scipy.optimize import differential_evolution
C=Path(__file__).resolve().parent; ROOT=C.parents[2]; OUT=ROOT/'work/04_results_and_datasets'/C.name
P=C.with_name('multifiber_echelle_zemax_20261101_v11')/'format_seed_search.py'
spec=importlib.util.spec_from_file_location('seed_v11',P); base=importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
cache={}
oldindex=base.index
def index(m,w):
    if w not in cache:cache[w]=oldindex(m,w)
    return cache[w]
base.index=index
W=base.W; ORD=base.ORD
def metrics(x):
    xy,g=base.mapping(x); adjacent_w=W*ORD/(ORD+1); other,gn=base.mapping(x,adjacent_w,ORD+1)
    valid=adjacent_w>=.2
    if not np.all(g) or not np.all(gn[valid]) or not np.all(np.isfinite(xy)):return None
    sep=np.abs(other[valid,1]-xy[valid,1]);span=np.ptp(xy,axis=0)
    return {'span_mm':span.tolist(),'min_order_cross_separation_mm':float(sep.min()),'red_order_separation_mm':float(sep[-1])}
def objective(x):
    try:m=metrics(x)
    except Exception:return 1e8
    if m is None:return 1e8
    sp=np.array(m['span_mm']);gap=m['min_order_cross_separation_mm']
    return max(sp[0]-66,0)**2+max(sp[1]-66,0)**2+1e5*max(.30-gap,0)**2+.0001*np.sum(sp*sp)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'format_seed_search.json').exists():raise FileExistsError('preserve prior output')
    rows=[]
    for signs in [(1,1,-1),(1,-1,1),(1,1,1)]:
        bounds=[(25*s,65*s) if s>0 else (65*s,25*s) for s in signs]+[(-15,15)]*3
        r=differential_evolution(objective,bounds,popsize=12,maxiter=140,seed=20261101,polish=True,workers=1,tol=1e-6)
        row={'signs':signs,'x':r.x.tolist(),'objective':float(r.fun),'optimizer_success':bool(r.success),'nfev':r.nfev,'metrics':metrics(r.x)}
        rows.append(row);base.dump(OUT/'search_checkpoint.json',{'task_id':base.TASK,'report_id':base.REPORT,'candidates':rows});print(json.dumps(row),flush=True)
    best=min(rows,key=lambda r:r['objective']);faces,ref,ex,ey=base.prisms(best['x'])
    base.dump(OUT/'format_seed_search.json',{'task_id':base.TASK,'report_id':base.REPORT,'phase':'P1 direction seed only',
      'entry_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'dependency_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),
      'material':base.MAT,'candidates':rows,'best':best,'fixed_prism_normals':[[a.tolist(),b.tolist()] for a,b in faces],
      'camera_reference_direction':ref.tolist(),'camera_dispersion_axis':ex.tolist(),'camera_cross_axis':ey.tolist(),
      'limits':['Equal-angle neighboring-order metric is a candidate heuristic; native arrays/collisions required.','No imaging/PSF/finite body qualification.']})
if __name__=='__main__':main()
