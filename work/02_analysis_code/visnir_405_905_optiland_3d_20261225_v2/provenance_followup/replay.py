"""Isolate and audit the production replay without altering the first v2 seal."""
from __future__ import annotations

import ctypes
from concurrent.futures import ThreadPoolExecutor
import importlib
from functools import lru_cache
import json
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import sys

sys.dont_write_bytecode = True
FOLLOWUP_CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(FOLLOWUP_CODE.parent))
import runtime_lock as rt

FIRST = rt.OUT
OUT = FIRST / FOLLOWUP_CODE.name
REPLAY = OUT / "replay"
BASE = Path(sys.base_prefix).resolve()
VENV = Path(sys.prefix).resolve()
OLD_SEAL = "ca2e90e129c22db30019f6ac050032759d2ef64263f1687291db1521fe73dbf6"
OLD_FTS_SEAL = "1bf89266f1f2e68890572c93d594fd8ca4f5e5e7aabce7394921a3c368cc5e48"
HISTORICAL_FILES = (
    "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_gap_v1.py",
    "work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/prepare_run_v1.py",
    "work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/common_workpoint_summary.json",
)
FTS_MANIFEST = rt.DATA / rt.FTS / "design_verification_manifest.json"
STAGE_SNAPSHOT = rt.DATA / rt.STAGE / "pre_snapshot.json"
ANCHOR_PATH = OUT / "historical_anchors.json"
SNAPSHOT = OUT / "replay_before.json"
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
FILE_MUTATIONS = ("os.mkdir", "os.remove", "os.rmdir", "os.rename", "os.chmod", "os.utime", "os.link", "os.symlink")

# Only the sealed entry points are eligible for a replay.
PRODUCTION_ENTRIES = (
    "spectral_audit.py", "laser_combiner_3d.py", "run_m1_m2_m3.py", "run_m4_m5_m6.py",
    "build_contract.py", "run_layer2_gate.py", "score_film_redline.py", "retry_thermal_fit.py",
    "check_contract.py", "write_results.py", "make_figures.py",
)


def read(path):
    return json.loads(path.read_bytes())


@lru_cache(maxsize=65536)
def absolute(path):
    return Path(os.path.abspath(os.fsdecode(path)))


def anchor_crosscheck():
    manifest_sha = rt.digest(FTS_MANIFEST)
    assert manifest_sha == OLD_FTS_SEAL
    original = read(FIRST / "runtime_environment_lock.json")
    current = rt.inventory(rt.ROOT / name for name in HISTORICAL_FILES)
    recorded = read(FTS_MANIFEST)["frozen_inputs"]
    stage = read(STAGE_SNAPSHOT)
    recorded_stage = next(value for value in stage.values()
                          if isinstance(value, dict) and rt.key(FTS_MANIFEST) in value)
    assert recorded_stage[rt.key(FTS_MANIFEST)] == manifest_sha
    rows = {}
    for name, value in current.items():
        observed = original["loaded_dependency_files_after"][name]
        assert observed == value and recorded[name] == value[1]
        rows[name] = {"current_bytes_and_sha256": value, "first_v2_probe": observed,
                      "fts_frozen_inputs_sha256": recorded[name], "stage_b_direct_file_sha256": recorded_stage.get(name),
                      "direct_first_v2_pre_snapshot": name in original["before"]}
    environment = sorted(set(original["late_observed_without_historical_anchor"]) - set(HISTORICAL_FILES))
    result = {"recorded_utc": rt.utc(), "command": sys.orig_argv,
              "fts_manifest": rt.key(FTS_MANIFEST), "fts_manifest_sha256": manifest_sha,
              "stage_b_pre_snapshot": rt.key(STAGE_SNAPSHOT), "stage_b_pre_snapshot_sha256": rt.digest(STAGE_SNAPSHOT),
              "stage_b_snapshot_utc": stage["timestamp_utc"], "stage_b_archived_fts_manifest_sha256": recorded_stage[rt.key(FTS_MANIFEST)],
              "files": rows, "first_v2_direct_count": len(original["before"]),
              "first_v2_stage_b_historical_count": len(original["late_observed_with_stage_b_historical_anchor"]["files"]),
              "first_v2_without_known_historical_anchor": environment}
    rt.write_json(ANCHOR_PATH, result, mode="x")
    return result


