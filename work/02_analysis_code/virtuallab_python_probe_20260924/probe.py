"""Audited probe of the unmodified official LightTrans TUT.0131 wrapper.

Only config.ini is customized in a versioned working copy. No licensing,
GUI automation or vendor assembly changes are performed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import zipfile

ROOT = Path(__file__).resolve().parent
INSTALL = Path(r"D:\Program Files\Wyrowski Photonics GmbH\VirtualLab Fusion 2026.2.3 Trial")


def prepare():
    with zipfile.ZipFile(ROOT / "official_TUT0131.zip") as archive:
        for item in archive.infolist():
            if item.is_dir() or "__pycache__" in item.filename:
                continue
            dest = (ROOT / "official" / item.filename).resolve()
            if not dest.is_relative_to((ROOT / "official").resolve()):
                raise ValueError("Unsafe archive entry")
            if dest.exists():
                if dest.read_bytes() != archive.read(item):
                    raise ValueError("Official source unexpectedly modified")
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(archive.read(item))
    manifest = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (ROOT / "official").rglob("*") if p.is_file()}
    (ROOT / "official_hashes.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def child(mode, working, output):
    report = {"mode": mode, "python": sys.version, "executable": sys.executable,
              "install": str(INSTALL), "stage": "runtime", "success": False}
    start = time.perf_counter()
    os.chdir(working)
    sys.path.insert(0, str(working))
    try:
        if mode == "coreclr":
            from pythonnet import load
            load("coreclr", runtime_config=str(INSTALL / "VirtualLab.runtimeconfig.json"))
        import pythonnet
        import clr
        runtime_info = pythonnet.get_runtime_info()
        report["runtime"] = {"kind": runtime_info.kind, "version": runtime_info.version,
                             "initialized": runtime_info.initialized}
        report["stage"] = "official_wrapper_import"
        print("Importing official wrapper", flush=True)
        from vlfpy.simulation import OpticalSetup
        report["stage"] = "load_official_optical_setup"
        print("Loading official optical setup", flush=True)
        setup = OpticalSetup(str(working / "resources/TUT.0131_FiberCouplingEfficiency.os"))
        report["stage"] = "perform_official_simulation"
        print("Performing official simulation", flush=True)
        results = setup.perform()
        report["results"] = [str(r) for r in results]
        report["success"] = bool(results)
        report["stage"] = "finished"
        print("\n".join(report["results"]), flush=True)
    except BaseException as exc:
        report["exception_type"] = type(exc).__name__
        report["exception"] = str(exc)
        report["traceback"] = traceback.format_exc()
        print(report["traceback"], flush=True)
    finally:
        report["elapsed_seconds"] = time.perf_counter() - start
        output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def parent(mode):
    prepare()
    stamp = time.strftime("%Y%m%dT%H%M%S")
    out = ROOT / "runs" / (stamp + "_" + mode)
    out.mkdir(parents=True, exist_ok=False)
    working = out / "SampleFiles"
    shutil.copytree(ROOT / "official/SampleFiles", working)
    (working / "config.ini").write_text(
        f"[paths]\nvirtuallab = {INSTALL}\n\n[globals]\nuse_multicore = 1\nnumber_of_cores = 2\n", encoding="utf-8")
    command = [sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--child", mode,
               "--working", str(working), "--output", str(out / "result.json")]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env.pop("PYTHONNET_RUNTIME", None)
    env.pop("PYTHONNET_CORECLR_RUNTIME_CONFIG", None)
    with (out / "stdout.log").open("w", encoding="utf-8") as log:
        proc = subprocess.Popen(command, cwd=working, stdout=log, stderr=subprocess.STDOUT,
                                env=env, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            code = proc.wait(timeout=120)
            status = "exited"
        except subprocess.TimeoutExpired:
            proc.terminate()  # Only our dedicated Python probe, never the user's GUI.
            proc.wait(timeout=15)
            code, status = proc.returncode, "timeout"
    (out / "process.json").write_text(json.dumps({"command": command, "pid": proc.pid,
        "status": status, "returncode": code}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(out)
    print((out / "stdout.log").read_text(encoding="utf-8"))
    if (out / "result.json").exists():
        print((out / "result.json").read_text(encoding="utf-8"))
        result = json.loads((out / "result.json").read_text(encoding="utf-8"))
        return 0 if code == 0 and result.get("success") else 1
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["default", "coreclr"], default="default")
    parser.add_argument("--child", choices=["default", "coreclr"])
    parser.add_argument("--working", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.child:
        child(args.child, args.working, args.output)
    else:
        raise SystemExit(parent(args.mode))
