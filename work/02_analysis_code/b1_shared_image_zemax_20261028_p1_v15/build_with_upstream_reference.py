"""v15: fix the v14 upstream placement while keeping its builder frozen."""
from __future__ import annotations
import importlib.util,json,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as SciPyRotation

ROOT=Path(__file__).resolve().parents[3]
V14=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v14/build_with_upstream_reference.py"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v15"
MODEL_DIR=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v15"

class Euler:
    def __init__(self,value):self.value=value
    def as_euler(self,sequence,degrees=False):
        if sequence!="xyz":raise ValueError(sequence)
        return self.value.as_euler("XYZ",degrees=degrees)
class Rot:
    @staticmethod
    def from_matrix(value):return Euler(SciPyRotation.from_matrix(value))

def main():
    spec=importlib.util.spec_from_file_location("b1_v14_builder",V14)
    v14=importlib.util.module_from_spec(spec);spec.loader.exec_module(v14)
    # The v14 proxy incorrectly changed M1 axial thickness; preserve it at
    # -500/sqrt(2), and instead shift CB4's lateral decenter by +10 mm in its
    # local parameter, which moves its origin upstream along the physical ray.
    def corrected_setattr(self,name,value):
        idx=object.__getattribute__(self,"_index");row=object.__getattribute__(self,"_row")
        if idx==4 and name=="Comment":pass
        if idx==5 and name=="Comment":
            row.Thickness=10.0;row.SemiDiameter=100.0
        setattr(row,name,value)
    v14.RowProxy.__setattr__=corrected_setattr
    v14.OUT=OUT;v14.MODEL_DIR=MODEL_DIR
    # Keep v14 frame/rotation and connect wrappers, but adjust CB4 Par2 only.
    # Execute the frozen v10 builder with its one documented coordinate offset.
    builder_spec=importlib.util.spec_from_file_location("b1_v10_frozen_builder_v15",v14.BUILDER)
    module=importlib.util.module_from_spec(builder_spec);builder_spec.loader.exec_module(module)
    module.Rotation=Rot;module.OUT=OUT;module.MODEL_DIR=MODEL_DIR
    original_connect=module.connect
    def own_connect():
        Z,c,app=original_connect();return Z,c,v14.AppProxy(app)
    module.connect=own_connect
    original_set=module.set_parameter
    def set_parameter(Z,row,number,value):
        if getattr(row,"_index",None)==4 and number==2 and abs(float(value)+500/math.sqrt(2))<1e-6:
            value=float(value)+10.
        original_set(Z,row,number,value)
    module.set_parameter=set_parameter
    original_frame=module.global_frame;cb4calls=0
    def frame(system,index):
        nonlocal cb4calls
        if index==4:
            cb4calls+=1
            if cb4calls==1:return original_frame(system,3)
            if cb4calls==2:
                R,_=original_frame(system,4);return R,np.array([0.,-500.,20.])
        return original_frame(system,index)
    module.global_frame=frame
    OUT.mkdir(parents=True,exist_ok=True);MODEL_DIR.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):raise RuntimeError("v15 folders not empty; preserve and increment")
    status=module.main()
    rp=OUT/"build_report.json";report=json.loads(rp.read_text(encoding="utf-8"))
    report.update({"version":"v15","runner":str(Path(__file__)),"runner_sha256":module.sha(Path(__file__)),
      "frozen_builder":str(v14.BUILDER),"frozen_builder_sha256":module.sha(v14.BUILDER),
      "upstream_reference_plane_mm":10.,"coordinate_adjustment":"M1 thickness unchanged; CB4 Par2 shifted +10 mm to place the non-clipping reference plane upstream; plane thickness +10 mm restores M2 vertex.",
      "model_sha256":module.sha(Path(report["model_path"])) if report.get("model_path") else None})
    if report.get("surfaces") and len(report["surfaces"])>6:
        report["coordinate_breaks"]["first"]["actual_cb_origin_global_mm"]=report["surfaces"][4]["global_origin_mm"]
        report["coordinate_breaks"]["first"]["origin_global_mm"]=report["surfaces"][6]["global_origin_mm"]
        report["coordinate_breaks"]["first"]["position_error_mm"]=float(np.linalg.norm(np.asarray(report["surfaces"][6]["global_origin_mm"])-[0.,-500.,20.]))
    rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"version":"v15","status":status,"frame_pass":report.get("frame_geometry_pass"),
      "save_pass":report.get("save_and_readback_pass"),"model_path":report.get("model_path"),
      "coordinate_breaks":report.get("coordinate_breaks"),"errors":report.get("errors")},ensure_ascii=False,indent=2),flush=True)
    return status

if __name__=="__main__":raise SystemExit(main())
