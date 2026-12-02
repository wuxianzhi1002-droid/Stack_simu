"""Version-isolated Python.NET probe of the installed official 7.6.1 API.

This is our compatibility harness, NOT the newer official vlfpy wrapper.
No vendor binaries, licenses, registry permissions, or original setups are edited.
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

ROOT = Path(__file__).resolve().parent
INSTALL = Path(r"C:\Program Files\Wyrowski Photonics\VirtualLab Fusion (7.5.0) Trial")
SAMPLE = INSTALL / "FocusTopicFiles/Fiber_Coupling_0002_Optimal_Working_Distance_for_Coupling_Light_into_Single_Mode_Fibers.os"


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def child(out):
    report = {"success": False, "stage": "runtime", "install": str(INSTALL),
              "python": sys.version, "harness": "version-adapted official DLL calls"}
    start = time.perf_counter()
    def stage(name):
        report["stage"] = name
        save(out / "result.json", report)
        print(name, flush=True)
    try:
        from pythonnet import load
        load("netfx")
        import clr
        import pythonnet
        sys.path.append(str(INSTALL))
        stage("load_official_assemblies")
        assemblies = [clr.AddReference(n) for n in ["VirtualLabAPI", "VirtualLab.Programming"]]
        report["assemblies"] = [{"name": a.FullName, "location": a.Location} for a in assemblies]
        report["runtime"] = pythonnet.get_runtime_info().kind
        from VirtualLabAPI.Core.Common import Globals
        from VirtualLabAPI.Core.TestEnvironment import DataDisplayToConsole
        from VirtualLabAPI.Core.LightPath import Lightpath
        from VirtualLabWrapperAPI.Wrapper import LightPathDiagramWrapper
        stage("initialize_globals")
        # Expose original .NET static-initializer errors rather than Python.NET's
        # generic field-assignment TypeError. This does not skip initialization.
        from System.Runtime.CompilerServices import RuntimeHelpers
        RuntimeHelpers.RunClassConstructor(clr.GetClrType(Globals).TypeHandle)
        Globals.DataDisplay = DataDisplayToConsole()
        Globals.ProgrammableDLLSupportPathInternal = str(INSTALL)
        Globals.InitGlobals()
        Globals.Defaults.UseMultipleCores = True
        Globals.Defaults.NumberOfCoresToUse = 2
        stage("load_bundled_optical_setup")
        setup = Lightpath.Load(str(out / "input.os"))
        report["setup_type"] = str(setup.GetType().FullName)
        stage("create_simulation_wrapper")
        # The string constructor exists in this version; it owns its setup load.
        wrapper = LightPathDiagramWrapper(str(out / "input.os"))
        stage("perform_simulation")
        wrapper.Perform()
        rows = []
        for result in wrapper.SimulationResults:
            row = {"description": str(result.Description), "type": str(result.Data.GetType().FullName)}
            try:
                row["values"] = [{"value": str(v.Value), "property": str(v.PhysicalProperty),
                                  "comment": str(v.Comment)} for v in result.Data]
            except TypeError:
                row["document_description"] = str(result.Data)
            rows.append(row)
        report["results"] = rows
        report["success"] = len(rows) > 0
        stage("finished")
    except BaseException as exc:
        report["exception_type"] = type(exc).__name__
        report["exception"] = str(exc)
        report["traceback"] = traceback.format_exc()
        chain = []
        inner = getattr(exc, "InnerException", None)
        while inner is not None:
            chain.append({"type": str(inner.GetType().FullName), "message": str(inner.Message)})
            inner = inner.InnerException
        report["inner_exceptions"] = chain
        print(report["traceback"], flush=True)
    finally:
        report["elapsed_seconds"] = time.perf_counter() - start
        save(out / "result.json", report)
    return 0 if report["success"] else 1


def parent(mode):
    out = ROOT / "runs" / (time.strftime("%Y%m%dT%H%M%S_") + mode)
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(SAMPLE, out / "input.os")
    save(out / "input_manifest.json", {"source": str(SAMPLE),
         "sha256": hashlib.sha256(SAMPLE.read_bytes()).hexdigest()})
    command = [sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--child", str(out)]
    if mode == "batch":
        # Installed manual, Chapter 8, pp. 84-85: official headless entry point.
        command = [str(INSTALL / "VirtualLab.exe"), "-performLPD",
                   str(out / "input.os"), str(out), "-engine", "1"]
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env.pop("PYTHONNET_RUNTIME", None)
    env.pop("PYTHONNET_CORECLR_RUNTIME_CONFIG", None)
    print("Evidence:", out, flush=True)
    with (out / "stdout.log").open("w", encoding="utf-8") as stream:
        proc = subprocess.Popen(command, cwd=out, env=env, stdout=stream,
                                stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            code = proc.wait(timeout=120)
            status = "exited"
        except subprocess.TimeoutExpired:
            proc.terminate()  # Only the dedicated probe child, not the user's GUI.
            proc.wait(timeout=15)
            code, status = proc.returncode, "timeout"
    save(out / "process.json", {"command": command, "pid": proc.pid,
         "returncode": code, "status": status})
    print((out / "stdout.log").read_text(encoding="utf-8"))
    if mode == "batch":
        result_file = out / "results.xml"
        report = {"mode": mode, "status": status, "returncode": code,
                  "result_file_exists": result_file.exists(), "success": False,
                  "validation": "File delivery only; physical/numerical validation remains required.",
                  "output_files": [p.name for p in out.iterdir() if p.is_file()]}
        if result_file.exists():
            try:
                root = ET.parse(result_file).getroot()
                report["xml_root"] = root.tag
                report["xml_element_count"] = sum(1 for _ in root.iter())
                report["success"] = code == 0 and status == "exited" and report["xml_element_count"] > 1
            except (ET.ParseError, OSError) as exc:
                report["xml_error"] = str(exc)
        save(out / "result.json", report)
        log_file = out / "ProcessingInfo.log"
        if log_file.exists():
            print("ProcessingInfo.log (inspect this even if results.xml exists):")
            print(log_file.read_text(encoding="utf-8-sig", errors="replace")[:20000])
    if (out / "result.json").exists():
        report = json.loads((out / "result.json").read_text(encoding="utf-8"))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if code == 0 and report.get("success") else 1
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["netfx", "batch"], default="netfx")
    parser.add_argument("--child", type=Path)
    args = parser.parse_args()
    raise SystemExit(child(args.child) if args.child else parent(args.mode))
