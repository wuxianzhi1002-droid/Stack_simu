"""Audit all finite components and air paths in the nominal v2 U configuration."""
import json
from dataclasses import asdict
from itertools import combinations, product
from pathlib import Path

import numpy as np

import kohler_illuminator_optiland as illum
import return_fts_relay_optiland as relay
from audit_v1 import segment_closest, unit
from geometry_solids import Box, Capsule, Cylinder, OAP, UZ, clearance
from optiland_primitives import load_eq99x_spectrum, oap45_geometry

OUT = illum.OUT_DIR
OAP_BLANK_DEPTH_MM = {1: 8.0, 2: 12.0, 3: 8.0, 4: 8.0, 5: 8.0}
SCAN_TRAVEL_MM = 4.0
# Longitudinal distance is measured from the nominal reflective face, along
# the mechanical rear axis. Nonadjacent rays see the full solid outer envelopes.
# Radii are derived from clipped optical surfaces and the finite source
# launch; the independently traced ray-hit extrema are also checked below.
LAUNCH_NA = 0.095
SAMPLE_NA = 0.015
ILLUM_PATH = ["EQ99X", "OAP1", "FS", "OAP2", "AS", "M_illum", "OAP3", "BS1", "RF_Sample"]


def load_geometry():
    return tuple(
        {name: np.asarray(value, dtype=float) if isinstance(value, list) else value
         for name, value in json.loads((OUT / filename).read_text(encoding="utf-8"))["geometry"].items()
         if name != "det_centers_mm"}
        for filename in ("kohler_verification.json", "return_fts_verification.json")
    )


