import sys
sys.dont_write_bytecode = True

import hashlib
import json
import os
from pathlib import Path
import tempfile
from functools import lru_cache

TAG = "visnir_layer2_gpu_colab_20261227_v1"
ANALYSIS = Path("work/02_analysis_code")
DATA = Path("work/04_results_and_datasets")
CODE = ANALYSIS / TAG
OUTPUT = DATA / TAG
STAGE = "visnir_stage_b_screening_20261223_v2"
OPTICS = "visnir_405_905_optiland_3d_20261225_v2"
OPTICS_DATA = DATA / OPTICS
CONTRACT = OPTICS_DATA / "optical_transfer_contract_405_905_v2.npz"
MANIFEST = OPTICS_DATA / "manifest_sha256.json"
CONTRACT_SHA = "ba5e51a7bdc55f393c3a4d17575e881363b083feb562be30634015e4034cc704"
for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def atomic_json(path, obj, *, exclusive=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as stream:
        temp = Path(stream.name)
        try:
            json.dump(obj, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temp.unlink()
            raise
    try:
        if exclusive:
            os.link(temp, path)
        else:
            temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def tree(paths):
    files = set()
    for path in paths:
        if not path.exists():
            raise FileNotFoundError(f"Missing frozen resource: {path.as_posix()}")
        files.update(p for p in (path.rglob("*") if path.is_dir() else (path,)) if p.is_file())
    return {p.as_posix(): [p.stat().st_size, digest(p)] for p in sorted(files)}


FROZEN_TAGS = (
    STAGE, OPTICS, "visnir_405_905_optiland_3d_20261225_v1",
    "visnir_tier2_noise_ablation_20261225_v1", "pmma_wavelength_transfer_and_nir_20261216_v1",
)


def protection_snapshot():
    return tree([Path("wiki"), *(root / tag for tag in FROZEN_TAGS for root in (ANALYSIS, DATA))])


# NumPy 2.4 removed trapz. Select the fallback lazily.
trapezoid = np.trapezoid if hasattr(np, "trapezoid") else np.trapz


@lru_cache
def load_contract():
    expected = read_json(MANIFEST)["files"][CONTRACT.as_posix()]
    actual = [CONTRACT.stat().st_size, digest(CONTRACT)]
    if actual != expected or actual[1] != CONTRACT_SHA:
        raise ValueError("Optical transfer NPZ does not match the first-round freeze")
    schema = read_json(CONTRACT.with_suffix(".json"))
    if schema["schema"] != "405-905/v2":
        raise ValueError(schema["schema"])
    with np.load(CONTRACT, allow_pickle=False) as archive:
        arrays = dict(archive)
    lsf = arrays["lsf_density_5x10x401"]
    if lsf.shape != (5, 10, 401) or np.max(abs(trapezoid(lsf, arrays["offsets_nm"], axis=-1)-1)) >= 1e-12:
        raise ValueError("Invalid five-core LSF normalization")
    if not (arrays["H_valid"].all() and arrays["lsf_valid"].all() and
            np.array_equal(np.sort(arrays["roi_to_core_map"]), np.arange(5))):
        raise ValueError("Invalid H, LSF, or ROI map")
    for arm in ("A", "B"):
        if not np.allclose(abs(arrays[f"H_{arm}"])**2, arrays[f"arm_power_{arm}_pW_per_nm"], rtol=1e-14, atol=0):
            raise ValueError(f"Arm {arm} power does not match the frozen amplitude")
    for arr in arrays.values():
        arr.flags.writeable = False
    return arrays


def gate_calibration(route):
    design = "4b_K10" if route == "4b" else "5a_K8_margin"
    path = DATA / STAGE / "observations" / f"M1_T1_Tier1__{design}__00.npz"
    with np.load(path, allow_pickle=False) as frame:
        return frame["cross_cal_e"], frame["sigma_r"]


def environment():
    import platform
    from importlib.metadata import PackageNotFoundError, version
    versions = {}
    for name in ("numpy", "scipy", "pandas", "matplotlib", "pillow", "cupy-cuda13x"):
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return {"python": platform.python_version(), "platform": platform.platform(), "packages": versions}


def run_input_snapshot():
    lock = read_json(CODE / "frozen_inputs.json")
    actual = tree(Path(p) for p in lock)
    if actual != lock:
        raise ValueError(f"Frozen files changed: {[k for k in lock if lock[k] != actual.get(k)]}")
    load_contract()
    return actual


def verify_commitment(out, *, public_only=False):
    lock = read_json(out / "truth_commitment.json")
    expected = {"private/truth.json", "public_prior.json", "public_plan.json"}
    if set(lock["files"]) != expected:
        raise ValueError("Invalid truth commitment fields")
    for name, sha in lock["files"].items():
        if public_only and name.startswith("private/"):
            continue
        if digest(out / name) != sha:
            raise ValueError(f"Commitment mismatch: {name}")
    return lock

