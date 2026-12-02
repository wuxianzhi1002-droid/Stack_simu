"""v14: frozen v10 geometry builder with a non-clipping upstream reference plane.

The co-vertex dummy plane in v10/v12 intercepted the sequential ray before
off-axis M2 sag. This adapter shifts that plane 10 mm upstream while retaining
the requested M2 vertex; it does not change source data or the conic model.
"""
from __future__ import annotations
import importlib.util, json
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as SciPyRotation

ROOT=Path(__file__).resolve().parents[3]
BUILDER=ROOT/"work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v10/build_native_relay.py"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v14"
MODEL_DIR=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v14"
UPSTREAM_MM=10.0

class EulerAdapter:
    def __init__(self,value): self.value=value
    def as_euler(self,sequence,degrees=False):
        if sequence!="xyz":raise ValueError(sequence)
        return self.value.as_euler("XYZ",degrees=degrees)
class RotationAdapter:
    @staticmethod
    def from_matrix(value):return EulerAdapter(SciPyRotation.from_matrix(value))

class RowProxy:
    def __init__(self,row,index):object.__setattr__(self,"_row",row);object.__setattr__(self,"_index",index)
    def __getattr__(self,name):return getattr(self._row,name)
    def __setattr__(self,name,value):
        if self._index==3 and name=="Thickness":value=float(value)+UPSTREAM_MM
        if self._index==5 and name=="Comment":
            self._row.Thickness=UPSTREAM_MM
            self._row.SemiDiameter=100.0
        setattr(self._row,name,value)
class LDEProxy:
    def __init__(self,lde):object.__setattr__(self,"_lde",lde)
    def __getattr__(self,name):
        value=getattr(self._lde,name)
        if name=="GetSurfaceAt":return lambda index:RowProxy(value(index),int(index))
        return value
class SystemProxy:
    def __init__(self,system):object.__setattr__(self,"_system",system)
    def __getattr__(self,name):
        value=getattr(self._system,name)
        if name=="LDE":return LDEProxy(value)
        return value
class AppProxy:
    def __init__(self,app):object.__setattr__(self,"_app",app)
    def __getattr__(self,name):
        value=getattr(self._app,name)
        if name=="PrimarySystem":return SystemProxy(value)
        return value

def main():
    spec=importlib.util.spec_from_file_location("b1_v10_frozen_builder",BUILDER)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.Rotation=RotationAdapter;module.OUT=OUT;module.MODEL_DIR=MODEL_DIR
    original_connect=module.connect
    def own_connect():
        Z,con,app=original_connect();return Z,con,AppProxy(app)
    module.connect=own_connect
    original_frame=module.global_frame
    cb4_calls=0
    def frames(system,index):
        nonlocal cb4_calls
        if index==4:
            cb4_calls+=1
            if cb4_calls==1:return original_frame(system,3)
            if cb4_calls==2:
                R,_=original_frame(system,4)
                return R,np.array([0.,-500.,20.])
        return original_frame(system,index)
    module.global_frame=frames
    OUT.mkdir(parents=True,exist_ok=True);MODEL_DIR.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):raise RuntimeError("v14 folders not empty; preserve and increment")
    status=module.main()
    rp=OUT/"build_report.json";report=json.loads(rp.read_text(encoding="utf-8"))
    report.update({"version":"v14","runner":str(Path(__file__)),"runner_sha256":module.sha(Path(__file__)),
      "frozen_builder":str(BUILDER),"frozen_builder_sha256":module.sha(BUILDER),
      "upstream_reference_plane_mm":UPSTREAM_MM,
      "upstream_reference_plane_note":"Non-clipping standard reference surface 10 mm before M2 vertex; semi-diameter 100 mm; M2 vertex remains at the intended global position.",
      "model_sha256":module.sha(Path(report["model_path"])) if report.get("model_path") else None})
    if report.get("surfaces") and len(report["surfaces"])>6:
        report["coordinate_breaks"]["first"]["actual_cb_origin_global_mm"]=report["surfaces"][4]["global_origin_mm"]
        report["coordinate_breaks"]["first"]["origin_global_mm"]=report["surfaces"][6]["global_origin_mm"]
        report["coordinate_breaks"]["first"]["position_error_mm"]=float(np.linalg.norm(np.asarray(report["surfaces"][6]["global_origin_mm"])-[0.,-500.,20.]))
    rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"version":"v14","status":status,"frame_pass":report.get("frame_geometry_pass"),
       "save_pass":report.get("save_and_readback_pass"),"model_path":report.get("model_path"),
       "coordinate_breaks":report.get("coordinate_breaks"),"errors":report.get("errors")},ensure_ascii=False,indent=2),flush=True)
    return status

if __name__=="__main__":raise SystemExit(main())