def build_components(k, r):
    p = {name: k[key] for name, key in [
        ("EQ99X", "p_eq99x"), ("FS", "p_fs"), ("AS", "p_as"), ("M_illum", "p_m_illum"),
        ("BS1", "bs1_front"), ("OAP1", "p_oap1"), ("OAP2", "p_oap2"), ("OAP3", "p_oap3"),
        ("RF_Sample", "p_cav"),
    ]}
    p.update({name: r[key] for name, key in [
        ("OAP4", "p_oap4"), ("BS2", "p_bs2_front"), ("Comp", "p_comp_front"),
        ("M_fixed", "p_mfixed"), ("M_scan", "p_mscan_nom"), ("OAP5", "p_oap5"), ("Detector", "p_det"),
    ]})
    result = {}

    def add(name, surface_ca, surface_outer, blank, holder):
        result[name] = {
            "clear_surface": surface_ca, "outer_surface": surface_outer,
            "blank": blank, "holder": holder if isinstance(holder, list) else [holder],
        }

    specs = (
        (k["d_in1"], k["d_out1"], illum.EFL1_MM, "focus_to_collimated"),
        (k["d_in2"], k["d_out2"], illum.EFL2_MM, "collimated_to_focus"),
        (k["d_in3"], k["d_out3"], illum.EFL3_MM, "focus_to_collimated"),
        (r["d_in4"], r["d_col_fts"], relay.EFL4_MM, "focus_to_collimated"),
        (r["d_to_oap5"], r["d_out5"], relay.EFL5_MM, "collimated_to_focus"),
    )
    for index, (incoming, outgoing, focal, mode) in enumerate(specs, start=1):
        name = f"OAP{index}"
        g = oap45_geometry(p[name], incoming, outgoing, focal, mode)
        axis = unit(incoming - outgoing)
        radius = 25.4 if index == 2 else 12.7
        arguments = (p[name], g["B"], g["f_p"], g["x_patch"])
        add(name, OAP(*arguments, 0.9 * radius, axis), OAP(*arguments, radius, axis),
            OAP(*arguments, radius, axis, OAP_BLANK_DEPTH_MM[index]),
            Cylinder(p[name], axis, 38.0 if index == 2 else 22.0,
                     29.0 if index == 2 else 24.0, -1.0))

    for name, axis, ca in [("FS", k["d_out1"], illum.D_FS_MM/2),
                            ("AS", k["d_out2"], illum.EFL3_MM * 0.015)]:
        add(name, Cylinder(p[name], axis, ca, 0.0), Cylinder(p[name], axis, 5.0, 0.0),
            Cylinder(p[name], axis, 5.0, 2.0), Cylinder(p[name], axis, 15.0, 5.0, -5.0))

    for name, axis, radius_ca, thickness in [
        ("M_illum", -k["n_m_illum"], illum.M_ILLUM_R_CA_MM, 6.0),
        ("BS1", k["bs1_normal"], 12.7, illum.THICK_BS1_MM),
        ("BS2", -r["n_bs2"], relay.R_CUT_FTS_MM, relay.THICK_BS2_MM),
        ("Comp", -r["n_bs2"], relay.R_CUT_FTS_MM, relay.THICK_COMP_MM),
        ("M_fixed", r["u_armA"], relay.R_CUT_FTS_MM, 6.0),
        ("M_scan", r["d_col_fts"], relay.R_CUT_FTS_MM, 6.0),
    ]:
        sweep = SCAN_TRAVEL_MM if name == "M_scan" else 0.0
        plate = name in {"BS1", "BS2", "Comp"}
        mount_front = -11.0 if plate else -1.0
        holders = [Cylinder(p[name], axis, 22.0, mount_front + 25.0 + sweep, mount_front - sweep)]
        if name == "M_scan":
            # 44 x 44 mm body, extending 45 mm behind the rearmost moving carriage.
            stage_frame = np.column_stack([axis, np.cross(UZ, axis), UZ])
            holders.append(Box(p[name] + 43.5 * axis, stage_frame, np.array([22.5, 22.0, 22.0])))
        add(name, Cylinder(p[name], axis, radius_ca, sweep, -sweep),
            Cylinder(p[name], axis, 12.7, sweep, -sweep),
            Cylinder(p[name], axis, 12.7, thickness + sweep, -sweep), holders)

    add("EQ99X", Cylinder(p["EQ99X"], -k["d_in1"], source_radius(), 0.0),
        Cylinder(p["EQ99X"], -k["d_in1"], 2.0, 0.0),
        Cylinder(p["EQ99X"], -k["d_in1"], 2.0, 3.0),
        Cylinder(p["EQ99X"], -k["d_in1"], 18.0, 60.0))
    add("Detector", Cylinder(p["Detector"], r["d_out5"], .35, 0.0),
        Cylinder(p["Detector"], r["d_out5"], 5.0, 0.0),
        Cylinder(p["Detector"], r["d_out5"], 5.0, 5.0),
        Cylinder(p["Detector"], r["d_out5"], 15.0, 40.0))
    rf = Cylinder(p["RF_Sample"], -UZ, 15.0, 3.0)
    add("RF_Sample", rf, rf, rf, [])
    return p, result


def source_radius():
    spectrum = load_eq99x_spectrum()
    return 4.0 * max(spectrum["sx_mm"], spectrum["sy_mm"])


def oap_pass_radius(surface):
    sag_bound = (2*surface.x_patch*surface.radius+surface.radius**2)/(4*surface.focal_parent)
    return float(np.hypot(surface.radius, sag_bound))


def launch_oap1_bound(surface, incoming):
    # For h = t*incoming + transverse, the patch-tangent normal obeys
    # |normal?h| <= |h|?/(4 fp). This tightens the clear-aperture sphere
    # using the fixed 4-sigma launch extent and the 0.095 launch cone.
    radius = oap_pass_radius(surface)
    cos_inc = abs(float(surface.axis @ incoming))
    sin_inc = np.sqrt(1.0-cos_inc**2)
    tan_launch = LAUNCH_NA / np.sqrt(1.0-LAUNCH_NA**2)
    for _ in range(6):
        transverse = source_radius() + (illum.EFL1_MM + radius)*tan_launch
        axial = (sin_inc*transverse + radius**2/(4*surface.focal_parent))/cos_inc
        radius = min(radius, float(np.hypot(axial, transverse)))
    return radius + 1e-8


