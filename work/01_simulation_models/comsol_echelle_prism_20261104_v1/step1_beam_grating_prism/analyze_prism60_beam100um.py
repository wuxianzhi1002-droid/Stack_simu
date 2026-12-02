from pathlib import Path
import csv,json
import numpy as np

rows=[]
for line in Path("evaluate_prism60_beam100um_stdout.log").read_text(encoding="utf-8",errors="replace").splitlines():
 if not line.startswith("RAY,"): continue
 parts=line.split(",")
 if len(parts)!=13: raise RuntimeError(f"Unexpected fields: {len(parts)}")
 vals=[float(v) for v in parts[1:]]
 rows.append(vals)
a=np.asarray(rows,dtype=float)
if a.shape!=(819,12): raise RuntimeError(f"Expected 819 rays, got {a.shape}")
if not np.all(np.isfinite(a)): raise RuntimeError("Nonfinite ray coordinates")
ref=a[(a[:,0]==2)&(a[:,1]==1)][0]
refpoint=ref[9:12]; direction=ref[9:12]-ref[6:9]; direction/=np.linalg.norm(direction)
cross=np.array([-direction[2],0,direction[0]]); cross/=np.linalg.norm(cross)
main=np.cross(direction,cross); main/=np.linalg.norm(main)
if main[1]<0: main=-main
out=[]
for row in a:
 d=row[9:12]-row[6:9];d/=np.linalg.norm(d)
 dot=np.dot(direction,d)
 if abs(dot)<1e-9: raise RuntimeError("parallel ray")
 p=row[9:12]+d*np.dot(direction,refpoint-row[9:12])/dot
 dr=p-refpoint
 out.append([int(row[0])+66,int(row[1]),row[2],row[3],row[4],np.dot(dr,main),np.dot(dr,cross)])
with Path("prism60_beam100um_plane_rays.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["order","ray_index","wavelength_nm","source_x_mm","source_y_mm","main_mm","cross_mm"]);w.writerows(out)
out=np.asarray(out); summary=[]
for order in (67,68,69):
 subset=out[out[:,0]==order]
 for wavelength in np.unique(subset[:,2]):
  p=subset[np.isclose(subset[:,2],wavelength,atol=1e-7,rtol=0)]
  chief=p[(np.abs(p[:,3])<1e-7)&(np.abs(p[:,4])<1e-7)]
  if len(chief)!=1 or len(p)!=91: raise RuntimeError(f"Invalid ray selection {order} {wavelength}: {len(p)}, {len(chief)}")
  summary.append({"order":order,"wavelength_nm":float(wavelength),"ray_count":len(p),"chief_main_mm":float(chief[0,5]),"chief_cross_mm":float(chief[0,6]),"mean_cross_mm":float(p[:,6].mean()),"std_cross_mm":float(p[:,6].std()),"cross_min_mm":float(p[:,6].min()),"cross_max_mm":float(p[:,6].max())})
Path("prism60_beam100um_plane_summary.json").write_text(json.dumps({"plane_point_mm":refpoint.tolist(),"plane_normal":direction.tolist(),"cross_axis":cross.tolist(),"main_axis":main.tolist(),"groups":summary},indent=2),encoding="utf-8")
for item in summary: print(item)
