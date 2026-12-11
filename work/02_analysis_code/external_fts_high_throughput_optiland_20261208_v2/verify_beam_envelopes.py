"""Verify the specified finite beam envelopes with Optiland hit coordinates."""
import json
import os
from pathlib import Path

import numpy as np

import kohler_illuminator_optiland as illum
import return_fts_relay_optiland as relay
from mechanical_audit import build_components, load_geometry
from optiland_primitives import load_c79_indices, load_eq99x_spectrum


def bounds_check():
    k, r = load_geometry()
    p, _ = build_components(k, r)
    c79 = load_c79_indices()
    source = load_eq99x_spectrum()
    observed = {}

    def record(name, coordinates, center):
        if len(coordinates):
            offset = float(np.max(np.linalg.norm(coordinates - center, axis=1)))
            observed[name] = max(observed.get(name, 0.0), offset)

    def illum_observe(name, coordinates):
        center = r["p_bs1_hit"] if name == "BS1_rear" else p["BS1" if name == "BS1_front" else name]
        record("illumination/" + name, coordinates, center)

    for wavelength in illum.WAVELENGTHS_NM:
        illum.trace_kohler_case(k, source, c79, wavelength, 0.015, 600_000,
                              seed=20261205, observe=illum_observe)

    def return_observe(name, coordinates):
        center = r["p_bs1_hit"] if name == "BS1" else p[name]
        if name == "M_scan":
            center = center + scan * r["d_col_fts"]
        record("return/" + name, coordinates, center)

    # Hit extrema over both arms, 3 wavelengths, 5 full cores, and 9 scan
    # placements. The solid sweep is continuous and independently audited.
    for wavelength in relay.WAVELENGTHS_NM:
        for scan in np.linspace(-4.0, 4.0, 9):
            for idx, xy in enumerate(relay.ROI_CENTERS_MM):
                bundle = relay.make_roi_disk_bundle(xy, 0.015, wavelength, n_rays=20000, seed=20261204+idx)
                for arm in ("A_fixed", "B_scan"):
                    relay.trace_arm_branch(bundle, r, c79[wavelength], arm, scan, r["d_out5"],
                                           observe=return_observe)

    return observed


if __name__ == "__main__":
    result = bounds_check()
    (illum.OUT_DIR / "beam_envelope_trace_hits.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