def station_bounds(k, r, components):
    ca = {name: item["clear_surface"] for name, item in components.items()}
    rf_return_max_r = .35 + illum.THICK_RF_MM*SAMPLE_NA/np.sqrt(1.0-SAMPLE_NA**2)
    # The BS1 rear surface's geometric center and traced sample-side chief
    # intersection are separated by 3 mm (offset within the parallel plane).
    rear_offset = np.linalg.norm(k["bs1_front"] + illum.THICK_BS1_MM*k["bs1_normal"] - r["p_bs1_hit"])
    lighting = {
        "EQ99X": source_radius(), "OAP1": launch_oap1_bound(ca["OAP1"], k["d_in1"]),
        "FS": ca["FS"].radius, "OAP2": oap_pass_radius(ca["OAP2"]), "AS": ca["AS"].radius,
        "M_illum": ca["M_illum"].radius, "OAP3": oap_pass_radius(ca["OAP3"]),
        "BS1_front": ca["BS1"].radius, "BS1_rear": ca["BS1"].radius + rear_offset,
        "RF_Sample": np.hypot(illum.THICK_RF_MM, 12.7),
    }
    returning = {
        "RF_Sample": np.hypot(illum.THICK_RF_MM, rf_return_max_r),
        "BS1": ca["BS1"].radius, "OAP4": oap_pass_radius(ca["OAP4"]),
        "BS2": np.hypot(relay.THICK_BS2_MM, ca["BS2"].radius),
        "Comp": np.hypot(relay.THICK_COMP_MM, ca["Comp"].radius),
        "M_fixed": ca["M_fixed"].radius, "M_scan": ca["M_scan"].radius,
        "OAP5": oap_pass_radius(ca["OAP5"]), "Detector": components["Detector"]["outer_surface"].radius,
    }
    return lighting, returning


def build_beams(p, r, k, components):
    lighting, returning = station_bounds(k, r, components)
    beams = {}
    for a, b in zip(ILLUM_PATH, ILLUM_PATH[1:]):
        a_center = r["p_bs1_hit"] if a == "BS1" else p[a]
        a_radius = lighting["BS1_rear" if a == "BS1" else a]
        b_radius = lighting["BS1_front" if b == "BS1" else b]
        beams[(a, b)] = ("illumination", Capsule(a_center, p[b], a_radius, b_radius))
    pairs = [("RF_Sample", "BS1"), ("BS1", "OAP4"), ("OAP4", "BS2"), ("BS2", "Comp"),
             ("Comp", "M_fixed"), ("BS2", "M_scan"), ("BS2", "OAP5"), ("OAP5", "Detector")]
    for a, b in pairs:
        start = r["p_bs1_hit"] if a == "BS1" else p[a]
        stop = r["p_bs1_hit"] if b == "BS1" else p[b]
        if b == "M_scan":
            stop = stop + SCAN_TRAVEL_MM * r["d_col_fts"]
        beams[(a, b)] = ("return", Capsule(start, stop, returning[a], returning[b]))
    return beams


def entry(name1, name2, bounds, **more):
    return {"first": name1, "second": name2, "clearance_lower_mm": bounds[0],
            "clearance_upper_mm": bounds[1], **more}


def geometry_dict(shape):
    return {"shape": type(shape).__name__, **{key: (value.tolist() if isinstance(value, np.ndarray) else value)
                                             for key, value in asdict(shape).items()}}


def ordering(rows):
    return sorted(rows, key=lambda row: row["clearance_lower_mm"])


