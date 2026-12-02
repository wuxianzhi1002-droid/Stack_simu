"""Finite-conjugate Michelson and three sample-window return paths. Units: mm, um."""
import argparse
from dataclasses import dataclass
import hashlib
from importlib.metadata import version
import json
from pathlib import Path

import numpy as np
from optiland import materials, optic
from optiland.rays import RealRays
from scipy.optimize import brentq, least_squares, root


ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "work/04_results_and_datasets/michelson_5roi_20261124_v1"
RF = ROOT / "work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1"
GEOMETRY = ROOT / "work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx"
G_PATH = OLD / "unified_geometry_02/geometry.json"
F_PATH = OLD / "folded_layout_02/layout.json"
M_PATH = OLD / "folded_plate_mapping_02/mapping.json"
CONFIG = RF / "bundle/code/config.json"
ANCHORS = (200, 400, 600)
PATHS = ("prompt", "cavity", "reference", "outer")
SHIFTS = (-4., 0., 4.)
P0 = np.array([0., 0., -100.])
P1 = np.array([-100., 0., 0.9575412395817])
P1_BASIS = np.array([[0., 0., -1.], [0., 1., 0.], [1., 0., 0.]])
PUPILS = np.array([[0., 0.], [.001, 0.], [-.001, 0.], [0., .001], [0., -.001]])
RX_BS = -np.pi/4
BS_BACK = 3 * np.array([-2**-.5, 0., 2**-.5])
COMP_FRONT = np.array([100., 0., 0.])
COMP_BACK = COMP_FRONT - BS_BACK
RF_WEDGE = np.deg2rad(.5)
RF_THICKNESS = 3.
RF_DIAMETER = 22.5
FIBER_RADIUS = .1
C79 = ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def glass_index(w_nm):
    u = (w_nm/1000)**2
    return np.sqrt(1 + sum(b*u/(u-c) for b, c in C79))


def metadata(w_nm):
    return RF / "data" / f"field_{w_nm:.6f}.json"


def direction(q):
    return np.r_[q, np.sqrt(1-np.dot(q, q))]


def direction_from_slopes(slopes):
    vector = np.r_[slopes, 1.]
    return vector / np.linalg.norm(vector)


def ray_at(p, v, w_nm, opl=0.):
    ray = RealRays(x=[p[0]], y=[p[1]], z=[p[2]], L=[v[0]], M=[v[1]], N=[v[2]],
                   intensity=[1.], wavelength=[w_nm/1000])
    ray.opd[:] = opl
    return ray


@dataclass(frozen=True)
class Face:
    name: str
    pos: tuple
    diameter: float
    mat: str = "air"
    ry: float = RX_BS
    rx: float = 0.
    rz: float = 0.
    radius: float = np.inf


def face(name, pos, mat="air", ry=RX_BS, diameter=50., **kw):
    return Face(name, tuple(pos), diameter, mat, ry, **kw)


def native(name, faces, start, w_nm):
    model = optic.Optic(name)
    model.surfaces.add(index=0, x=start[0], y=start[1], z=start[2], material="air", comment="Launch")
    glass = materials.IdealMaterial(n=float(glass_index(w_nm)))
    for i, f in enumerate(faces, 1):
        model.surfaces.add(index=i, x=f.pos[0], y=f.pos[1], z=f.pos[2], ry=f.ry,
                           rx=f.rx, rz=f.rz, radius=f.radius, aperture=f.diameter,
                           material=glass if f.mat == "C79-80" else f.mat,
                           is_stop=i == 1, comment=f.name)
    model.set_aperture("EPD", 1.)
    model.fields.set_type("object_height")
    model.fields.add(y=0.)
    model.wavelengths.add(w_nm/1000, is_primary=True)
    return model