def loaded_native_modules():
    """Return the executable and modules currently mapped in this Windows process."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    handle = kernel.GetCurrentProcess()
    psapi.EnumProcessModulesEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint), ctypes.c_uint]
    psapi.GetModuleFileNameExW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint]
    count = ctypes.c_uint()
    module_handles = (ctypes.c_void_p * 8192)()
    if not psapi.EnumProcessModulesEx(handle, module_handles, ctypes.sizeof(module_handles), ctypes.byref(count), 3):
        raise ctypes.WinError(ctypes.get_last_error())
    assert count.value <= ctypes.sizeof(module_handles)
    names = set()
    for obj in module_handles[: count.value // ctypes.sizeof(ctypes.c_void_p)]:
        buffer = ctypes.create_unicode_buffer(32768)
        if psapi.GetModuleFileNameExW(handle, obj, buffer, len(buffer)):
            names.add(absolute(buffer.value))
    return names


def snapshot():
    began = rt.utc()
    assert rt.digest(FIRST / "manifest_sha256.json") == OLD_SEAL
    old = read(FIRST / "manifest_sha256.json")["files"]
    assert rt.inventory(rt.ROOT / k for k in old) == old
    original = read(FIRST / "runtime_environment_lock.json")
    direct = rt.inventory(rt.FROZEN)
    assert original["before"] == direct
    OUT.mkdir(parents=True, exist_ok=True)
    REPLAY.mkdir(exist_ok=True)
    if not ANCHOR_PATH.exists():
        anchor_crosscheck()
    # Capture the pinning environment, base stdlib, and runtime files found by the scoped preflight.
    # The conda installation also contains thousands of unrelated third-party application files.
    roots = [VENV, BASE / "DLLs", Path(sys._base_executable), BASE / "python312.dll", rt.PYTHON]
    roots.extend(p for p in (BASE/"Lib").iterdir() if p.name!="site-packages")
    roots.extend(p for p in (BASE/"python312.zip",) if p.is_file())
    with ThreadPoolExecutor(max_workers=8) as pool:
        environment={}
        for block in pool.map(lambda root:rt.inventory([root]),roots):
            environment.update(block)
    preflight={}
    files=sorted((OUT/"discovery").glob("*.json"))
    assert len(files)==3
    for path in files:
        item=read(path)
        assert item["status"]==0,item
        preflight.update(item["reads_mapped_or_imported"])
    assert rt.inventory(rt.ROOT/name for name in preflight)==preflight
    environment.update(preflight)
    packages={file:value for dist in original["installed_dependencies"].values() for file,value in dist["files"].items()}
    package_now=rt.inventory(rt.ROOT/name for name in packages)
    assert package_now==packages
    environment.update(package_now)
    source = rt.inventory(FOLLOWUP_CODE.parent.glob("*.py"))
    reference = {**direct, **old, **environment, **source,
                 **rt.inventory(rt.ROOT / name for name in original["loaded_dependency_files_after"])}
    # Track initial mapped interpreter DLLs and OS font files without sweeping unrelated OS trees.
    host = loaded_native_modules()
    fonts = Path(os.environ["WINDIR"]) / "Fonts"
    reference.update(rt.inventory([*sorted(host), fonts]))
    rt.write_json(SNAPSHOT, {"utc_start": began, "utc_completed": rt.utc(), "command": sys.orig_argv,
                            "stage": "replay pre-execution baseline", "files": reference,
                            "environment_roots": [rt.key(p) for p in roots],
                            "frozen_roots": [rt.key(p) for p in rt.FROZEN],
                            "old_manifest": OLD_SEAL, "file_count": len(reference),
                            "discovery_ids":[p.stem for p in files], "scoped_discovery_file_count":len(preflight)}, mode="x")
    print("PRE", len(reference), rt.digest(SNAPSHOT), flush=True)


def rerouted_config():
    """Redirect the single output assignment before executing the original module."""
    import importlib.util

    filename = FOLLOWUP_CODE.parent / "config_and_base.py"
    text = filename.read_text(encoding="utf-8")
    selector = "OUT_DIR = RESULTS_ROOT / CODE_DIR.name"
    assert text.count(selector) == 1
    code = text.replace(selector, "from runtime_lock import OUT as OUT_DIR")
    spec = importlib.util.spec_from_file_location("config_and_base", filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(code, filename, "exec"), module.__dict__)
    assert module.OUT_DIR == REPLAY
    return rt.hashlib.sha256(code.encode()).hexdigest()


def execute(tag, entry, *args, discovery=False):
    assert entry in PRODUCTION_ENTRIES
    assert discovery or SNAPSHOT.is_file()
    rt.OUT = REPLAY
    # Every replay writer, including font and potential Numba caches, stays under the authorized result tree.
    rt.CACHE = OUT / "runtime_cache" / "numba"
    temp_dir=OUT/"runtime_cache"/"tmp"/tag
    temp_dir.mkdir(parents=True,exist_ok=True)
    os.environ.update({name:str(temp_dir) for name in ("TEMP","TMP","TMPDIR")})
    tempfile.tempdir=str(temp_dir)
    prior_open = set()
    special = set()

    def audit(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            name = absolute(args[0])
            # Windows device aliases are not disk paths.
            if args[2] and args[2] & WRITE_FLAGS:
                if not name.resolve().is_relative_to(OUT) and name.name.upper() != "NUL":
                    raise PermissionError(f"write outside replay: {name}")
            else:
                prior_open.add(name)
        elif event in FILE_MUTATIONS:
            locations = args[:2] if event in ("os.rename", "os.link", "os.symlink") else args[:1]
            for name in locations:
                if isinstance(name, (str, bytes, os.PathLike)) and not absolute(name).resolve().is_relative_to(OUT):
                    raise PermissionError(f"mutation outside replay: {event} {name}")
        elif event == "ctypes.dlopen":
            special.add(str(args[0]))

    sys.addaudithook(audit)
    begin = rt.utc()
    rerouted = None
    stage_first = entry in ("build_contract.py", "run_layer2_gate.py", "retry_thermal_fit.py", "check_contract.py")
    sys.argv = [str(FOLLOWUP_CODE.parent / entry), *args]
    status = 0
    error = None
    try:
        if stage_first:
            import stage_models
        if entry not in ("score_film_redline.py", "write_results.py", "make_figures.py"):
            rerouted = rerouted_config()
        if entry in ("run_layer2_gate.py", "retry_thermal_fit.py"):
            import layer2_contract_adapter
            layer2_contract_adapter.OUT = FIRST
        if discovery:
            scientific=importlib.import_module(Path(entry).stem)
            if entry=="run_layer2_gate.py":
                # Resolve Stage B materials and observation inputs outside numpy's standalone import graph.
                scientific.calibration("4b")
                scientific.calibration("5a")
            if entry=="make_figures.py":
                import matplotlib.font_manager
                import PIL.Image
        else:
            runpy.run_path(sys.argv[0], run_name="__main__")
    except BaseException as exc:
        status = int(exc.code or 0) if isinstance(exc, SystemExit) and isinstance(exc.code, int) else 1
        error = repr(exc)
        if status:
            raise
    finally:
        native = loaded_native_modules()
        modules = {absolute(p) for mod in tuple(sys.modules.values()) if (p := getattr(mod, "__file__", None))}
        reached = {p for p in prior_open | native | modules if p.is_file() and not p.is_relative_to(OUT)}
        entries = rt.inventory(reached)
        rt.write_json(OUT / ("discovery" if discovery else "reads") / f"{tag}.json", {
            "utc_start": begin, "utc_end": rt.utc(), "command": sys.orig_argv,
            "scientific_entry": sys.argv[0], "argv": [entry, *args], "status": status, "exception": error,
            "config_base_effective_sha256": rerouted, "source_sha256": rt.digest(FOLLOWUP_CODE.parent/entry),
            "reads_mapped_or_imported": entries, "mapped_native_modules": sorted(rt.key(p) for p in native),
            "ctypes_dlopen": sorted(special), "write_scope": str(OUT)}, mode="x")


def launch(tag, entry, *args):
    assert tag and all(c.isalnum() or c in "_+-" for c in tag)
    assert not (OUT / "logs" / f"{tag}.log").exists()
    for sub in ("reads", "logs", "runtime_cache"):
        (OUT / sub).mkdir(exist_ok=True)
    options = [str(rt.PYTHON), "-B", "-u", str(Path(__file__).resolve()), "execute", tag, entry, *args]
    log = OUT / "logs" / f"{tag}.log"
    with log.open("xb") as stream:
        def record(value):
            stream.write((json.dumps(value, ensure_ascii=False) + "\n").encode())
            stream.flush()
        record({"utc_start": rt.utc(), "command": options,
                "threads": dict.fromkeys(rt.THREADS, "1"), "snapshot_sha256": rt.digest(SNAPSHOT)})
        run = subprocess.run(options, cwd=rt.ROOT, stdout=stream, stderr=subprocess.STDOUT,
                             env={**os.environ, **dict.fromkeys(rt.THREADS, "1"), "PYTHONUTF8":"1",
                                  "NUMBA_CACHE_DIR":str(OUT/"runtime_cache/numba")})
        record({"utc_end": rt.utc(), "exit_code": run.returncode})
    return run.returncode


if __name__ == "__main__":
    assert Path(sys.executable).resolve() == rt.PYTHON.resolve() and sys.flags.dont_write_bytecode
    os.environ.update(dict.fromkeys(rt.THREADS,"1"))
    action, *args = sys.argv[1:]
    if action == "snapshot":
        snapshot()
    elif action == "launch":
        raise SystemExit(launch(*args))
    elif action == "execute":
        execute(*args)
    elif action == "discover":
        import faulthandler
        faulthandler.dump_traceback_later(45)
        (OUT/"discovery").mkdir(exist_ok=True)
        execute(*args,discovery=True)
        faulthandler.cancel_dump_traceback_later()
    else:
        raise ValueError(action)
