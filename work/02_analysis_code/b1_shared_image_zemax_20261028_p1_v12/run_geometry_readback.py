"""v12 runner: intrinsic XYZ plus CB angles referenced to incoming frame."""
from __future__ import annotations
import importlib.util, json
from pathlib import Path
from scipy.spatial.transform import Rotation as SciPyRotation

ROOT = Path(__file__).resolve().parents[3]
BUILDER = ROOT / "work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v10/build_native_relay.py"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v12"
MODEL_DIR = ROOT / "work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v12"

class _Euler:
    def __init__(self, value): self.value = value
    def as_euler(self, sequence, degrees=False):
        if sequence != "xyz": raise ValueError(sequence)
        return self.value.as_euler("XYZ", degrees=degrees)

class _RotationAdapter:
    @staticmethod
    def from_matrix(matrix): return _Euler(SciPyRotation.from_matrix(matrix))

def main():
    spec=importlib.util.spec_from_file_location("b1_v10_frozen_builder",BUILDER)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.Rotation=_RotationAdapter;module.OUT=OUT;module.MODEL_DIR=MODEL_DIR
    original_frame=module.global_frame
    consumed=False
    def frame_with_incoming_cb(system,index):
        nonlocal consumed
        # In the source model surface 4 already has a 135-degree CB. The
        # parameter setter replaces that CB rotation; therefore angle
        # extraction must be relative to its incoming surface-3 frame.
        if index==4 and not consumed:
            consumed=True
            return original_frame(system,3)
        return original_frame(system,index)
    module.global_frame=frame_with_incoming_cb
    OUT.mkdir(parents=True,exist_ok=True);MODEL_DIR.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):
        raise RuntimeError("v12 output/model folder is not empty; preserve and increment")
    status=module.main()
    rp=OUT/"build_report.json";report=json.loads(rp.read_text(encoding="utf-8"))
    report.update({"version":"v12","runner":str(Path(__file__)),
        "runner_sha256":module.sha(Path(__file__)),"frozen_builder":str(BUILDER),
        "frozen_builder_sha256":module.sha(BUILDER),
        "coordinate_break_rotation_convention":"intrinsic XYZ; first CB extraction uses incoming surface-3 frame"})
    rp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"runner_version":"v12","builder_status":status,
        "frame_geometry_pass":report.get("frame_geometry_pass"),
        "save_and_readback_pass":report.get("save_and_readback_pass"),
        "model_path":report.get("model_path"),
        "coordinate_breaks":report.get("coordinate_breaks"),
        "errors":report.get("errors")},ensure_ascii=False,indent=2),flush=True)
    return status

if __name__=="__main__": raise SystemExit(main())
