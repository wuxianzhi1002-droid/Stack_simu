"""Audit stored pilot visibility in each channel without running optical propagation."""
import argparse
import json
from pathlib import Path

import numpy as np

def visibility(arm_a, arm_b, cross):
    power = arm_a[None, :] + arm_b
    if not (np.isfinite(power).all() and np.isfinite(cross).all() and np.all(power > 0)):
        raise ValueError("Invalid visibility inputs")
    signal = 2 * np.abs(cross) / power
    if np.any(signal > 1.000001):
        raise ValueError("Visibility exceeds the two-beam bound")
    return signal

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    out = args.root / "output"
    audit = json.loads((out / "pilot_polarizations.json").read_text())
    if audit["count"] != 18:
        raise ValueError("Expected 18 pilot polarizations")
    result = []
    for row in audit["rows"]:
        wavelength = row["wavelength_nm"]
        tag = f"{wavelength:09.3f}".replace(".", "p")
        checkpoint = out / "gpu_fullband_01" / f"wave_{tag}" / row["mode"] / f"pol{row['pol']}.npz"
        with np.load(checkpoint) as z:
            v = np.exp(1j * np.arange(13) * float(z["phi"]))
            project = lambda g: np.einsum("i,...ij,j->...", v, g, v.conj())
            sample = visibility(project(z["gram_a"]).real, project(z["gram_b"]).real,
                                project(z["gram_cross_slow"]))
            ref = visibility(z["reference_arm_a"], z["reference_arm_b"],
                             z["reference_cross_slow"])
            i0 = int(np.argmin(np.abs(z["slow_opd_m"])))
            result.append({**row, "sample_min_per_roi": sample.min(axis=0).tolist(),
                           "sample_zpd_per_roi": sample[i0].tolist(),
                           "reference_min_per_roi": ref.min(axis=0).tolist(),
                           "reference_zpd_per_roi": ref[i0].tolist()})
    summary = {"rows": result,
               "sample_absolute_min": float(min(min(r["sample_min_per_roi"]) for r in result)),
               "sample_zpd_min": float(min(min(r["sample_zpd_per_roi"]) for r in result)),
               "scope": "Mono-wavelength per-mode pilot visibility evaluated at stored slow OPD nodes."}
    with (out / "pilot_modulation.json").open("x", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}))

if __name__ == "__main__":
    main()
