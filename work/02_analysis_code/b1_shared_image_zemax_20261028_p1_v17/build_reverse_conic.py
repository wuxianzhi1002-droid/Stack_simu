"""v17 sensitivity branch: test the opposite M2 conic sign, preserving v15."""
from __future__ import annotations
import importlib.util,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as SciPyRotation

ROOT=Path(__file__).resolve().parents[3]
V14=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v14/build_with_upstream_reference.py"
BUILDER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v10/build_native_relay.py"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v17"
MODEL_DIR=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v17"

def main():
    s14=importlib.util.spec_from_file_location("b1_v14_classes",V14);v14=importlib.util.module_from_spec(s14);s14.loader.exec_module(v14)
    def row_set(self,name,value):
        row=object.__getattribute__(self,"_row");idx=object.__getattribute__(self,"_index")
        if idx==5 and name=="Comment":row.Thickness=10.;row.SemiDiameter=100.
        setattr(row,name,value)
    v14.RowProxy.__setattr__=row_set
    bspec=importlib.util.spec_from_file_location("b1_v10_builder_v17",BUILDER);m=importlib.util.module_from_spec(bspec);bspec.loader.exec_module(m)
    m.Rotation=v14.RotationAdapter;m.OUT=OUT;m.MODEL_DIR=MODEL_DIR
    old_connect=m.connect
    def connect():
        Z,c,app=old_connect();return Z,c,v14.AppProxy(app)
    m.connect=connect
    old_set=m.set_parameter
    def set_parameter(Z,row,num,value):
        if getattr(row,"_index",None)==4 and num==2 and abs(float(value)+500/math.sqrt(2))<1e-6:value=float(value)+10.
        old_set(Z,row,num,value)
    m.set_parameter=set_parameter
    old_oap=m.set_oap
    def set_oap(Z,row,focal,comment):
        old_oap(Z,row,focal,comment)
        if "M2" in comment:
            row.Radius=float(focal)
            row.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par13).DoubleValue=float(focal)
    m.set_oap=set_oap
    orig=m.global_frame;count=0
    def frame(system,index):
        nonlocal count
        if index==4:
            count+=1
            if count==1:return orig(system,3)
            if count==2:
                R,_=orig(system,4);return R,np.array([0.,-500.,20.])
        return orig(system,index)
    m.global_frame=frame
    OUT.mkdir(parents=True,exist_ok=True);MODEL_DIR.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):raise RuntimeError("v17 folders not empty; preserve and increment")
    status=m.main();rp=OUT/"build_report.json";report=json.loads(rp.read_text(encoding="utf-8"))
    report.update({"version":"v17","runner":str(Path(__file__)),"runner_sha256":m.sha(Path(__file__)),
      "frozen_builder":str(BUILDER),"frozen_builder_sha256":m.sha(BUILDER),
      "M2_sign_sensitivity":"M2 radius and Par13 sign reversed from v15; M1 unchanged",
      "model_sha256":m.sha(Path(report["model_path"])) if report.get("model_path") else None})
    rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"status":status,"frame_pass":report.get("frame_geometry_pass"),"model":report.get("model_path"),"errors":report.get("errors")},ensure_ascii=False,indent=2),flush=True)
    return status
if __name__=="__main__":raise SystemExit(main())
