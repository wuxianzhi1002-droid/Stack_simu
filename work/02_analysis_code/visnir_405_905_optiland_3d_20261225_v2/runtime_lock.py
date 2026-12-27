"""Pinned Optiland bootstrap, scientific input inventory and subprocess logging."""
from __future__ import annotations
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
ANALYSIS = CODE.parent
DATA = ANALYSIS.parent / "04_results_and_datasets"
OUT = DATA / CODE.name
PYTHON = ROOT / "work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
FTS = "external_fts_high_throughput_optiland_20261208_v2"
V1 = "visnir_405_905_optiland_3d_20261225_v1"
STAGE = "visnir_stage_b_screening_20261223_v2"
PMMA = "pmma_wavelength_transfer_and_nir_20261216_v1"
SITE = DATA / FTS / "runtime/site-packages"
CACHE = Path(tempfile.gettempdir()) / "visnir_405_905_v2_numba"
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
FROZEN = [folder / tag for folder in (ANALYSIS, DATA) for tag in (
    V1, STAGE, PMMA, FTS, "sparse_wavelength_twoarm_optiland_20261215_v5",
    "visnir_tier2_noise_ablation_20261225_v1")]
FROZEN.extend(ANALYSIS / tag for tag in (
    "external_fts_high_throughput_optiland_20261208_v3",
    "external_fts_noise_budget_20261203_v1", "visnir_prior_commercial_laser_20261221_v1",
    "sparse_wavelength_phase_shift_20261211_v1", "sparse_wavelength_phase_shift_20261211_v2",
    "sparse_wavelength_phase_shift_20261211_v3", "sparse_wavelength_phase_shift_20261214_v4"))
FROZEN.extend([DATA / "oap_corrected_fullband_inverse_20261021_v1/bundle", ROOT / "wiki", PYTHON])
LOCK = OUT / "runtime_environment_lock.json"


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def key(path):
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()


def inventory(paths):
    result = {}
    for source in paths:
        if not source.exists():
            raise FileNotFoundError(source)
        files = (source,) if source.is_file() else sorted(p for p in source.rglob("*") if p.is_file())
        for path in files:
            result[key(path)] = [path.stat().st_size, digest(path)]
    return result


def tree_digest(items):
    return hashlib.sha256(json.dumps(items, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def write_json(path, value, mode="w"):
    with path.open(mode, encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False, allow_nan=False)
        stream.write("\n")


def pin_site():
    sys.path[:] = [str(SITE), *(p for p in sys.path if p != str(SITE))]


def bootstrap():
    if Path(sys.executable).resolve() != PYTHON.resolve() or not sys.flags.dont_write_bytecode:
        raise RuntimeError("Use the pinned interpreter with -B")
    os.environ.update({name: "1" for name in THREADS})
    os.environ["NUMBA_CACHE_DIR"] = str(CACHE)
    pin_site()
    import optiland
    module = Path(optiland.__file__).resolve()
    assert importlib.metadata.version("optiland") == "0.6.1"
    assert module == SITE.resolve() / "optiland/__init__.py", module
    return module


def run_entry(entry, *arguments):
    args = [str(PYTHON), "-B", "-u", str(CODE / entry), *arguments]
    logdir = OUT / "execution_logs"
    logdir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    with (logdir / f"{stamp}_{os.getpid()}_{Path(entry).stem}.log").open("xb") as stream:
        stream.write((json.dumps({"utc_start": utc(), "command": args, "cwd": str(ROOT),
                                 "threads": dict.fromkeys(THREADS, "1"), "numba_cache": str(CACHE),
                                 "entry_sha256": digest(CODE/entry),
                                 "v2_python_source_sha256": tree_digest(inventory(CODE.glob("*.py")))},
                                ensure_ascii=False) + "\n").encode())
        stream.flush()
        run = subprocess.run(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                             env={**os.environ, **dict.fromkeys(THREADS,"1"), "PYTHONUTF8":"1",
                                  "NUMBA_CACHE_DIR":str(CACHE)}, check=False)
        stream.write((json.dumps({"utc_end": utc(), "exit_code": run.returncode}) + "\n").encode())
    return run.returncode


def snapshot_before():
    module = bootstrap()
    OUT.mkdir(parents=True, exist_ok=True)
    before = inventory(FROZEN)
    src = {k: v for k, v in before.items()
           if k.startswith(key(SITE / "optiland") + "/") and k.endswith(".py")}
    packages = {}
    for name in ("numpy", "scipy", "pandas", "numba", "llvmlite", "matplotlib", "pillow"):
        dist = importlib.metadata.distribution(name)
        code = {key(p): [p.stat().st_size, digest(p)]
                for f in dist.files or () if f.suffix.lower() in (".py", ".pyd", ".dll")
                and (p := Path(dist.locate_file(f)).resolve()).is_file()}
        packages[name] = {"version": dist.version, "file_count": len(code),
                          "source_and_binary_sha256": tree_digest(code), "files": code}
    write_json(LOCK, {"utc_before": utc(), "snapshot_started_utc":began,"interpreter": str(PYTHON), "interpreter_sha256": digest(PYTHON),
                     "optiland_module": str(module), "optiland_module_sha256": digest(module),
                     "optiland_version": "0.6.1", "optiland_source_count": len(src),
                     "optiland_source_tree_sha256": tree_digest(src), "before": before,
                     "installed_dependencies": packages,
                     "frozen_roots": [key(p) for p in FROZEN], "cache": str(CACHE),
                     "command": sys.orig_argv}, mode="x")
    print(f"BEFORE {len(before)}; {module}; {tree_digest(src)}", flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["before"]:
        snapshot_before()
    else:
        raise SystemExit(run_entry(*sys.argv[1:]))
