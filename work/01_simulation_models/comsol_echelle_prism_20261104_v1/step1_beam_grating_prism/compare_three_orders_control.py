from pathlib import Path
import json
import numpy as np
plane=json.loads(Path("three_orders_plane_summary_v1.json").read_text(encoding="utf-8"))
p0=np.array(plane["plane_point_mm"]); normal=np.array(plane["plane_normal"]); cross=np.array(plane["cross_axis"]); main=np.array(plane["main_axis"])
control=[]
for line in Path("evaluate_three_orders_control_stdout.log").read_text(encoding="utf-8",errors="replace").splitlines():
 if not line.startswith("RAY,"):continue
 x=np.array([float(v) for v in line.split(",")[1:]])
 d=x[9:12]-x[6:9];d/=np.linalg.norm(d);p=x[9:12]+d*np.dot(normal,p0-x[9:12])/np.dot(normal,d);r=p-p0
 control.append({"order":int(x[0])+66,"ray_index":int(x[1]),"wavelength_nm":x[2],"main_mm":float(np.dot(r,main)),"cross_mm":float(np.dot(r,cross))})
Path("three_orders_control_chief_v1.json").write_text(json.dumps(control,indent=2),encoding="utf-8")
for row in control:
 if row["ray_index"]==1:print(row)