def source_working_distances(p, components, beams, k):
    source = p["EQ99X"]
    oap = components["OAP1"]["outer_surface"]
    holder, = components["OAP1"]["holder"]
    point = Capsule(source, source, 0.0, 0.0)
    _, beam = beams[("OAP1", "FS")]
    offset = source - holder.center
    axial = offset @ holder.axis
    radial = np.linalg.norm(offset - axial * holder.axis)
    end_rim_distances = [np.hypot(axial - height, holder.radius - radial)
                         for height in (holder.front, holder.back)]
    return {
        "chief_focus_to_patch_mm": float(np.linalg.norm(source - oap.center)),
        "point_to_oap1_outer_rim_min_mm": oap.focal_parent + (oap.x_patch-oap.radius)**2/(4*oap.focal_parent),
        "point_to_oap1_clear_rim_min_mm": oap.focal_parent + (oap.x_patch-.9*oap.radius)**2/(4*oap.focal_parent),
        "point_to_holder_rim_min_mm": float(min(end_rim_distances)),
        "point_to_holder_outer_volume_lower_upper_mm": clearance(point, holder),
        "point_to_oap1_fs_envelope_lower_upper_mm": clearance(point, beam),
        "first_axial_intercept_of_holder_projection_mm":
            float((holder.support(-k["d_in1"]) - source) @ k["d_in1"]),
    }


