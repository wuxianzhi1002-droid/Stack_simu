"""Audit saved UI jobs and actual downloads without launching new simulations."""
from pathlib import Path
import hashlib
import io
import json
import urllib.request
import numpy as np
from simulator import ROOT


def legacy_audit():
    out = ROOT/"work/04_results_and_datasets/optical_spectrum_web_20261008"
    source = ROOT/"work/04_results_and_datasets/open_optics_tilt_relay_20261002_run01/smooth_paired_spectra.npz"
    a = np.load(source)
    archived = a["truth"][list(a["case_names"]).index("nominal")]
    rows = []
    for path in sorted(out.glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        row = dict(job_id=path.parent.name,parameters=result["parameters"],
                   elapsed_seconds=result["elapsed_seconds"],checks=result["checks"],
                   output_points=len(result["spectrum"]))
        base = "http://127.0.0.1:8765/api/jobs/"+path.parent.name
        with urllib.request.urlopen(base+"/download/csv") as response:
            csv = response.read().decode("utf-8-sig")
        assert len([line for line in csv.splitlines() if line and not line.startswith("#")])-1 == len(result["spectrum"])
        with urllib.request.urlopen(base+"/download/npz") as response:
            downloaded = np.load(io.BytesIO(response.read()))
            assert np.array_equal(downloaded["spectrum"],result["spectrum"])
        row["download_checks_passed"] = True
        p = result["parameters"]
        if p["mode"]=="spatial" and p["gap_um"]==100 and p["hsq_nm"]==30 and p["start_nm"]==200 and p["stop_nm"]==600:
            error = float(np.max(abs(archived-np.array(result["spectrum"]))))
            assert error < 1e-10
            row["max_abs_R_vs_archived_nominal"] = error
        rows.append(row)
    assert any(r["parameters"]["mode"]=="plane" for r in rows)
    assert any("max_abs_R_vs_archived_nominal" in r for r in rows)
    assert any(r["parameters"]["mode"]=="spatial" and r["parameters"]["hsq_nm"]==35 for r in rows)
    report = dict(passed=True,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                  jobs=rows,scope="Actual UI jobs and download round trips; not full parameter-domain certification.")
    (out/"delivery_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))


def main():
    out = ROOT/"work/04_results_and_datasets/optical_spectrum_web_multi_roi_20261009"
    rows = []
    for path in sorted(out.glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        with np.load(path.parent/"multi_roi.npz",allow_pickle=False) as saved:
            assert np.array_equal(saved["roi_spectra"],[c['spectrum'] for c in result['roi_channels']])
            assert np.array_equal(saved["wavelength_nm"],result["wavelength_nm"])
            assert json.loads(saved["parameters_json"].item())==result["parameters"]
        assert result["kernel_version"]=="multi-roi-continuous-pupil-20261009"
        rows.append(dict(job_id=path.parent.name,parameters=result["parameters"],
                         checks=result["checks"],output_points=len(result["spectrum"])))
    assert rows, "No completed jobs to audit"
    report=dict(passed=True,jobs=rows,scope="Persisted JSON/NPZ equality. HTTP round trips verified separately; no full-domain accuracy claim.")
    (out/"delivery_audit.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
