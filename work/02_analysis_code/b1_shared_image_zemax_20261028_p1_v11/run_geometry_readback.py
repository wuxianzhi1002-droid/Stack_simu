"""v11 runner for the frozen v10 builder with Zemax intrinsic-XYZ CB angles.

The v10 attempt is preserved unchanged. This wrapper changes only the
Euler-sequence interpretation, output locations, and run identity.
"""
from __future__ import annotations
import importlib.util
from pathlib import Path
import json
from scipy.spatial.transform import Rotation as SciPyRotation

ROOT = Path(__file__).resolve().parents[3]
BUILDER = ROOT / "work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v10/build_native_relay.py"
OUT = ROOT / "work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v11"
MODEL_DIR = ROOT / "work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v11"


class _Euler:
    def __init__(self, value):
        self.value = value

    def as_euler(self, sequence, degrees=False):
        if sequence != "xyz":
            raise ValueError(f"unexpected frozen-builder sequence: {sequence}")
        return self.value.as_euler("XYZ", degrees=degrees)


class _RotationAdapter:
    @staticmethod
    def from_matrix(matrix):
        return _Euler(SciPyRotation.from_matrix(matrix))


def main():
    spec = importlib.util.spec_from_file_location("b1_v10_frozen_builder", BUILDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.Rotation = _RotationAdapter
    module.OUT = OUT
    module.MODEL_DIR = MODEL_DIR
    OUT.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if any(OUT.iterdir()) or any(MODEL_DIR.iterdir()):
        raise RuntimeError("v11 result/model directory is not empty; preserve it and use a new version")
    status = module.main()
    report_path = OUT / "build_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["version"] = "v11"
    report["runner"] = str(Path(__file__))
    report["runner_sha256"] = module.sha(Path(__file__))
    report["frozen_builder"] = str(BUILDER)
    report["frozen_builder_sha256"] = module.sha(BUILDER)
    report["coordinate_break_rotation_convention"] = "Zemax intrinsic XYZ; SciPy uppercase XYZ used for angle extraction"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"runner_version": "v11", "builder_status": status,
                      "frame_geometry_pass": report.get("frame_geometry_pass"),
                      "save_and_readback_pass": report.get("save_and_readback_pass"),
                      "model_path": report.get("model_path"),
                      "coordinate_breaks": report.get("coordinate_breaks"),
                      "errors": report.get("errors")}, ensure_ascii=False, indent=2), flush=True)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
