from __future__ import annotations

import ast
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent
ROOT = CODE.parents[2]
ANALYSIS = CODE.parent
RESULTS = ROOT / "work/04_results_and_datasets"
OUT = RESULTS / CODE.name
V5 = "sparse_wavelength_twoarm_optiland_20261215_v5"
FROZEN = RESULTS / V5
V5_CODE = ANALYSIS / V5
PROVENANCE = ROOT / "wiki/04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md"
K10 = RESULTS / "sparse_wavelength_phase_shift_20261211_v2/m1_8p_band_selection.json"
PHASE = ANALYSIS / "sparse_wavelength_phase_shift_20261211_v2/common_baseline.py"
KOHLER = ANALYSIS / "external_fts_high_throughput_optiland_20261208_v2/kohler_illuminator_optiland.py"
OAP = KOHLER.with_name("optiland_primitives.py")
SOLIDS = KOHLER.with_name("geometry_solids.py")
RECON = RESULTS / "oap_corrected_fullband_inverse_20261021_v1"
INTERFACES = RECON / "bundle/frozen/interfaces.py"
CARRIER = RECON / "bundle/code/model.py"
KNOWN = RECON / "collection_20261021_111120/data/known.json"
FIT = RESULTS / "michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json"
INDEX = ANALYSIS / "external_fts_noise_budget_20261203_v1/stage1_bias_sweep.py"
HTML = CODE / "verification_b_c24_interactive.html"
SNAPSHOT = OUT / "frozen_input_hashes.json"
MANIFEST = OUT / "manifest_sha256.json"
TEMPLATE = Path("C:/Users/wuxianzhi/AppData/Roaming/orca/agent-session-attachments/5968cb18-c9f7-4133-9981-204a4c541882/orca-paste-1797392847013-76ff86dd-c8c5-40ca-819b-df2a657b0de6.txt")
SUPPLEMENTAL = (PROVENANCE, K10, PHASE, KOHLER, OAP, SOLIDS, INTERFACES, CARRIER, KNOWN, FIT, INDEX)
X, Y, Z = np.eye(3)
N = (X + Z) / math.sqrt(2)
U = (Y - X) / math.sqrt(2)
J = (Y - Z) / math.sqrt(2)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")


def now():
    return datetime.now(timezone.utc).isoformat()


def key(path):
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def snapshot():
    files = set(SUPPLEMENTAL)
    for directory in (FROZEN, V5_CODE):
        files.update(p for p in directory.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if TEMPLATE.is_file():
        files.add(TEMPLATE)
    return {key(path): sha(path) for path in sorted(files)}


def records(name):
    with (FROZEN / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def source_nodes(path):
    return ast.parse(path.read_text(encoding="utf-8-sig"), str(path)).body


def constants(path, names):
    return {node.targets[0].id: ast.literal_eval(node.value)
            for node in source_nodes(path)
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id in names}


def source_functions(path, names, env):
    # Extract the read-only functions. The frozen modules' top-level entry points are not run.
    nodes = [node for node in source_nodes(path) if isinstance(node, ast.FunctionDef) and node.name in names]
    if {node.name for node in nodes} != set(names):
        raise ValueError(f"Missing source function in {path}: {names}")
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), env)


def unit(v):
    return np.asarray(v) / np.linalg.norm(v)


def reflection(d, e):
    n = unit(d - e)
    return np.eye(3) - 2 * np.outer(n, n)


