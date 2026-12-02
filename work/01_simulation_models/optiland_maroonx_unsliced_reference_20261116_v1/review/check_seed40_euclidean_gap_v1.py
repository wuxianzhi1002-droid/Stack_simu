from pathlib import Path
import importlib.util,json,math,time
import numpy as np
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1]
s=importlib.util.spec_from_file_location("u",T/"review/audit_seed_pupil_jacobian_v1.py");U=importlib.util.module_from_spec(s);s.loader.exec_module(U)
R=U.R;R.cross=U.S.cross
row=next(r for r in json.loads((T/"review/seed_full_span_v1.json").read_text(encoding="utf-8"))["survivors"] if r["seed_index"]==40)
def boxdist(a,b):
 return float(np.linalg.norm(np.maximum(np.maximum(a[0]-b[1],b[0]-a[1]),0)))
def run(arm,nodes,block,boundary):
 P=arm["parameters"];pixel=P["pixel"]/1000;groups=[]
 for m,lo,hi in R.science(P,arm["band_nm"]):
  for f in range(1,6):
   xy,_=R.mapped_group(P,arm["cross_model"],m,lo,hi,f,sum(arm["band_nm"])/2,nodes,boundary)
   if not np.isfinite(xy).all():raise ValueError("invalid sampled conditions")
   hulls=[]
   for k in range(0,nodes-1,block):
    pts=xy[k:min(nodes,k+block+1)].reshape(-1,2);h=pts[ConvexHull(pts).vertices]
    hulls.append((h,np.array([h.min(0),h.max(0)])))
   pts=xy.reshape(-1,2);groups.append((m,f,hulls,np.array([pts.min(0),pts.max(0)])))
 mins={k:10. for k in ["same_order","adjacent_order","nonadjacent_order"]};wit={};checked=0
 for j,A in enumerate(groups):
  for B in groups[j+1:]:
   kind="same_order" if A[0]==B[0] else ("adjacent_order" if abs(A[0]-B[0])==1 else "nonadjacent_order")
   if boxdist(A[3],B[3])>mins[kind]*pixel:continue
   for h,box in A[2]:
    for h2,box2 in B[2]:
     if boxdist(box,box2)>mins[kind]*pixel:continue
     checked+=1;d=R.hull_gap(h,h2)/pixel
     if d<mins[kind]:mins[kind]=d;wit[kind]=[[A[0],A[1]],[B[0],B[1]]]
 return dict(nodes=nodes,block=block,boundary=boundary,conservative_euclidean_min_gap_px=mins,witness=wit,checked_hull_pairs=checked,interpretation="Values capped at 10px by bounding-box exclusion; local convex hulls overestimate finite piecewise-linear image union, so positive gap is conservative for that sampled model. No native optics or continuum proof.")
start=time.time();arms=[]
for a in row["arms"]:
 levels=[]
 for spec in [(65,4,64),(129,2,64)]:
  q=run(a,*spec);levels.append(q);print(a["band_nm"],q,flush=True)
 arms.append(dict(band_nm=a["band_nm"],levels=levels))
out=dict(task_id="TASK_OPTILAND_MAROONX_UNSLICED_20261116_01",arms=arms,elapsed_s=time.time()-start,native_trace=False)
(T/"review/seed40_euclidean_gap_v1.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
