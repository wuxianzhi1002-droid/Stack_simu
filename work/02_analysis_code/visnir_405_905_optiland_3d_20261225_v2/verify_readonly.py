"""Read-only verification. Auditing is enabled before loading Pillow or reading artifacts."""
from __future__ import annotations
import os
import sys
from pathlib import Path
from runtime_lock import CODE, ROOT, OUT, LOCK, CACHE, FROZEN, digest, inventory, utc, PYTHON
import json

NO_WRITE = {"os.mkdir","os.rmdir","os.remove","os.rename","os.link","os.symlink",
            "os.chmod","os.utime","os.truncate","subprocess.Popen","shutil.copyfile",
            "shutil.copytree","winreg.SetValue","winreg.CreateKey","winreg.DeleteValue"}
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC | os.O_EXCL


def reject_writes(event,args):
    if event in NO_WRITE or (event=="open" and (args[2] or 0)&WRITE_FLAGS):
        raise PermissionError(f"read-only audit blocked {event} {args!r}")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_images():
    from PIL import Image, ImageStat
    layout=read(OUT/"figure_layout_checks.json")
    recorded={f["file"]:f for f in layout}
    images={}
    for path in sorted((OUT/"figures").glob("*.png")):
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            im.load()
            dpi=im.info.get("dpi")
            assert dpi and max(abs(v-300) for v in dpi)<.1, (path,dpi)
            assert min(im.size)>850 and max(ImageStat.Stat(im.convert("RGB")).stddev)>4, path
            check=recorded[path.name]
            assert check["text_or_legend_count"]>10 and not check["overlap"],check
            images[path.name]={"size_px":im.size,"dpi":dpi,"layout_checked":True}
    assert set(images)==set(recorded) and len(images)==5
    return images


def outputs():
    manifest=OUT/"manifest_sha256.json"
    return inventory(sorted(p for folder in (CODE,OUT) for p in folder.rglob("*")
                            if p.is_file() and p!=manifest))


def zero_cache():
    forbidden={".pyc",".pyo",".nbi",".nbc"}
    return not any(p.name=="__pycache__" or p.suffix in forbidden for folder in (CODE,OUT)
                   for p in folder.rglob("*"))


def stat_signature():
    roots=(CODE,OUT,CACHE,CACHE.parent/"visnir_405_905_v2_matplotlib")
    return {str(p):(p.stat().st_size,p.stat().st_mtime_ns)
            for base in roots if base.exists() for p in base.rglob("*") if p.is_file()}


def verify():
    assert sys.flags.dont_write_bytecode and Path(sys.executable).resolve()==PYTHON.resolve()
    sys.addaudithook(reject_writes)
    stat_before=stat_signature()
    lock=read(LOCK)
    assert digest(Path(lock["base_interpreter"]))==lock["base_interpreter_sha256"]
    manifest=read(OUT/"manifest_sha256.json")
    assert manifest["files"]==outputs()
    assert lock["before"]==lock["after"]==inventory(FROZEN)
    for package in lock["installed_dependencies"].values():
        for path,expected in package["files"].items():
            p=ROOT/path
            assert [p.stat().st_size,digest(p)]==expected,path
    assert lock["loaded_dependency_files_after"]==inventory([ROOT/path for path in lock["loaded_dependency_files_after"]])
    assert zero_cache()
    figures=validate_images()
    assert stat_signature()==stat_before
    print(json.dumps({"verified_utc":utc(),"command":sys.orig_argv,"exit_code":0,"zero_writes":"audit hook denied mutating operations",
                      "byte_size_and_mtime_equal_for":len(stat_before),"manifest_count":len(manifest["files"]),"manifest_self_sha256":digest(OUT/"manifest_sha256.json"),
                      "frozen_unchanged_count":len(lock["before"]),
                      "late_observed_file_count":len(lock["late_observed_outside_initial_lock"]),
                      "late_unanchored_count":len(lock["late_observed_without_historical_anchor"]),"output_caches":0,"figures":figures},
                     ensure_ascii=False))


if __name__=="__main__":
    verify()