def trace(model, p, v, w_nm, opl=0.):
    ray = ray_at(p, v, w_nm, opl)
    rows = []
    for surface in model.surfaces.surfaces[1:]:
        surface.trace(ray)
        hit = np.array([ray.x[0], ray.y[0], ray.z[0]])
        out = np.array([ray.L[0], ray.M[0], ray.N[0]])
        n = float(surface.material_pre.n(w_nm/1000))
        signed_distance = float(np.dot(hit-p, v))
        next_opl = float(ray.opd[0])
        error = max(float(np.linalg.norm((hit-p)-signed_distance*v)),
                    abs(next_opl - opl - n*signed_distance))
        if signed_distance < -1e-8 or error > 1e-7 or not np.isfinite(out).all():
            raise RuntimeError((surface.comment, signed_distance, error, out))
        surface.geometry.localize(ray)
        radius = float(np.hypot(ray.x[0], ray.y[0]))
        surface.geometry.globalize(ray)
        rows.append({"surface": surface.comment, "xyz_mm": hit.tolist(),
                     "direction": out.tolist(), "opl_mm": next_opl,
                     "distance_mm": signed_distance, "n_before": n,
                     "intersection_opl_error_mm": error, "local_radius_mm": radius,
                     "clear_radius_mm": float(surface.aperture.r_max), "native_alive": bool(ray.i[0] > 0)})
        p, v, opl = hit, out, next_opl
    return rows


def last(rows):
    row = rows[-1]
    return np.asarray(row["xyz_mm"]), np.asarray(row["direction"]), row["opl_mm"]


def to_p1(p):
    return (np.asarray(p)-P1) @ P1_BASIS


def surface_rx(normal):
    return -np.arcsin(normal[1])


def surface_ry(normal):
    return np.arctan2(normal[0], normal[2])


def tilted_face(name, pos, normal, mat, diameter):
    return face(name, pos, mat, ry=surface_ry(normal), rx=surface_rx(normal), diameter=diameter)


def sample_geometry(case, x_lower):
    # Fit a single physical orientation for nominal retrace of the cavity-mouth reflection.
    # Positive outer-to-inner wedge is the explicit mounting orientation about sample x.
    outer_angle = -np.arcsin(glass_index(400)*np.sin(RF_WEDGE))
    inner_angle = outer_angle + RF_WEDGE
    outer_n = np.array([np.cos(outer_angle), np.sin(outer_angle), 0.])
    inner_n = np.array([np.cos(inner_angle), np.sin(inner_angle), 0.])
    sx = np.array([0., 0., -1.])
    sy = np.cross(inner_n, sx)
    gap = case["gap_um"]/1000
    beta = np.deg2rad([case["beta_x_deg"], case["beta_y_deg"]])
    rear_n = inner_n - sx*np.tan(beta[0]) - sy*np.tan(beta[1])
    rear_n /= np.linalg.norm(rear_n)
    center = np.array([x_lower, RF_THICKNESS*inner_n[1]/(inner_n @ outer_n), -.9575412395817])
    outer = center - RF_THICKNESS*outer_n
    rear = center + gap*inner_n
    return outer, center, rear, outer_n, inner_n, rear_n, np.array([sx, sy])


def arm(name, w, shift=0., sample=None):
    transmission = "C79-80"
    reflection = "mirror"
    p1 = face("P1", P1, ry=np.pi/2, diameter=200.)
    bs_in = face("BS front return", (0, 0, 0), transmission)
    bs_out = face("BS rear output", BS_BACK)
    if name == "reference":
        sequence = [
            face("BS front input", (0, 0, 0), transmission), face("BS rear outbound", BS_BACK),
            face("scan mirror", (0, 0, 200.+shift), reflection, ry=0., diameter=100.),
            face("BS rear return", BS_BACK, transmission),
            face("BS front recombination", (0, 0, 0), reflection), bs_out, p1]
    else:
        sequence = [
            face("BS front input", (0, 0, 0), reflection),
            face("compensator front outbound", COMP_FRONT, transmission),
            face("compensator rear outbound", COMP_BACK)]
        if name == "baseline":
            sequence.append(face("old fixed mirror", (200., 0., 0.), reflection,
                                 ry=np.pi/2, diameter=100.))
        else:
            outer, lower, rear, no, nl, nr, _ = sample
            window = lambda title, mat: tilted_face(title, outer, no, mat, RF_DIAMETER)
            mouth = lambda title, mat: tilted_face(title, lower, nl, mat, RF_DIAMETER)
            if name == "outer":
                sequence.append(window("RF outer reflection", reflection))
            else:
                sequence.append(window("RF outer outbound", transmission))
                if name == "prompt":
                    sequence.append(mouth("RF lower prompt reflection", reflection))
                else:
                    sequence += [mouth("RF lower into cavity", "air"),
                                 tilted_face("backplate effective reflection", rear, nr, reflection, RF_DIAMETER),
                                 mouth("RF lower out of cavity", transmission)]
                sequence.append(window("RF outer return", "air"))
        sequence += [face("compensator rear return", COMP_BACK, transmission),
                     face("compensator front return", COMP_FRONT), bs_in, bs_out, p1]
    return native(name, sequence, P0, w)


