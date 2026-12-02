from pathlib import Path
import csv,json
import numpy as np
import matplotlib.pyplot as plt
rows=[]
for line in Path("evaluate_prism_fullband_v1_stdout.log").read_text(encoding="utf-8",errors="replace").splitlines():
 if line.startswith("RAY,"):
  v=line.split(","); rows.append([float(x) for x in v[1:]])
a=np.array(rows)
assert a.shape==(32760,12), a.shape
assert np.isfinite(a).all()
ref=a[(a[:,0]==9)&(a[:,1]==1)][0]
p0=ref[9:12]; d0=ref[9:12]-ref[6:9];d0/=np.linalg.norm(d0)
cross=np.array([-d0[2],0,d0[0]]);cross/=np.linalg.norm(cross)
main=np.cross(d0,cross);main/=np.linalg.norm(main)
if main[1]<0:main=-main
result=[]
for outer in range(1,121):
 order=outer+59
 for index in range(3):
  g=a[(a[:,0]==outer)&((a[:,1].astype(int)%3)==index)]
  if len(g)!=91:raise RuntimeError((order,index,len(g)))
  ds=g[:,9:12]-g[:,6:9]; length=np.linalg.norm(ds,axis=1)
  if np.any(length<1e-9):raise RuntimeError((order,index,"zero directions"))
  ds/=length[:,None]; dots=ds@d0
  if np.any(np.abs(dots)<1e-6):raise RuntimeError((order,index,"parallel"))
  t=((p0-g[:,9:12])@d0)/dots
  xyz=g[:,9:12]+ds*t[:,None]; uv=(xyz-p0)@np.stack([main,cross],axis=1)
  chief=uv[0]; u,v=uv[:,0],uv[:,1]; direction=ds[0]
  result.append({"order":order,"sample":index,"wavelength_nm":g[0,2],"chief_main_mm":chief[0],"chief_cross_mm":chief[1],"cross_min_mm":v.min(),"cross_max_mm":v.max(),"main_min_mm":u.min(),"main_max_mm":u.max(),"normal_dot":dots[0],"projection_from_last_mm":t[0],"dx":direction[0],"dy":direction[1],"dz":direction[2]})
with open("prism_fullband_samples_v1.csv","w",newline="",encoding="utf8") as f:
 w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
centers=[r for r in result if r["sample"]==1]
interval=[]
for a1,b1 in zip(centers,centers[1:]):
 ov=min(a1["cross_max_mm"],b1["cross_max_mm"])-max(a1["cross_min_mm"],b1["cross_min_mm"])
 interval.append({"order1":a1["order"],"order2":b1["order"],"separation_um":abs(a1["chief_cross_mm"]-b1["chief_cross_mm"])*1000,"cross_overlap_um":max(0,float(ov)*1000)})
summary={"orders":len(centers),"total_rays":len(a),"ref_plane_point_mm":p0.tolist(),"ref_plane_normal":d0.tolist(),"center_min_wavelength_nm":min(r["wavelength_nm"] for r in centers),"sample_min_nm":float(a[:,2].min()),"sample_max_nm":float(a[:,2].max()),"center_normal_dot_min":min(r["normal_dot"] for r in centers),"center_normal_dot_max":max(r["normal_dot"] for r in centers),"adjacent_center_cross_projection_overlap_count":sum(i["cross_overlap_um"]>0 for i in interval),"adjacent_center_pairs":interval}
Path("prism_fullband_summary_v1.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
fig,ax=plt.subplots(2,1,figsize=(11,8),constrained_layout=True)
w=np.array([r["wavelength_nm"] for r in centers]); x=np.array([r["chief_main_mm"] for r in centers]);y=np.array([r["chief_cross_mm"] for r in centers]);lo=np.array([r["cross_min_mm"] for r in centers]);hi=np.array([r["cross_max_mm"] for r in centers])
ax[0].plot(w,y,".-",ms=3);ax[0].fill_between(w,lo,hi,alpha=.25);ax[0].set(xlabel="Order center wavelength (nm)",ylabel="Cross position on virtual plane (mm)",title="120 sampled orders: center rays and sampled cross spans")
ax[1].plot([r["wavelength_nm"] for r in centers[:-1]],[i["separation_um"] for i in interval],label="center-ray separation");ax[1].plot([r["wavelength_nm"] for r in centers[:-1]],[i["cross_overlap_um"] for i in interval],label="projected beam overlap");ax[1].set(xlabel="Order center wavelength (nm)",ylabel="Distance (µm)");ax[1].legend()
for q in ax:q.grid(alpha=.3)
fig.suptitle("Geometric rays only: no absorption, diffraction or detector",fontsize=12)
fig.savefig("prism_fullband_summary_v1.png",dpi=160)
print(json.dumps({k:v for k,v in summary.items() if k!="adjacent_center_pairs"},indent=2))
for i in [0,8,40,60,80,119]:print(centers[i])
