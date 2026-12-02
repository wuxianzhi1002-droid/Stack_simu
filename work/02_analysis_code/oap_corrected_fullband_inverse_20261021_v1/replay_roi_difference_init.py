"""Replay original local candidates on CPU with and without ROI angle initialization."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

import numpy as np

HERE = Path(__file__).resolve().parent
DEFAULT_BATCH = (
    HERE.parents[1] / "04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1"
)


def replay(batch, count, init_only=False):
    bundle = batch / "bundle"
    collection = batch / "collection_20261021_111120"
    inverse = collection / "output/inverse_run01"

    class Inputs:
        def __truediv__(self, name):
            if name == "data/reference_calibration.npz":
                return collection / name
            return bundle / name

    manifest = json.loads((inverse / "manifest.json").read_text(encoding="utf-8"))
    backend_source = bundle / "code/inverse_backend_v2.py"
    observations = collection / "data/observations.npz"
    for path, expected in (
        (backend_source, manifest["new_sources"]["inverse_backend_v2.py"]),
        (observations, manifest["observation_sha256"]),
    ):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Archived input hash mismatch: {path}")

    sys.path.insert(0, str(backend_source.parent))
    import inverse_backend_v2 as backend
    sys.path.pop(0)

    from run_inverse_v3 import fit_local_candidate
    from roi_difference_init import initialize_angles
    backend.ROOT = Inputs()
    model = backend.UnknownFilm(config=manifest["configuration"], backend="numpy-diagnostic")
    with np.load(observations, allow_pickle=False) as data:
        np.testing.assert_array_equal(data["wavelength_nm"], model.b.axis)
        model.b.set_observations(data["spectra"])
    candidates = json.loads((inverse / "local_candidates.json").read_text(encoding="utf-8"))
    for archived in candidates[:count]:
        comparison = {}
        start = np.array(archived["start"])
        if init_only:
            initial, diagnostics = initialize_angles(model, start, backend.LO, backend.HI, backend.FD)
            print(json.dumps(dict(start=start.tolist(), local_start=initial.tolist(),
                                  angle_initialization=diagnostics), allow_nan=False), flush=True)
            continue
        for label, enabled in (("initialization_off", False), ("initialization_on", True)):
            model.key = model.cached = None
            forward_start = model.forward_candidates
            begin = perf_counter()
            row = fit_local_candidate(model, start, 100, enabled)
            row["seconds"] = perf_counter() - begin
            row["forward_candidates"] = model.forward_candidates - forward_start
            comparison[label] = row
        baseline = comparison["initialization_off"]
        enhanced = comparison["initialization_on"]
        np.testing.assert_allclose(baseline["RMSE"], archived["RMSE"], rtol=1e-8, atol=1e-12)
        np.testing.assert_allclose(enhanced["RMSE"], baseline["RMSE"], rtol=1e-8, atol=1e-12)
        parameter_tolerances = np.array([1e-8, 1e-8, 1e-8, 1e-6, 1e-6, 1e-6, 1e-6])
        parameter_delta = np.array(enhanced["parameters"]) - baseline["parameters"]
        np.testing.assert_array_less(np.abs(parameter_delta), parameter_tolerances)
        if enhanced["angle_initialization"]["accepted"]:
            np.testing.assert_array_equal(np.array(enhanced["local_start"])[[0, 3, 4, 5, 6]],
                                          start[[0, 3, 4, 5, 6]])
        print(json.dumps(comparison, allow_nan=False), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", type=Path, default=DEFAULT_BATCH)
    parser.add_argument("--count", type=int, choices=range(1, 9), default=2)
    parser.add_argument("--init-only", action="store_true", help="Replay only the guarded angle step")
    args = parser.parse_args()
    replay(args.batch, args.count, args.init_only)
