"""Controlled VLF 7.6.1 Logo / Classic Field Tracing test.

Vendor setups and binaries are read-only. No license or registry modifications.
The --prepare-only option never starts VirtualLab or loads its assemblies.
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
import xml.etree.ElementTree as ET

ROOT = Path(r"C:\Users\wuxianzhi\Documents\VirtualLab_batch_diagnostic_20260927")
INSTALL = Path(r"C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial")
SAMPLE = INSTALL / "FocusTopicFiles/Diffractive_Beam_Shaping_0001_Diffuser_Design_for_LightTrans_Logo.os"
EXCEPTION_LOG = Path(r"C:\ProgramData\Wyrowski Photonics\VirtualLab Fusion\Exception.log")
ENGINE = 0


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readable(path):
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8-sig", errors="replace")


def api_child(out):
    """Calls only public interfaces observed in the installed vendor assemblies."""
    report = {"status": "running", "stage": "runtime", "numerically_validated": False}
    def stage(name):
        report["stage"] = name
        save(out / "api_result.json", report)
        print(name, flush=True)
    try:
        from pythonnet import load
        load("netfx")
        import clr
        sys.path.append(str(INSTALL))
        stage("load_assemblies")
        report["assemblies"] = [str(clr.AddReference(n).FullName)
                                 for n in ("VirtualLabAPI", "VirtualLab.Programming")]
        from VirtualLabAPI.Core.Common import Globals
        from VirtualLabAPI.Core.TestEnvironment import DataDisplayToConsole
        from VirtualLabWrapperAPI.Wrapper import LightPathDiagramWrapper
        from System.Runtime.CompilerServices import RuntimeHelpers
        from System import Int32
        stage("initialize_globals")
        RuntimeHelpers.RunClassConstructor(clr.GetClrType(Globals).TypeHandle)
        Globals.DataDisplay = DataDisplayToConsole()
        Globals.ProgrammableDLLSupportPathInternal = str(INSTALL)
        Globals.InitGlobals()
        Globals.Defaults.UseMultipleCores = True
        Globals.Defaults.NumberOfCoresToUse = 4
        stage("load_logo")
        wrapper = LightPathDiagramWrapper(str(SAMPLE))
        stage("perform_classic_field_tracing")
        wrapper.Perform(Int32(ENGINE))
        rows = []
        for item in wrapper.SimulationResults:
            data = item.Data
            row = {"description": str(item.Description),
                   "data_type": None if data is None else str(data.GetType().FullName)}
            rows.append(row)
        report["detectors"] = rows
        # Detector objects confirm an API return, not numerical correctness.
        report["status"] = "detector_objects_returned" if any(r["data_type"] for r in rows) else "no_detector_data"
        stage("finished")
    except BaseException as exc:
        report.update(status="exception", exception=str(exc), traceback=traceback.format_exc())
        report["inner_exceptions"] = []
        inner = getattr(exc, "InnerException", None)
        while inner is not None:
            report["inner_exceptions"].append(str(inner))
            inner = inner.InnerException
        print(report["traceback"], flush=True)
    finally:
        save(out / "api_result.json", report)
    return 0 if report["status"] == "detector_objects_returned" else 1


def make_command(mode, out):
    if mode == "batch":
        return [str(INSTALL / "VirtualLab.exe"), "-performLPD", str(SAMPLE),
                str(out), "-engine", str(ENGINE)]
    return [sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--child", str(out)]


def inspect_outputs(out, mode, code, state):
    report = {"mode": mode, "process_state": state, "returncode": code,
              "numerically_validated": False, "status": "no_results"}
    if mode == "api" and (out / "api_result.json").exists():
        report["api"] = json.loads((out / "api_result.json").read_text(encoding="utf-8"))
        report["status"] = report["api"]["status"]
    xml = out / "results.xml"
    if mode == "batch" and xml.exists():
        try:
            tree = ET.parse(xml).getroot()
            report["xml_root"] = tree.tag
            report["xml_elements"] = sum(1 for _ in tree.iter())
            # A parsable XML is not necessarily a detector result or error-free.
            report["status"] = "xml_returned_needs_review"
        except (ET.ParseError, OSError) as exc:
            report.update(status="invalid_xml", xml_error=str(exc))
    if state != "exited" or code != 0:
        report["status"] = "process_failed_or_timed_out"
    report["files"] = [{"name": p.name, "bytes": p.stat().st_size}
                       for p in out.iterdir() if p.is_file()]
    return report


def parent(mode, prepare_only, timeout):
    if timeout <= 0:
        raise ValueError("timeout must be positive")
    for p in (SAMPLE, INSTALL / "VirtualLab.exe", INSTALL / "VirtualLabAPI.dll"):
        if not p.is_file():
            raise FileNotFoundError(p)
    stamp = time.strftime("%Y%m%dT%H%M%S") + f"_{time.time_ns() % 1000000000:09d}_{mode}"
    out = ROOT / ("prepared" if prepare_only else "runs") / stamp
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(SAMPLE, out / "input_snapshot.os")
    # Load the official original to preserve any neighboring resource resolution.
    # The snapshot is immutable evidence, not the input passed to VirtualLab.
    command = make_command(mode, out)
    manifest = {"sample": str(SAMPLE), "sample_sha256": digest(SAMPLE),
                "engine": ENGINE, "engine_name": "Classic Field Tracing",
                "command": command, "cwd": str(INSTALL), "mode": mode,
                "timeout_seconds": timeout, "prepare_only": prepare_only,
                "snapshot_sha256": digest(out / "input_snapshot.os"),
                "gui_baseline": "User screenshot: completion 17:56:16, ~2.736 s; numerical data unavailable",
                "binaries": {n: digest(INSTALL / n) for n in
                             ("VirtualLab.exe", "VirtualLabAPI.dll", "VirtualLab.Programming.dll")}}
    save(out / "manifest.json", manifest)
    print("Evidence:", out, flush=True)
    print("Sample: LightTrans Logo | Engine: Classic Field Tracing (0)", flush=True)
    if prepare_only:
        print("PREPARED ONLY: no vendor process or API was started.", flush=True)
        return 0
    previous_exception_bytes = EXCEPTION_LOG.read_bytes() if EXCEPTION_LOG.exists() else b""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env.pop("PYTHONNET_RUNTIME", None)
    env.pop("PYTHONNET_CORECLR_RUNTIME_CONFIG", None)
    state, code = "launch_failed", None
    start = time.monotonic()
    try:
        with (out / "stdout.log").open("wb") as stream:
            startup = subprocess.STARTUPINFO()
            startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startup.wShowWindow = 3  # SW_SHOWMAXIMIZED, keep the trial dialog inside the target window
            proc = subprocess.Popen(command, cwd=INSTALL, stdout=stream, stderr=subprocess.STDOUT,
                                    env=env, startupinfo=startup)
            save(out / "process.json", {"pid": proc.pid, "status": "running", "command": command})
            print(f"Started PID {proc.pid}. Status is printed every 10 seconds; limit {timeout}s.", flush=True)
            next_status = 0
            while proc.poll() is None:
                elapsed = time.monotonic() - start
                if elapsed >= timeout:
                    proc.terminate()  # Only this dedicated child, never an existing GUI.
                    proc.wait(timeout=15)
                    state = "timeout"
                    break
                if elapsed >= next_status:
                    names = [p.name for p in out.iterdir() if p.name in
                             ("results.xml", "ProcessingInfo.log", "api_result.json")]
                    print(f"Waiting {elapsed:.0f}s | result/log files: {names or 'none'}", flush=True)
                    next_status = elapsed + 10
                time.sleep(0.5)
            else:
                state = "exited"
            code = proc.returncode
            save(out / "process.json", {"pid": proc.pid, "status": state, "returncode": code,
                 "elapsed_seconds": time.monotonic() - start, "command": command})
    except OSError as exc:
        save(out / "launch_error.json", {"error": str(exc), "traceback": traceback.format_exc()})
        print(str(exc), flush=True)
    if EXCEPTION_LOG.exists():
        current = EXCEPTION_LOG.read_bytes()
        added = current[len(previous_exception_bytes):] if current.startswith(previous_exception_bytes) else current
        if added:
            # Global vendor log: additions may include activity from other sessions.
            (out / "vendor_exception_delta.log").write_bytes(added)
    report = inspect_outputs(out, mode, code, state)
    report["sample_unchanged"] = digest(SAMPLE) == manifest["sample_sha256"]
    save(out / "result.json", report)
    for name in ("stdout.log", "ProcessingInfo.log", "vendor_exception_delta.log"):
        p = out / name
        if p.exists() and p.stat().st_size:
            print(f"--- {name} ---\n{readable(p)[-14000:]}", flush=True)
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    print("No automatic retry. Retain the output folder for review.", flush=True)
    return 0 if report["status"] in ("xml_returned_needs_review", "detector_objects_returned") else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("batch", "api"), default="batch")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--child", type=Path)
    args = parser.parse_args()
    raise SystemExit(api_child(args.child) if args.child else parent(args.mode, args.prepare_only, args.timeout))
