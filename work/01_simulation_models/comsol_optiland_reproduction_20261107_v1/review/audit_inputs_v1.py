"""Independent frozen-input audit; no COMSOL launch or optical propagation."""
from pathlib import Path
import argparse, hashlib, json, math, platform
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[4]
BASE = ROOT / "work/01_simulation_models"
EXPECTED = {
    "optiland_paper_camera_20261106_v1/optical_geometry.json": "7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b",
    "optiland_paper_camera_20261106_v1/build_camera_model.py": "702b8afd2d361552d941c2b2fa225ab0afe7c29b49603ae0a0c6191b27e2e4eb",
    "optiland_uniform_spectrum_20261106_v1/final_manifest.json": "72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd",
    "optiland_uniform_spectrum_20261106_v1/final_config.json": "98aa7e06026d2dacbee2f5bde6a1b09a5bf49d9b7990f12f40b207a7bb1ceea8",
    "optiland_spectrum_closed_loop_20261106_v1/final_manifest.json": "39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6",
    "optiland_spectrum_closed_loop_20261106_v1/extract_spectrum_v7.py": "a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f",
}
def read(rel):
    return json.loads((BASE/rel).read_text(encoding="utf-8"))
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))
def cross(a,b):
    return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def basis_metrics(vectors):
    return {"max_unit_error":max(abs(dot(v,v)-1) for v in vectors),
            "max_orthogonality_error":max(abs(dot(vectors[i],vectors[j])) for i in range(3) for j in range(i)),
            "chirality":dot(cross(vectors[0],vectors[1]),vectors[2])}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",default="input_audit_v1.json")
    args=ap.parse_args()
    checks={}
    hashes=[]
    for name,expected in EXPECTED.items():
        p=BASE/name
        actual=hashlib.sha256(p.read_bytes()).hexdigest()
        hashes.append({"path":str(p.relative_to(ROOT)).replace(chr(92),"/"),
                       "size":p.stat().st_size,"sha256":actual,"expected_sha256":expected})
        checks["hash:"+name]=actual==expected
    g=read("optiland_paper_camera_20261106_v1/optical_geometry.json")
    c=read("optiland_uniform_spectrum_20261106_v1/final_config.json")
    n=read("optiland_spectrum_closed_loop_20261106_v1/native_anchor_summary.json")
    cam=g["camera"];det=g["detector"]
    mb=basis_metrics([cam["ex"],cam["ey"],cam["axis"]])
    db=basis_metrics([det["main_axis_design"],det["cross_axis_design"],det["normal_design"]])
    checks["camera_basis_orthonormal"]=max(mb["max_unit_error"],mb["max_orthogonality_error"])<1e-12
    checks["detector_basis_orthonormal"]=max(db["max_unit_error"],db["max_orthogonality_error"])<1e-12
    checks["active_slit_20x30"]=c["optics"]["slit_um"]==[20,30]
    checks["pupil_25mm"]=c["optics"]["pupil_diameter_mm"]==25.
    checks["orders_44_to_131"]=c["optics"]["orders"]==[44,131] and n["orders_total"]==88
    checks["actual_parent_focal_length"]=abs(cam["f_parent_mm"]-298.9756691543958)<1e-11
    checks["paraboloid_radius_focal_relation"]=abs(cam["radius_mm"]+2*cam["f_parent_mm"])<1e-11 and cam["conic"]==-1
    checks["offset_and_aperture"]=cam["offset_mm"]==35. and cam["clear_diameter_mm"]==68.
    checks["ccd_pixels_pitch"]=det["pixels"]==[2048,2048] and det["pixel_um"]==13.5
    checks["ccd_active_side"]=abs(det["active_side_mm"]-2048*13.5/1000)<1e-12
    checks["ray_quadrature_count"]=n["rays_per_anchor"]==7*7*4*24==4704
    checks["base_anchor_count"]=n["wavelength_anchor_cases"]==88*17
    s=c["source"]
    checks["uniform_source_only"]=s["additional_line_count"]==0 and s["lambda_range_nm"]==[200.,600.]
    checks["source_integral"]=math.isclose(s["constant_S0_W_per_nm"]*400,s["total_power_W"],rel_tol=1e-14)
    checks["no_random_realization"]="no random" in c["detector"]["frame"]
    checks["science_flat_independent_grid"]=c["science_forward_render"]["primary"]["requested_max_cell_nm"]==.0025 and c["flat_calibration"]["max_spectral_cell_nm"]==.005
    report={"task_id":"TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01",
            "created_utc":datetime.now(timezone.utc).isoformat(),"python":platform.python_version(),
            "status":"PASS_FROZEN_INPUT_CHECKS" if all(checks.values()) else "FAIL_FROZEN_INPUT_CHECKS",
            "scope":"Independent read-only checks of frozen Optiland sources. No COMSOL execution, optical propagation, or full-instrument L1/L2 claim.",
            "hashes":hashes,"checks":checks,"camera_basis":mb,"detector_basis":db,
            "base_native_ray_conditions":88*17*4704,
            "actual_camera":cam,"actual_detector":det,"source":s}
    out=Path(__file__).resolve().parent/args.output
    if out.parent!=Path(__file__).resolve().parent or out.exists():
        raise ValueError("Use a new explicit output filename in this review directory")
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"passed":sum(checks.values()),"checks":len(checks),"report":str(out),
                      "camera_basis":mb,"detector_basis":db},ensure_ascii=False,indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)
if __name__=="__main__":
    main()