def optical_geometry(c24, roi):
    geometry = load(FROZEN / "geometry.json")
    vec = {k: np.array(v) for k, v in geometry.items() if isinstance(v, list)}
    spec = {
        "OAP1": (vec["d_in1"], vec["d_out1"], 25.4, False, 12.7, 11.43, 8),
        "OAP2": (vec["d_in2"], vec["d_out2"], 406.4, True, 25.4, 22.86, 12),
        "OAP3": (vec["d_in3"], vec["d_out3"], 101.6, False, 12.7, 11.43, 8),
        "OAP4": (X, U, 152.4, False, 12.7, 11.43, 8),
        "OAP5": (U, -Y, 152.4, True, 12.7, 11.43, 8),
        "R1": (-Y, J, 25.4, False, 9, 4, 8),
        "R2": (J, -Y, 609.6, True, 9, 6, 8),
    }
    geo_env = {"np": np, "_norm": unit, "SIN_45": math.sqrt(.5), "COS_45": math.sqrt(.5)}
    source_functions(OAP, ("oap45_geometry",), geo_env)
    oaps = {}
    normals = {"EQ99X": -vec["d_in1"], "FS": vec["d_out1"], "AS": vec["d_out2"],
               "M_illum": vec["n_m_illum"], "BS": N, "RF": Z, "CompRF": -X, "Ref": -X,
               "Mask": -Y, "PD": -Y, "Wafer": Z}
    mounts = {
        "EQ99X": {"r": 18, "front": 0, "back": 60, "axis": normals["EQ99X"]},
        "FS": {"r": 15, "front": -5, "back": 5, "axis": normals["FS"]},
        "AS": {"r": 15, "front": -5, "back": 5, "axis": normals["AS"]},
        "M_illum": {"r": 22, "front": -1, "back": 24, "axis": -normals["M_illum"]},
        "CompRF": {"r": 22, "front": -12.5, "back": 12.5, "axis": -X},
        "Ref": {"r": 22, "front": -.01, "back": 25.01, "axis": -X},
        "Mask": {"r": 15, "front": -5, "back": 5, "axis": -Y},
        "BS": {"size": [40, 40, 40]},
        "PD": {"size": [36, 25, 36], "offset": [0, -12.5, 0]},
        "leads": {"size": [36, 30, 36], "center": np.array(c24["centers"]["PD"]) - 41 * Y},
        "PZT": {"size": [30.02, 40, 40], "center": np.array(c24["centers"]["BS"]) - 94 * X},
        "cable": {"size": [30, 30, 30], "center": np.array(c24["centers"]["BS"]) - 126 * X},
    }
    for name, (din, dout, focal, inverse, radius, clear, depth) in spec.items():
        o = geo_env["oap45_geometry"](c24["centers"][name], din, dout, focal,
                                     "collimated_to_focus" if inverse else "focus_to_collimated")
        axis = unit(din - dout)
        normals[name] = o["normal_global"]
        oaps[name] = {"basis": o["B"].T, "focal": focal, "parent": o["f_p"], "patch": o["x_patch"],
                      "axis": axis, "outer": radius, "clear": clear, "depth": depth}
        mounts[name] = {"r": 38 if name == "OAP2" else 22, "front": -1,
                        "back": 29 if name == "OAP2" else 24, "axis": axis}

    H = np.eye(3) - 2 * np.outer(N, N)
    E = -reflection(U, -Y) @ reflection(X, U) @ H @ np.stack([X, Y]).T
    G = -reflection(J, -Y) @ reflection(-Y, J) @ E
    mask_offsets = roi @ E.T
    detector_offsets = c24["M"] * roi @ G.T
    pitch = np.linalg.norm(detector_offsets[1] - detector_offsets[0])
    ref_touch = [min(p[0] for p in c24["shapes"]["Ref"]), 0, c24["centers"]["Ref"][2]]
    pzt_touch = [max(p[0] for p in c24["shapes"]["PZT"]), 0, c24["centers"]["Ref"][2]]
    assert math.isclose(ref_touch[0] - pzt_touch[0], c24["checks"][1][0][0], abs_tol=1e-12)
    assert math.isclose(pitch - 5.4, c24["cancheck"][0][0], abs_tol=1e-12)
    # Cross-check the reconstructed mount extents against every sampled freeze support point.
    for name, spec in mounts.items():
        c = np.asarray(spec.get("center", c24["centers"].get(name))) + spec.get("offset", [0, 0, 0])
        pts = np.asarray(c24["shapes"][name]) - c
        if "size" in spec:
            assert (np.abs(pts) <= np.array(spec["size"]) / 2 + 1e-9).all(), name
        else:
            axial = pts @ spec["axis"]
            assert axial.min() >= spec["front"] - 1e-9 and axial.max() <= spec["back"] + 1e-9, name
            assert np.linalg.norm(pts - np.outer(axial, spec["axis"]), axis=1).max() <= spec["r"] + 1e-9, name
    return dict(oaps=oaps, normals=normals, mounts=mounts, maskOffsets=mask_offsets, detectorOffsets=detector_offsets,
                detectorAxes=G.T, pitch=pitch, clearanceWitness=[pzt_touch, ref_touch], wafer=[0, 0, 0])