class Relay:
    def __init__(self, geometry, folded, mapping):
        self.geometry = geometry
        self.fold = np.array(folded["fold_center_p1_mm"])
        self.fold_normal = np.array(folded["fold_normal_p1"])
        self.basis = np.array(mapping["fold_frame_basis"])
        self.front = self.fold + self.basis @ mapping["plate_front_mm"]
        self.rear = self.fold + self.basis @ mapping["plate_rear_mm"]
        normal = mapping["plate_normal"]
        self.old_plate_slopes = np.asarray(normal[:2])/normal[2]
        self.thickness = mapping["plate_thickness_mm"]
        self.fiber = self.fold + self.basis @ [0., 0., mapping["fiber_plane_z_mm"]]
        self.fibers = np.array(mapping["fixed_fiber_centers_mm"])

    def plane(self, distance):
        return self.fold + self.basis @ [0., 0., distance]

    def optic(self, w, radius=-4000., distance=2000., slopes=None):
        if slopes is None:
            slopes = self.old_plate_slopes
        normal = self.basis @ direction_from_slopes(slopes)
        rear = self.front + self.thickness*normal
        sequence = [
            face("primary spherical mirror", (0., 0., self.geometry["mirror_z_from_p1_mm"]),
                 "mirror", ry=np.deg2rad(.5), diameter=100., radius=radius),
            face("fold mirror", self.fold, "mirror", ry=np.deg2rad(1), rx=-np.pi/4, diameter=40.),
            tilted_face("corrector front", self.front, normal, "C79-80", 100.),
            tilted_face("corrector rear", rear, normal, "air", 100.),
            face("five-fiber plane", self.plane(distance), ry=0., rx=-np.pi/2, diameter=100.)]
        return native("shared folded relay", sequence, np.zeros(3), w)

    def continue_trace(self, model, arm_rows, w):
        p, v, opl = last(arm_rows)
        p, v = to_p1(p), v @ P1_BASIS
        rows = trace(model, p, v, w, opl)
        t = float((self.fold-p) @ self.fold_normal / (v @ self.fold_normal))
        fold_clearance = float(np.linalg.norm(p + t*v-self.fold)-20.)
        blocked = 0. < t < rows[0]["distance_mm"] and fold_clearance < 0.
        xy = ((last(rows)[0]-self.fiber) @ self.basis)[:2]
        return rows, xy, fold_clearance, blocked


def launch_at(model, sample, field_uv, q, w, name="RF lower prompt reflection"):
    """Aim each P0 direction at the SAME actual sample-plane point."""
    center, basis = sample[1], sample[-1]
    v = direction(q)

    def hit(p0):
        row = next(row for row in trace(model, p0, v, w) if row["surface"] == name)
        return (np.array(row["xyz_mm"])-center) @ basis.T

    h0 = hit(P0)
    jac = np.column_stack((hit(P0+[1, 0, 0])-h0, hit(P0+[0, 1, 0])-h0))
    p = P0 + np.r_[np.linalg.solve(jac, np.asarray(field_uv)-h0), 0.]
    if np.linalg.norm(hit(p)-field_uv) > 1e-9:
        raise RuntimeError("Sample aim did not close")
    return p, v


def audit_baseline(relay, w):
    """Replay the saved chief with old physical surfaces and unchanged receiver."""
    old_relay = relay.optic(w)
    rows = trace(old_relay, np.zeros(3), np.array([0., 0., 1.]), w)
    g = next(r for r in relay.geometry["results"] if r["wavelength_nm"] == w and r["arm"] == "reflected")
    f = next(r for r in read(F_PATH)["rows"] if r["wavelength_nm"] == w and r["arm"] == "reflected")
    m = next(r for r in read(M_PATH)["rows"] if r["wavelength_nm"] == w and r["arm"] == "reflected")
    expect = [g["mirror_xyz_mm"][0], f["fold_points_mm"][0],
              relay.fold + relay.basis @ m["plate_front_mm"][0],
              relay.fold + relay.basis @ m["plate_rear_mm"][0],
              relay.fiber + relay.basis @ [*m["image_xy_mm"][0], 0.]]
    return [float(np.linalg.norm(np.array(r["xyz_mm"])-e)) for r, e in zip(rows, expect)]


