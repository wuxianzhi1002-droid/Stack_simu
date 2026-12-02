"""Probe: enumerate file types supported by the installed VirtualLab engine."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INSTALL = Path(r"D:\Program Files\Wyrowski Photonics GmbH\VirtualLab Fusion 2026.2.3 Trial")

report = {"success": False, "stage": "start"}
try:
    from pythonnet import load
    load("coreclr", runtime_config=str(INSTALL / "VirtualLab.runtimeconfig.json"))
    import clr
    import System

    clr.AddReference('System.Runtime.CompilerServices.Unsafe')
    sys.path.append(str(INSTALL))

    def assembly_resolve(app_domain, resolve_event_args):
        name = resolve_event_args.Name.split(',')[0]
        try:
            return next(x for x in app_domain.GetAssemblies() if x.GetName().Name == name)
        except StopIteration:
            pass
    System.AppDomain.CurrentDomain.AssemblyResolve += assembly_resolve

    clr.AddReference('VirtualLabAPI')
    clr.AddReference('VirtualLab.Programming')
    from VirtualLabAPI.Core.Common import GlobalOptions
    from VirtualLabAPI.Core.BasicFunctions import FileHandlingSupport
    report["stage"] = "initialized"

    # 1) Enumerate all public static members of FileHandlingSupport
    members = [m for m in dir(FileHandlingSupport) if not m.startswith('_')]
    report["members"] = members

    # 2) Try common names for a supported-file-type query
    for name in ("GetSupportedFileTypes", "GetSupportedExtensions",
                 "SupportedFileTypes", "GetFileTypeStrings", "GetOpenableExtensions",
                 "GetAllSupportedExtensions", "GetFileExtensions"):
        if hasattr(FileHandlingSupport, name):
            try:
                value = getattr(FileHandlingSupport, name)()
                report.setdefault("queries", {})[name] = str(value)
            except Exception as exc:
                report.setdefault("queries", {})[name] = f"ERROR: {type(exc).__name__}: {exc}"

    # 3) Try the GenericLoad error path itself against .os and .ostrial names
    def try_ext(ext):
        probe = ROOT / ("probe_file" + ext)
        probe.write_text("dummy", encoding="utf-8")
        try:
            FileHandlingSupport.GenericLoad(str(probe))
            return "LOADED(unexpected)"
        except Exception as exc:
            msg = str(exc)
            return f"{type(exc).__name__}: {msg[:200]}"
        finally:
            probe.unlink(missing_ok=True)
    report["try_dot_os"] = try_ext(".os")
    report["try_dot_ostrial"] = try_ext(".ostrial")

    report["success"] = True
    report["stage"] = "finished"
except BaseException as exc:
    report["exception_type"] = type(exc).__name__
    report["exception"] = str(exc)
    import traceback
    report["traceback"] = traceback.format_exc()
finally:
    (ROOT / "runs" / "probe_types_result.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