def cavity_constants(k, film):
    env = {"np": np}
    source_functions(INTERFACES, ("indices", "silica_n", "rt"), env)
    source_functions(INDEX, ("c79_refractive_index",), env)
    source_functions(CARRIER, ("center_carrier",), env)
    waves = np.array(k, dtype=float)
    transverse = np.linalg.norm(env["center_carrier"](waves, load(KNOWN)["planes"], np), axis=1)
    n = env["indices"](waves)
    n[0] = env["c79_refractive_index"](waves)
    q = n / np.sqrt(1 - (transverse / n) ** 2 + 0j)
    r0 = (q[0] - q[1]) / (q[0] + q[1])
    tt = 4 * q[0] * q[1] / (q[0] + q[1]) ** 2
    reflect = env["rt"](waves, n[1:], film, transverse)[0]
    paths = np.array([r0, *(tt * reflect * (-r0 * reflect) ** i for i in range(12))]).T
    return {k[i]: {"cosCav": np.sqrt(1 - transverse[i] ** 2),
                   "paths": np.stack([p.real, p.imag], axis=1)}
            for i, p in enumerate(paths)}


def payload():
    cases = [row for row in load(FROZEN / "supp_mechanical.json") if row["cube"] == 1 and row["M"] == 24]
    if len(cases) != 1:
        raise ValueError("C24 freeze record must be unique.")
    c24, = cases
    k = load(K10)["v1_configs_upgraded_to_8p"]["Opt250_Dopt_K10|equal_total_power|20s|dl0.05|dz0"]["wavelengths_nm"]
    k = list(map(int, k))
    assert k == [289, 298, 302, 362, 364, 368, 473, 488, 532, 597]
    ko = constants(KOHLER, {"ROI_CENTERS_MM", "ROI_RADIUS_MM", "THICK_RF_MM", "D_FS_MM"})
    roi = np.asarray(ko["ROI_CENTERS_MM"])
    assert np.array_equal(roi * 1e6, load(KNOWN)["centers_nm"])
    p95 = load(FROZEN / "supp_p95.json")
    diff = records("supp_diff.csv")
    diffraction = {}
    for wave in (289, 600):
        diffraction[wave] = {}
        for mode in ("nom", "fine", "wide"):
            case = None if mode == "nom" else p95[f"{wave}_24_{mode}"]
            name = "nom" if case is None else f"{mode}_{case['key']}"
            rows = [r for r in diff if (r["nm"], r["M"], r["case"], r["n"]) == (str(wave), "24", name, "1024")]
            assert len(rows) == 5
            diffraction[wave][mode] = {"self": min(float(r["joint"]) for r in rows),
                                      "cross": max(float(r["xt"]) for r in rows), "case": case}
    flux = {r["coat"]: float(r["ratio_sample"]) for r in records("final_flux_1.csv")
            if float(r["nm"]) == 400 and float(r["NA"]) == .0125 and (r["M"], r["roi"]) == ("24", "0")}
    candidate = records("candidate.csv")
    nominal = min(float(r["joint"]) for r in candidate
                  if (r["cube"], r["M"], r["point"]) == ("1", "0", "0"))
    assert nominal == .9673 and {k: round(v, 3) for k, v in flux.items()} == {"Metal": 4.457, "Diel": 2.928}
    assert [round(x[0][0], 5) for x in c24["checks"]] == [13.41361, .98000, 10.40245, 1.06571]
    assert [[round(100 * diffraction[600][m][k], 3) for k in ("self", "cross")] for m in ("fine", "wide")] == [[84.221, .258], [.298, 3.754]]
    film = load(FIT)["finite_scan_8x"]["full"]["parameters"][3:7]
    return c24, {
        **optical_geometry(c24, roi), "wavelengths": k, "roi": roi, "roiRadius": ko["ROI_RADIUS_MM"],
        "maskBodyRadius": 5, "fsDiameter": ko["D_FS_MM"], "windowThickness": ko["THICK_RF_MM"], "cubeSide": 25.4,
        "bodyDiameter": 5.4, "activeDiameter": 5.0, "canDepth": 6, "pztSize": [30, 40, 40],
        "na": .015, "film": dict(zip(("HSQ", "PSS", "SOC", "TiO₂"), film)),
        "cavity": cavity_constants(k, film), "linewidth": .05,
        "diffraction": diffraction, "flux": flux, "maskMin": nominal
    }