def object_rays(prompt, sample, field, w, pupils):
    return [trace(prompt, *launch_at(prompt, sample, field, q, w), w) for q in pupils]


def object_mapping(relay, model, arm_rays, w):
    xy = np.array([relay.continue_trace(model, rows, w)[1] for rows in arm_rays])
    b = np.column_stack((xy[1]-xy[2], xy[3]-xy[4]))/.002
    return xy[0], b, xy


def opdiff(row_a, row_b):
    """Reference minus sample rays, and plane-wave eikonal at sample's P1 hit."""
    pa, _, a = last(row_a)
    pb, vb, b = last(row_b)
    return b-a, b-a+float(vb @ (pa-pb))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new output directory")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    config = read(CONFIG)
    case = config["case"]
    relay = Relay(read(G_PATH), read(F_PATH), read(M_PATH))
    w = 400
    baseline_errors = audit_baseline(relay, w)
    assert max(baseline_errors) < 1e-8
    for a in ANCHORS:
        assert abs(glass_index(a)-read(metadata(a))["medium_index"]) < 1e-8
    nominal_reference = trace(arm("reference", w), P0, direction([0, 0]), w)
    old_arm = trace(arm("baseline", w), P0, direction([0, 0]), w)
    assert np.linalg.norm(last(nominal_reference)[0]-last(old_arm)[0]) < 1e-8
    assert abs(opdiff(old_arm, nominal_reference)[0]) < 1e-8

    def offset(x):
        candidate = sample_geometry(case, x)
        rows = trace(arm("prompt", w, sample=candidate), P0, direction([0, 0]), w)
        return opdiff(rows, nominal_reference)[0]

    unshifted_offset = offset(200.)
    x_lower = brentq(offset, 190., 200., xtol=1e-10)
    sample = sample_geometry(case, x_lower)
    prompt = arm("prompt", w, sample=sample)
    center = np.zeros(2)
    roi = np.array(config["spatial"]["roi_centers_m"])*1000
    old = relay.optic(w)
    field_rays = [object_rays(prompt, sample, field, 400, PUPILS) for field in roi]
    axis_rays = field_rays[0]
    _, old_b, _ = object_mapping(relay, old, axis_rays, 400)

    def field_image(model):
        return np.array([relay.continue_trace(model, rays[0], 400)[1] for rays in field_rays])

    def field_jacobian(model):
        points = field_image(model)
        return np.column_stack((points[2]-points[1], points[4]-points[3]))/.5

    def solve_conjugate(slopes):
        def residual(params):
            model = relay.optic(400, *params, slopes)
            _, b, _ = object_mapping(relay, model, axis_rays, 400)
            a = field_jacobian(model)
            return [(b[0, 0]+b[1, 1])/2000., (np.linalg.norm(a, "fro")/np.sqrt(2))-1.]
        fit = root(residual, [-2600., 600.], options={"eps": 1e-7})
        assert fit.success and np.linalg.norm(fit.fun) < 1e-8
        assert 510 < fit.x[1] < 800
        return fit.x

    fixed_centers = {a: arm("prompt", a, sample=sample) for a in ANCHORS}
    center_rays = {}
    for a in ANCHORS:
        p, v = launch_at(fixed_centers[a], sample, center, np.zeros(2), a)
        center_rays[a] = trace(fixed_centers[a], p, v, a)

    def chief(a, radius, distance, slopes):
        return relay.continue_trace(relay.optic(a, radius, distance, slopes), center_rays[a], a)[1]

    def color_residual(slopes):
        radius, distance = solve_conjugate(slopes)
        origin = chief(400, radius, distance, slopes)
        return np.concatenate([chief(a, radius, distance, slopes)-origin for a in (200, 600)])

    uncorrected_color = color_residual(relay.old_plate_slopes)
    fit = least_squares(color_residual, relay.old_plate_slopes, bounds=([-1.8,-1.8],[1.8,1.8]),
                        xtol=1e-8, ftol=1e-8, gtol=1e-9, diff_step=1e-4)
    assert fit.success
    slopes = fit.x
    radius, distance = solve_conjugate(slopes)
    upgraded = relay.optic(w, radius, distance, slopes)
    origin, new_b, _ = object_mapping(relay, upgraded, axis_rays, w)
    old_a, new_a = field_jacobian(old), field_jacobian(upgraded)
    nominal_hits = field_image(upgraded)
    # Reflection reverses the Y mapping. Assign the physical Y cores
    # by position before registering the array with a rigid rotation.
    physical_core_ids = [0, 1, 2, 4, 3]
    relative = (relay.fibers-relay.fibers[0])[physical_core_ids]
    u, _, vt = np.linalg.svd(relative.T @ (np.asarray(nominal_hits)-origin))
    rotation = u @ vt
    assert np.linalg.det(rotation) > 0.
    targets = relative @ rotation + origin
    baseline_tests = []
    for j, field in enumerate(roi):
        for label, relay_model in (("old", old), ("finite", upgraded)):
            _, b, points = object_mapping(relay, relay_model, field_rays[j], w)
            baseline_tests.append(dict(roi=j, mode=label, pupil_B_mm=b.tolist(),
                                       point_uv_mm=field.tolist(), image_hits_mm=points.tolist()))
    ray_cases = []
    for w in ANCHORS:
        rel = relay.optic(w, radius, distance, slopes)
        fixed = {name: arm(name, w, sample=sample) for name in ("prompt", "cavity", "outer")}
        refs = {shift: arm("reference", w, shift) for shift in SHIFTS}
        for j, field in enumerate(roi):
            for k, q in enumerate(PUPILS):
                p, v = launch_at(fixed["prompt"], sample, field, q, w)
                tracked = {}
                for name in PATHS:
                    models = refs if name == "reference" else {0.: fixed[name]}
                    for shift, model in models.items():
                        a = trace(model, p, v, w)
                        b, xy, clearance, blocked = relay.continue_trace(rel, a, w)
                        valid = not blocked and all(row["native_alive"] for row in a+b)
                        item = dict(path=name, shift_mm=shift, arm=a, relay=b,
                                    fold_inbound_clearance_mm=clearance, valid=valid,
                                    fiber_xy_mm=xy.tolist(),
                                    error_to_target_mm=float(np.linalg.norm(xy-targets[j])),
                                    inside_target=bool(valid and np.linalg.norm(xy-targets[j]) <= FIBER_RADIUS))
                        tracked[(name, shift)] = item
                scan = []
                for shift in SHIFTS:
                    ref = tracked[("reference", shift)]
                    for name in ("prompt", "cavity"):
                        fixed_item = tracked[name, 0.]
                        a, b = fixed_item["arm"], ref["arm"]
                        pa, va, _ = last(a)
                        pb, vb, _ = last(b)
                        geometric, phase = opdiff(a, b)
                        scan.append(dict(fixed_path=name, shift_mm=shift,
                                         opl_ref_minus_sample_mm=geometric,
                                         local_plane_eikonal_mm=phase,
                                         image_opl_ref_minus_sample_mm=last(ref["relay"])[2]-last(fixed_item["relay"])[2],
                                         p1_shear_mm=float(np.linalg.norm(pa-pb)),
                                         p1_angle_rad=float(np.arctan2(np.linalg.norm(np.cross(va,vb)), va@vb)),
                                         fiber_shear_mm=float(np.linalg.norm(np.array(ref["fiber_xy_mm"])-fixed_item["fiber_xy_mm"]))))
                ray_cases.append(dict(wavelength_nm=w, roi=j, pupil=k, sample_uv_mm=field.tolist(),
                                      p0_xyz_mm=p.tolist(), p0_direction=v.tolist(),
                                      paths=list(tracked.values()), scan=scan))

    for group in ray_cases:
        for item in group["paths"]:
            if item["path"] != "outer":
                assert item["valid"], (group["wavelength_nm"], group["roi"], group["pupil"], item["path"], item)
    inputs = [G_PATH, F_PATH, M_PATH, CONFIG, GEOMETRY, *(metadata(w) for w in ANCHORS),
              ROOT / "wiki/04_Experiments/Michelson_FTS_Stage1_20261125.md",
              ROOT / "work/02_analysis_code/michelson_5roi_20261124_v1/goal1_optical_continuous_3d_v5.py",
              ROOT / "work/04_results_and_datasets/michelson_sample_arm_layout_20261128_v1/sample_arm_michelson_5roi.svg",
              ROOT / "wiki/04_Experiments/VirtualLab_Manual_Model_Requirements_20260928.md",
              RF / "bundle/code/model.py",
              RF / "bundle/frozen_snapshot/work/02_analysis_code/open_optics_tilt_relay_20261002/spatial.py",
              RF / "bundle/frozen_snapshot/work/02_analysis_code/open_optics_validation_20261002/interfaces.py"]
    report = dict(optiland=version("optiland"), wavelengths_nm=ANCHORS, legacy_replay_errors_mm=baseline_errors,
                  case=case, stack_from_gap=["HSQ", "PSS", "SOC", "TiO2", "Cu (semi-infinite TMM proxy)"],
                  complex_coefficients_modeled=False, front_window_clear_diameter_mm=RF_DIAMETER,
                  front_window_vertex_thickness_mm=RF_THICKNESS,
                  front_window_wedge_deg=float(np.rad2deg(RF_WEDGE)),
                  outer_vertex_mm=sample[0].tolist(), RF_lower_vertex_mm=sample[1].tolist(),
                  backplate_vertex_mm=sample[2].tolist(), normals_fts=[x.tolist() for x in sample[3:6]],
                  object_uv_basis_fts=sample[-1].tolist(), unshifted_ref_minus_prompt_OPL_mm=unshifted_offset,
                  RF_lower_axial_shift_mm=x_lower-200, old_primary_radius_mm=-4000.,
                  new_primary_radius_mm=radius, old_A=old_a.tolist(), new_A=new_a.tolist(),
                  new_fold_to_fiber_mm=distance, old_fold_to_fiber_mm=2000.,
                  new_fiber_plane_origin_p1_mm=relay.plane(distance).tolist(),
                  old_corrector_slopes=relay.old_plate_slopes.tolist(), new_corrector_slopes=slopes.tolist(),
                  center_color_without_plate_retilt_mm=uncorrected_color.reshape(2, 2).tolist(),
                  center_color_after_plate_retilt_mm=fit.fun.reshape(2, 2).tolist(),
                  old_B_mm=old_b.tolist(), new_B_mm=new_b.tolist(),
                  axis_image_xy_mm=origin.tolist(), fiber_centers_mm=targets.tolist(),
                  legacy_fiber_centers_mm=relay.fibers.tolist(), fiber_rotation=rotation.tolist(),
                  physical_core_ids=physical_core_ids,
                  fiber_radius_mm=FIBER_RADIUS, object_roi_uv_mm=roi.tolist(), p0_pupil_q=PUPILS.tolist(),
                  baseline_tests=baseline_tests,
                  inputs_sha256={path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in inputs})
    args.output.mkdir(parents=True)
    dump(args.output/"geometry.json", report)
    dump(args.output/"ray_traces.json", ray_cases)
    dump(args.output/"validation.json", validate(ray_cases))
    write_tables(args.output, ray_cases)
    models = {name: arm(name, 400, sample=sample) for name in PATHS}
    models.update({"old_fixed_mirror": arm("baseline", 400),
                   "old_relay": old, "finite_relay": upgraded,
                   "reference_minus4": arm("reference", 400, -4),
                   "reference_plus4": arm("reference", 400, 4)})
    from optiland.fileio import load_optiland_file, save_optiland_file
    native_dir = args.output/"native_400nm"
    native_dir.mkdir()
    for name, model in models.items():
        path = native_dir/f"{name}.json"
        save_optiland_file(model, str(path))
        replay = load_optiland_file(str(path))
        p, v = (np.zeros(3), np.array([0., 0., 1.])) if "relay" in name else (P0, direction([0., 0.]))
        np.testing.assert_allclose(last(trace(replay, p, v, 400))[0], last(trace(model, p, v, 400))[0], atol=1e-9)
    from plot_layout import draw
    draw(args.output, report, ray_cases, models)



