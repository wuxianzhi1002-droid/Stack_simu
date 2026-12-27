"""Finalize runtime provenance and create the immutable audit files once."""
from runtime_lock import (
    OUT, LOCK, FROZEN, bootstrap, inventory, digest, tree_digest, write_json, utc, ROOT, DATA, STAGE,
)
from verify_readonly import outputs, read, validate_images, zero_cache
from pathlib import Path
import sys

def seal():
    manifest=OUT/"manifest_sha256.json"
    audit=OUT/"audit_summary.json"
    if manifest.exists() or audit.exists():
        raise FileExistsError("This run has already been sealed")
    module=bootstrap()
    lock=read(LOCK)
    after=inventory(FROZEN)
    assert lock["before"]==after, "Frozen scientific inputs changed"
    assert str(module)==lock["optiland_module"] and digest(module)==lock["optiland_module_sha256"]
    for package in lock["installed_dependencies"].values():
        current=inventory([ROOT/path for path in package["files"]])
        assert current==package["files"] and tree_digest(current)==package["source_and_binary_sha256"]
    assert zero_cache()
    files_observed={}
    for name in ("optics","stage"):
        obs=read(OUT/f"runtime_dependencies_{name}.json")
        files_observed.update(obs["files"])
    observed_after=inventory([ROOT/path for path in files_observed])
    assert observed_after==files_observed
    initial_all={**lock["before"],**{p:v for dep in lock["installed_dependencies"].values()
                                    for p,v in dep["files"].items()}}
    late={p:v for p,v in files_observed.items() if p not in initial_all}
    locked={p:v for p,v in files_observed.items() if p in initial_all}
    assert all(initial_all[p]==v for p,v in locked.items())
    lock["loaded_dependency_files_after"]=observed_after
    lock["late_observed_outside_initial_lock"]=late
    stage_archive=DATA/STAGE/"scientific_frozen_inputs.json"
    old=read(stage_archive)["before"]
    candidates=[old]
    historical={}
    while candidates:
        node=candidates.pop()
        for path,value in node.items():
            if path in late and isinstance(value,str) and value==late[path][1]:
                historical[path]=value
            if isinstance(value,dict):
                candidates.append(value)
    lock["late_observed_with_stage_b_historical_anchor"]={
        "source":str(stage_archive),"before_utc":old["timestamp_utc"],
        "source_sha256":digest(stage_archive),"files":historical}
    lock["late_observed_without_historical_anchor"]=sorted(set(late)-set(historical))
    images=validate_images()
    base_python=Path(sys._base_executable).resolve()
    lock.update(utc_after=utc(),after=after,base_interpreter=str(base_python),
                base_interpreter_sha256=digest(base_python),python_version=sys.version)
    write_json(LOCK,lock)
    write_json(audit,{"sealed_utc":utc(),"command":sys.orig_argv,
                      "frozen_unchanged":True,"frozen_file_count":len(after),
                      "output_cache_count":0,"figures":images,"late_observed_file_count":len(late),"historical_anchor_count":len(historical),
                      "contract_checks":read(OUT/"contract_selfcheck.json"),
                      "dispersion_898_mm_nm":read(OUT/"m2_spectrometer_summary.json")["dispersion_898_center"],
                      "oap2_span_um":{name:val["span_um"] for name,val in
                                      read(OUT/"laser_oap2_alignment.json")["routes"].items()},
                      "thermal_fits_max_budget_retries":read(OUT/"pmma_thermal_trf_retries_5a.json"),
                      "gates":{route:read(OUT/f"layer2_gate_{route}.json") for route in ("4b","5a")}},
               mode="x")
    files=outputs()
    write_json(manifest,{"algorithm":"SHA-256","self_excluded":True,"files":files},mode="x")
    print("MANIFEST",len(files),digest(manifest))

if __name__=="__main__":
    seal()
