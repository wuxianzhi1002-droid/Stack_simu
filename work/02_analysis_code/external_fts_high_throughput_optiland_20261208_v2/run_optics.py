"""Run v2 optics with the pinned Optiland wheel from the isolated result directory."""
from importlib.metadata import version
from pathlib import Path
import os
import runpy
import sys
from zipfile import ZipFile

CODE = Path(__file__).resolve().parent
RESULTS = CODE.parents[1] / "04_results_and_datasets" / CODE.name
WHEEL = RESULTS / "runtime/optiland-0.6.1-py3-none-any.whl"
STAGES = {
    "primitives": "optiland_primitives.py",
    "kohler": "kohler_illuminator_optiland.py",
    "return": "return_fts_relay_optiland.py",
    "audit": "mechanical_audit.py",
    "beam": "verify_beam_envelopes.py",
    "layout": "plot_layout.py",
}


def main():
    stage, = sys.argv[1:]
    if not WHEEL.is_file():
        raise FileNotFoundError(WHEEL)
    runtime = WHEEL.parent / "site-packages"
    stamp = runtime / "optiland-0.6.1.dist-info" / "RECORD"
    if not stamp.exists():
        with ZipFile(WHEEL) as archive:
            archive.extractall(runtime)
    os.environ.setdefault("MPLCONFIGDIR", str(WHEEL.parent / "matplotlib"))
    sys.path.insert(0, str(runtime))
    if version("optiland") != "0.6.1":
        raise RuntimeError("Optiland 0.6.1 is required")
    print("Optiland", version("optiland"), flush=True)
    runpy.run_path(str(CODE / STAGES[stage]), run_name="__main__")


if __name__ == "__main__":
    main()