def strict_equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, float):
        return a.hex() == b.hex()
    return a == b


def verify_html(text, c24, derived):
    assert text.startswith("<!DOCTYPE html>")
    embedded = re.search(r'<script type="application/json" id="frozen-c24">([^\n]*)</script>', text)[1]
    assert strict_equal(json.loads(embedded), c24)
    typed = re.search(r'<script type="application/json" id="c24-constants">([^\n]*)</script>', text)[1]
    assert typed == derived
    assert not re.search(r'\b(?:localStorage|sessionStorage|indexedDB)\b|window\s*\.\s*top\b|type\s*=\s*["\x27](?:module|importmap)["\x27]|\b(?:fetch|XMLHttpRequest)\s*\(', text)
    js = re.search(r'<script id="c24-app">\n(.*?)</script>', text, re.S)[1]
    subprocess.run(["node", "--check", "-"], input=js.encode("utf-8"), check=True)
    return [len(c24["centers"]), len(c24["shapes"]), sum(map(len, c24["checks"]))]


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"),
                      default=lambda x: x.tolist()).replace("<", r"\u003c")


def manifest():
    checked = load(SNAPSHOT)
    current = snapshot()
    assert checked["before_generation"] == checked["after_generation"] == current
    files = [p for p in CODE.iterdir() if p.is_file()]
    files += [SNAPSHOT]
    dump(MANIFEST, {key(p): sha(p) for p in sorted(files)})


def generate():
    before_time = now()
    before = snapshot()
    seal = load(FROZEN / "manifest_sha256.json")
    sealed = {p: sha for p, sha in before.items() if p in seal and seal[p] == sha}
    for name in ("supp_mechanical.json", "geometry.json", "candidate.csv", "supp_p95.json", "supp_diff.csv", "final_flux_1.csv"):
        assert key(FROZEN / name) in sealed, name
    assert key(PROVENANCE) in sealed
    c24, derived = payload()
    derived = encode(derived)
    template = (CODE / "interface.html.in").read_text(encoding="utf-8")
    page = template.replace("__FROZEN_C24__", encode(c24)).replace("__C24_CONSTANTS__", derived)
    counts = verify_html(page, c24, derived)
    HTML.write_text(page, encoding="utf-8", newline="\n")
    verify_html(HTML.read_text(encoding="utf-8"), c24, derived)
    after = snapshot()
    after_time = now()
    assert before == after, "Frozen inputs changed during generation."
    OUT.mkdir(parents=True, exist_ok=True)
    dump(SNAPSHOT, dict(algorithm="sha256", before_utc=before_time, after_utc=after_time,
                        compared_file_count=len(before), published_v5_seal_matching_count=len(sealed),
                        published_v5_seal_mismatches={p: [seal[p], before[p]] for p in before if p in seal and seal[p] != before[p]},
                        all_equal=True, before_generation=before, after_generation=after))
    manifest()
    print(f"C24 geometry full record matched: {counts[0]} centers, {counts[1]} support sets, {counts[2]} clearance rows.")
    print(f"JavaScript syntax / API restrictions passed. {len(before)} source hashes identical before and after.")
    print(HTML)


if __name__ == "__main__":
    if sys.argv[1:] == ["--seal"]:
        manifest()
    elif not sys.argv[1:]:
        generate()
    else:
        raise SystemExit("Usage: python -B build_interactive.py [--seal]")