def validate(cases):
    """Validate sampled rays and tabulate native scan paths without weighting."""
    by_anchor = {}
    max_geom_error, max_phase_error, max_segment_error = 0., 0., 0.
    for w in ANCHORS:
        groups = [case for case in cases if case["wavelength_nm"] == w]
        max_p0 = max(np.linalg.norm(np.asarray(case["p0_xyz_mm"])[:2]) for case in groups)
        check = {"max_p0_radius_mm": max_p0, "paths": {}, "scan": {}}
        for name in PATHS:
            rows = [p for case in groups for p in case["paths"] if p["path"] == name]
            max_segment_error = max(max_segment_error, max(s["intersection_opl_error_mm"]
                                   for p in rows for s in p["arm"]+p["relay"]))
            check["paths"][name] = dict(
                count=len(rows), aperture_pass_count=sum(p["valid"] for p in rows),
                target_core_hit_count=sum(p["inside_target"] for p in rows),
                max_target_error_mm=max((p["error_to_target_mm"] for p in rows if p["valid"]), default=None),
                min_primary_margin_mm=min(p["relay"][0]["clear_radius_mm"]-p["relay"][0]["local_radius_mm"] for p in rows),
                min_fold_inbound_margin_mm=min(p["fold_inbound_clearance_mm"] for p in rows))
        for name in ("prompt", "cavity"):
            rows = [s for case in groups for s in case["scan"] if s["fixed_path"] == name]
            matched = []
            for case in groups:
                pair = [s for s in case["scan"] if s["fixed_path"] == name]
                opl = {s["shift_mm"]: s["opl_ref_minus_sample_mm"] for s in pair}
                phase = {s["shift_mm"]: s["local_plane_eikonal_mm"] for s in pair}
                assert opl[-4.] < 0 < opl[4.]
                assert phase[-4.] < 0 < phase[4.]
                cos = case["p0_direction"][2]
                for shift in (-4., 4.):
                    max_geom_error = max(max_geom_error, abs(opl[shift]-opl[0.]-2*shift/cos))
                    max_phase_error = max(max_phase_error, abs(phase[shift]-phase[0.]-2*shift*cos))
                matched.append(-opl[0.]*4/(opl[4.]-opl[0.]))
            chief = [s for s in groups[0]["scan"] if s["fixed_path"] == name]
            check["scan"][name] = dict(
                chief_shift_opd_mm=[[s["shift_mm"], s["opl_ref_minus_sample_mm"]] for s in chief],
                chief_match_shift_mm=matched[0], match_shift_range_mm=[min(matched), max(matched)],
                max_p1_shear_mm=max(s["p1_shear_mm"] for s in rows),
                max_p1_angle_mrad=1000*max(s["p1_angle_rad"] for s in rows),
                max_fiber_shear_um=1000*max(s["fiber_shear_mm"] for s in rows))
        by_anchor[w] = check
    assert max_geom_error < 1e-8 and max_phase_error < 1e-8
    return dict(wavelengths=by_anchor, largest_segment_check_error_mm=max_segment_error,
                largest_scan_geometry_increment_error_mm=max_geom_error,
                largest_scan_eikonal_increment_error_mm=max_phase_error)

def write_tables(out, cases):
    import csv
    tables = {
        "roi_hits.csv": ("paths", ("path", "shift_mm", "valid", "fiber_xy_mm", "error_to_target_mm",
                                  "inside_target", "fold_inbound_clearance_mm")),
        "scan_opd.csv": ("scan", ("fixed_path", "shift_mm", "opl_ref_minus_sample_mm",
                                 "local_plane_eikonal_mm", "image_opl_ref_minus_sample_mm",
                                 "p1_shear_mm", "p1_angle_rad", "fiber_shear_mm")),
    }
    for filename, (group, keys) in tables.items():
        with (out/filename).open("w", newline="", encoding="utf-8") as stream:
            fields = ("wavelength_nm", "roi", "pupil")
            writer = csv.writer(stream)
            writer.writerow(fields + keys)
            for case in cases:
                for row in case[group]:
                    writer.writerow([case[key] for key in fields] + [row[key] for key in keys])


if __name__ == "__main__":
    main()