def audit(p, r, k, components, beams):
    air = {}
    for name, item in components.items():
        air[name] = {
            "clear_surface_z_max_mm": float(item["clear_surface"].support(UZ)[2]),
            "outer_surface_z_max_mm": float(item["outer_surface"].support(UZ)[2]),
            "blank_z_max_mm": float(item["blank"].support(UZ)[2]),
            "holder_z_max_mm": max((float(g.support(UZ)[2]) for g in item["holder"]), default=None),
        }
    surfaces_ok = all(max(row["outer_surface_z_max_mm"], row["blank_z_max_mm"]) <= -15.0
                      for name, row in air.items() if name != "RF_Sample")
    holders_ok = all(row["holder_z_max_mm"] <= -3.0 for name, row in air.items() if name != "RF_Sample")
    beam_pairs, solid_pairs, blank_beam, holder_beam = [], [], [], []
    for ((a, b), (_, beam1)), ((c, d), (_, beam2)) in combinations(beams.items(), 2):
        if {a, b} & {c, d}:
            continue
        # Illumination and return occupy the same straight access path at RF;
        # both are listed to keep the two BS1 faces explicit.
        distance, point1, point2 = segment_closest(beam1.start, beam1.end, beam2.start, beam2.end)
        beam_pairs.append(entry(f"{a} -> {b}", f"{c} -> {d}", clearance(beam1, beam2),
                                axis_distance_mm=distance, axis_points_mm=[point1.tolist(), point2.tolist()]))
    for (a, first), (b, second) in combinations(components.items(), 2):
        parts1 = [first["blank"], *first["holder"]]
        parts2 = [second["blank"], *second["holder"]]
        checks = [(clearance(x, y), i, j) for (i, x), (j, y) in product(enumerate(parts1), enumerate(parts2))]
        distance, i, j = min(checks)
        solid_pairs.append(entry(a, b, distance, first_part=i, second_part=j))
    for name, element in components.items():
        for (a, b), (_, beam) in beams.items():
            if name in (a, b):
                continue
            leg = f"{a} -> {b}"
            blank_beam.append(entry(name, leg, clearance(element["blank"], beam)))
            if element["holder"]:
                bounds = min(clearance(holder, beam) for holder in element["holder"])
                holder_beam.append(entry(name, leg, bounds))
    beam_pairs, solid_pairs, blank_beam, holder_beam = map(ordering, (beam_pairs, solid_pairs, blank_beam, holder_beam))
    ray_envelope_gates = {
        "beams_disjoint": beam_pairs[0]["clearance_lower_mm"] > 0.0,
        "solid_pairs_disjoint": solid_pairs[0]["clearance_lower_mm"] > 0.0,
        "blanks_to_beams_at_least_10mm": blank_beam[0]["clearance_lower_mm"] >= 10.0,
        "holders_to_beams_disjoint": holder_beam[0]["clearance_lower_mm"] > 0.0,
    }
    opd_axis = unit(r["d_col_fts"])
    lateral = np.cross(opd_axis, UZ)
    det_side = [float((position - r["p_bs2_front"]) @ lateral) for position in (r["p_oap5"], r["p_det"])]
    lighting, returning = station_bounds(k, r, components)
    radii = {f"{path}/{name}": float(value) for path, data in
             (("illumination", lighting), ("return", returning)) for name, value in data.items()}
    observed = json.loads((OUT / "beam_envelope_trace_hits.json").read_text(encoding="utf-8"))
    assert observed.keys() == radii.keys()
    envelope_check = {name: {"bound_mm": bound, "observed_max_mm": observed[name]}
                      for name, bound in radii.items()}
    return {
        "envelope_endpoint_checks": envelope_check,
        "air_side": air, "gates": {"optics_z_max_mm_le_minus_15": surfaces_ok,
                                   "fixtures_z_max_mm_le_minus_3": holders_ok, **ray_envelope_gates,
                                   "all_sampled_hits_inside_envelopes": all(observed[name] <= bound
                                                                             for name, bound in radii.items())},
        "beam_to_beam": beam_pairs, "solid_to_solid": solid_pairs, "blank_to_beam": blank_beam,
        "holder_to_beam": holder_beam, "min_axis_pair": min(beam_pairs, key=lambda x: x["axis_distance_mm"]),
        "detector_leg_signed_offset_mm": det_side, "detector_leg_offset_direction": lateral.tolist(),
        "source_working_distance": source_working_distances(p, components, beams, k),
        "scan_range_mm": [-SCAN_TRAVEL_MM, SCAN_TRAVEL_MM],
        "folded_as_to_oap3_mm": float(np.linalg.norm(p["AS"] - p["M_illum"])
                                     + np.linalg.norm(p["M_illum"] - p["OAP3"])),
        "components": {key: {part: ([geometry_dict(piece) for piece in value] if part == "holder"
                                   else geometry_dict(value))
                              for part, value in item.items()} for key, item in components.items()},
        "beams": [{"start_name": a, "end_name": b, "path": path, **geometry_dict(beam)}
                  for (a, b), (path, beam) in beams.items()],
        "method": {
            "distance": "Support-mapped convex clearance with primal/dual bounds (2e-6 mm solver tolerance).",
            "optics": "Parent-axis circular footprint on a real negative-sag paraboloid; physical blank uses a bounded rear extrusion. The support represents its convex hull.",
            "fixtures": "Solid oriented commercial-scale outer cylinders and a separate scanning-stage box. The intended apertures of a fixture are not used as clearance for its nonadjacent beams.",
            "beam": "Continuous conservative outer envelopes of segments serving clear optical apertures or the physical detector face. Endpoint balls bound the whole pupil using diameter and sag or slab thickness. Source radius, OAP1 launch and RF return use separate finite field and NA bounds. The segment between two covered endpoints is contained by convexity. The oversized launch cone used for convergence is a diagnostic.",
            "intended_openings": "A fixture requires a clear opening for its intended optical faces and incidence directions. Obstruction from components away from the intended faces is tested using the full solid fixture envelope.",
            "hit_sampling": "600000 illumination rays per wavelength and 20000 per core at NA 0.015, per arm, at 200, 400, 600 nm and nine scan positions. The mechanical scan sweep and aperture-derived envelopes are continuous.",
            "pair_exclusions": "Shared physical stations at route transitions and the intended outgoing/returning light within a common Michelson or RF leg are allowed.",
        },
    }


if __name__ == "__main__":
    ko, rt = load_geometry()
    positions, pieces = build_components(ko, rt)
    paths = build_beams(positions, rt, ko, pieces)
    result = audit(positions, rt, ko, pieces, paths)
    (OUT / "mechanical_clearance_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["gates"], indent=2))
    for key in ["beam_to_beam", "solid_to_solid", "blank_to_beam", "holder_to_beam"]:
        print(key, result[key][:3])
