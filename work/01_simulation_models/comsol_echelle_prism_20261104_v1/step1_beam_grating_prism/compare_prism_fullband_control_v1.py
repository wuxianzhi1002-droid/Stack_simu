from pathlib import Path
import csv,json,math
import numpy as np
def load(path,allrays):
 d={}
 for line in Path(path).read_text(encoding="utf-8",errors="replace").splitlines():
  if line.startswith("RAY,"):
   x=[float(t) for t in line.split(",")[1:]]
   if x[1] in (0,1,2):d[(int(x[0])+59,int(x[1]))]=np.array(x)
 return d
a=load("evaluate_prism_fullband_v1_stdout.log",True);b=load("evaluate_prism_fullband_control_v1_stdout.log",False)
assert len(a)==len(b)==360
result=[]
for key in sorted(a):
 x,y=a[key],b[key]
 dx=x[9:12]-x[6:9];dy=y[9:12]-y[6:9]
 dx/=np.linalg.norm(dx);dy/=np.linalg.norm(dy)
 angle=math.degrees(math.acos(np.clip(np.dot(dx,dy),-1,1)))
 result.append({"order":key[0],"sample":key[1],"wavelength_nm":x[2],"glass_minus_control_angle_deg":angle,"final_position_difference_mm":float(np.linalg.norm(x[9:12]-y[9:12]))})
with open("prism_fullband_control_comparison_v1.csv","w",newline="",encoding="utf8") as f:
 w=csv.DictWriter(f,fieldnames=result[0]);w.writeheader();w.writerows(result)
print("count",len(result),"angle_range",min(x["glass_minus_control_angle_deg"] for x in result),max(x["glass_minus_control_angle_deg"] for x in result))
for o in (60,68,100,120,140,179):print([x for x in result if x["order"]==o and x["sample"]==1][0])
