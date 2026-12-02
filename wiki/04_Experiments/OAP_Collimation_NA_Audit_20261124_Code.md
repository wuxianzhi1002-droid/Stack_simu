# OAP 准直与 NA 复核代码

以下为实际审计代码。复现命令和数据来源见 [审计结果](OAP_Collimation_NA_Audit_20261124.md)。

```python
import argparse
from hashlib import sha256
from io import BytesIO
import csv
import json
from pathlib import Path
import sys
import tarfile

import numpy as np

ROOT = Path.cwd()
DATA = ROOT / "work/04_results_and_datasets"
CODE = ROOT / "work/02_analysis_code"
MODEL = DATA / "oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx"
MODEL_HASH = "1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc"
BATCH = DATA / "oap_incident_collimation_20261023_v4"
CASES = [(200, 21), (400, 15), (600, 15)]


def open_model():
    assert sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH
    sys.path.insert(0, str(CODE / "oap_real_reflection_field_20261021_v1"))
    from model import connect, geometry

    zapi, connection, app = connect()
    try:
        license_valid = bool(app.IsValidLicenseForAPI)
        system = app.PrimarySystem
        if system is None:
            raise RuntimeError(f"No primary system; API license {app.LicenseStatus}, valid={license_valid}")
        loaded = system.LoadFile(str(MODEL), False)
        assert bool(loaded), f"LoadFile failed; license {app.LicenseStatus}, valid={license_valid}; {system.GetCurrentStatus()}"
        status = str(system.GetCurrentStatus())
        assert not status, status
        aperture = system.SystemData.Aperture
        surface3 = system.LDE.GetSurfaceAt(3)
        surface6 = system.LDE.GetSurfaceAt(6)
        report, data = geometry(zapi, system)
        assert report["passed"]
        dirs = data[5]["physical_direction"]
        half_angle = np.arctan2(np.linalg.norm(np.cross(dirs, dirs[0]), axis=1), dirs @ dirs[0])
        result = dict(
            loaded=bool(loaded), license=str(app.LicenseStatus), license_valid=license_valid, mode=str(system.Mode),
            model_file=str(system.SystemFile), wavelength_um=float(system.SystemData.Wavelengths.GetWavelength(1).Wavelength),
            surfaces=int(system.LDE.NumberOfSurfaces),
            reference_aperture_type=str(aperture.ApertureType),
            reference_aperture_value_mm=float(aperture.ApertureValue),
            mirror_type=str(surface3.Type), mirror_radius_mm=float(surface3.Radius),
            mirror_conic=float(surface3.Conic), stop_semidiameter_mm=float(surface6.SemiDiameter),
            geometric_ray_report=report, point_source_max_half_angle_rad=float(max(half_angle)),
        )
    finally:
        app.CloseApplication()
    result["model_sha256_unchanged"] = sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH
    assert result["model_sha256_unchanged"]
    print(json.dumps(result, indent=2))


def review_prescription():
    raw_model = MODEL.read_bytes()
    assert sha256(raw_model).hexdigest() == MODEL_HASH
    lines = [line.split() for line in raw_model.decode("utf-16").splitlines() if line.strip()]
    surfaces = {}
    surface = None
    for line in lines:
        if line[0] == "SURF":
            surface = int(line[1])
            surfaces[surface] = []
        elif surface is not None:
            surfaces[surface].append(line)
    surface3 = {row[0]: row[1:] for row in surfaces[3]}
    surface6 = {row[0]: row[1:] for row in surfaces[6]}
    assert surface3["TYPE"] == ["OFFAXISCF"] and surface3["GLAS"][0] == "MIRROR"
    assert float(surface3["CONI"][0]) == -1
    assert float(surface6["CLAP"][1]) == 0.5
    assert len(surfaces) == 17
    report = json.loads(MODEL.with_name("geometry_report.json").read_text(encoding="utf-8"))
    assert report["passed"] and report["geometry"]["passed"]
    with np.load(MODEL.with_name("native_rays.npz"), allow_pickle=False) as data:
        directions = data["s5_physical_direction"]
        rays = data["s5_raw"]
    assert len(directions) == 49 and np.all(rays[:, 2:4] == 0)
    half_angles = np.arctan2(np.linalg.norm(np.cross(directions, directions[0]), axis=1),
                            directions @ directions[0])
    result = dict(model_sha_verified=True, surfaces=len(surfaces),
                  reference_EPD_mm=float(next(row[1] for row in lines if row[0] == "ENPD")),
                  radius_mm=1 / float(surface3["CURV"][0]),
                  physical_stop_diameter_mm=2 * float(surface6["CLAP"][1]),
                  archived_geometric_rays=len(directions),
                  archived_point_source_max_half_angle_rad=float(max(half_angles)),
                  archived_mirror_to_s5_chief_forward_mm=report["geometry"]["segments"]["3_to_5"]["chief_mm"])
    print(json.dumps(result, indent=2))


def read_histograms():
    names = {f"angles_w{w}_GH{order}_pad2.npz": w for w, order in CASES}
    archive = BATCH / "collection.tar.gz"
    h = sha256()
    with archive.open("rb") as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    assert h.hexdigest() == "017867837fa77feac5836193da917152ba86de28fc60df02bf7f257a98b33634"
    payloads = {}
    with tarfile.open(archive, "r|gz") as tar:
        for member in tar:
            name = Path(member.name).name
            if member.isfile() and name in names:
                w = names[name]
                assert w not in payloads and member.size < 20_000_000
                payloads[w] = tar.extractfile(member).read()
                if len(payloads) == len(names):
                    break
    assert len(payloads) == len(names)
    return payloads


def review_angles():
    from scipy.optimize import brentq
    from scipy.special import j0, j1

    assert sha256(MODEL.read_bytes()).hexdigest() == MODEL_HASH
    payloads = read_histograms()
    table = BATCH / "readback_01/main_metrics.csv"
    with table.open(encoding="utf-8-sig") as f:
        rows = {int(row["wavelength_nm"]): row for row in csv.DictReader(f)}
    airy_u95 = brentq(lambda u: 1 - j0(u)**2 - j1(u)**2 - 0.95, 1.0, 100.0)
    results = []
    for w, order in CASES:
        with np.load(BytesIO(payloads[w]), allow_pickle=False) as data:
            edges = data["theta_edges_rad"]
            power = data["air_power"]
        assert len(edges) == len(power) + 1 and np.all(np.diff(edges) > 0)
        assert np.isfinite(power).all() and (power >= 0).all() and power.sum() > 0
        cdf = np.r_[0.0, np.cumsum(power) / power.sum()]
        i = int(np.searchsorted(cdf, 0.95))
        theta95 = (edges[i - 1] + edges[i]) / 2
        na95 = float(np.sin(theta95))
        assert abs(na95 - float(rows[w]["NA95_air"])) < 1e-12
        threshold = np.arcsin(0.001)
        results.append(dict(
            wavelength_nm=w, GH_order=order, air_NA95=na95,
            air_center_x_deg=float(rows[w]["air_center_x_deg"]),
            power_fraction_inside_NA001=float(np.interp(threshold, edges, cdf)),
            airy_first_dark_ring_NA=1.2196698912665045 * w * 1e-6,
            airy_NA95=airy_u95 * w * 1e-6 / np.pi,
            fractional_above_NA001=na95 / 0.001 - 1,
        ))
    ref = dict(
        source_FWHM_full_angle_mrad=(np.array([0.100, 0.180]) / 203.2 * 1000).tolist(),
        ideal_clear_uniform_1mm_stop_u95=airy_u95,
    )
    print(json.dumps(dict(results=results, references=ref), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("zemax", "angles", "prescription"))
    args = parser.parse_args()
    {"zemax": open_model, "angles": review_angles, "prescription": review_prescription}[args.mode]()
```
