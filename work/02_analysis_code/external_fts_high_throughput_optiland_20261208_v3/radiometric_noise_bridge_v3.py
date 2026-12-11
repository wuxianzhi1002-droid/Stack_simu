"""Build the v3 two-port radiometric contract and Stage 1 comparison."""
from __future__ import annotations

from pathlib import Path
import platform
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy

from verify_v3 import CODE, OUT, ROOT, V2, digest, read, write

V2_CODE = CODE.with_name(V2.name)
NOISE_CODE = CODE.with_name("external_fts_noise_budget_20261203_v1")
sys.path[:0] = [str(V2_CODE), str(NOISE_CODE), str(V2 / "runtime/site-packages")]

import optiland
from optiland_primitives import load_c79_indices
from physics_chain import PointModel, compute_jacobian, compute_radiometric_arrays, load_frozen_bundle
from stage1_random_covariance import build_orthonormal_poly_basis, evaluate_detector_scenario

from polarized_paths import PORTS, SCENARIOS, polarization_transfer, solve_paths
from relay_transfer import NA, WAVE, geometry_transfer
from spectral_contract import assemble, field_contract


def summarize(data, old_power):
    wave = data["wavelength_nm"]
    arm = np.trapz(data["port_arm_dc_uW_per_nm"], wave, axis=-1)
    dc = arm.sum(axis=-1)
    envelope = np.trapz(data["port_modulation_2sqrt_uW_per_nm"], wave, axis=-1)
    cross = data["port_interference_cross_uW_per_nm"]
    modulation = np.trapz(np.abs(cross), wave, axis=-1)
    records = []
    for i, na in enumerate(NA):
        for k, scenario in enumerate(SCENARIOS):
            for p, port in enumerate(PORTS):
                power = dc[i, :, k, p]
                by_arm = arm[i, :, k, p]
                row = {
                    "na_sample": float(na), "scenario_id": scenario, "port": port,
                    "observation_plane": "five_core_detector" if p == 0 else "complementary_free_beam",
                    "dc_uW_by_roi_and_arm": by_arm.tolist(),
                    "detector_or_plane_dc_uW_by_roi": power.tolist(),
                    "mean_dc_uW": float(power.mean()),
                    "mean_A_fixed_dc_uW": float(by_arm[:, 0].mean()),
                    "mean_B_scan_dc_uW": float(by_arm[:, 1].mean()),
                    "mean_integrated_2sqrt_envelope_uW": float(envelope[i, :, k, p].mean()),
                    "mean_integrated_modulation_uW": float(modulation[i, :, k, p].mean()),
                    "mean_modulation_over_dc": float(np.mean(modulation[i, :, k, p] / power)),
                    "mean_zpd_signed_ac_uW": float(np.trapz(cross[i, :, k, p].real, wave, axis=-1).mean()),
                }
                if p == 0:
                    row["detector_relative_dc_vs_frozen_old_baseline"] = float(power.mean() / old_power)
                records.append(row)
    return records


def capture_summary(data):
    captures = data["port1_core_capture"]
    midpoint = data["port1_midpoint_fringe_visibility"]
    return {
        "joint_core_capture": {
            "count": int(captures[..., 2].size),
            "fraction_range": [float(captures[..., 2].min()), float(captures[..., 2].max())],
            "max_off_diagonal_count": int(data["port1_core_count_matrix"][..., 2, :][..., ~np.eye(5, dtype=bool)].max()),
            "source": "Joint same-fiber entry of both rays. Exact replay of v2 joint_count_matrix_5x5.",
        },
        "midpoint_capture": {
            "fraction_range": [float(captures[..., 3].min()), float(captures[..., 3].max())],
            "source": "Midpoint of the two rays falls within the core while both rays survive.",
        },
        "midpoint_fringe_visibility": {
            "minimum_200nm_plus_8mm_across_na_roi": float(midpoint[:, 2, 0].min()),
            "source": "Conditional on the midpoint capture criterion, matching v2.",
        },
    }


def noise_comparison(bundle, rad, old_power, records):
    point_model = PointModel(bundle["wave_valid"], bundle["geometry"])
    jacobian = compute_jacobian(point_model, bundle["theta_opt"])
    q_dc = build_orthonormal_poly_basis(bundle["opd_m"][:-1], deg=4)
    configs = [("Old_Baseline_T1", 0.0, old_power)]
    configs.extend((row["scenario_id"], row["na_sample"], row["mean_dc_uW"])
                   for row in records if row["port"] == "Port_1")
    noise_rows = []
    for tag, na, power in configs:
        for mode, dt in (("continuous", 1e-5), ("continuous", 1e-4),
                         ("continuous", 1e-3), ("step", 1e-3)):
            row = evaluate_detector_scenario(rad, bundle, jacobian, q_dc, mode, dt, power / old_power, 24)
            assert np.isfinite(row["ols_1sigma_gap_nm"]) and np.isfinite(row["fisher_1sigma_gap_nm"])
            noise_rows.append(dict(row, workpoint_tag=tag, na_sample=na, port="Port_1",
                                   detector_dc_power_uW=power, method="frozen_stage1_scalar_dc_rescaling"))
        print(f"Stage 1 adjoint-DFT comparison: {tag}, NA={na:.4f}", flush=True)
    return noise_rows


def figures(records, noise_rows, old_power):
    fig_dir = OUT / "figures"
    fig_dir.mkdir(exist_ok=True)
    at_nominal = [r for r in records if r["na_sample"] == 0.0125]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    for j, port in enumerate(PORTS):
        ax = axes[j]
        selected = [row for row in at_nominal if row["port"] == port]
        labels = ["Metal 50:50", "Dielectric 50:50", "Bare silica"]
        a = np.array([r["mean_A_fixed_dc_uW"] for r in selected])
        b = np.array([r["mean_B_scan_dc_uW"] for r in selected])
        ac = [r["mean_integrated_modulation_uW"] for r in selected]
        x = np.arange(len(labels))
        ax.bar(x, a, color="#315c86", width=0.53, label="A fixed DC")
        ax.bar(x, b, bottom=a, color="#89b7d2", width=0.53, label="B scan DC")
        ax.plot(x, ac, "D", color="#932e2b", label="Band-integrated modulation")
        ax.set_xticks(x, labels)
        ax.set_yscale("log")
        lower = 0.5 * min(old_power, *(r["mean_A_fixed_dc_uW"] for r in at_nominal))
        upper = 2.0 * max(r["mean_dc_uW"] for r in at_nominal)
        ax.set_ylim(lower, upper)
        ax.set_ylabel("Mean power per sample ROI (µW)")
        ax.set_title(("Port 1 · Five-core detector", "Port 2 · Complementary free beam")[j])
        ax.grid(axis="y", alpha=0.2)
    axes[0].axhline(old_power, color="#555555", linestyle="--", label="Frozen detector baseline")
    axes[0].legend(fontsize=8, loc="lower left")
    axes[1].legend(fontsize=8)
    fig.suptitle("200–600 nm radiometric budget at NA = 0.0125 and zero nominal OPD")
    fig.savefig(fig_dir / "port_power_waterfall_v3.png", dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 5), layout="constrained")
    for dt, color in ((1e-5, "#b8414a"), (1e-4, "#315c86"), (1e-3, "#247c66")):
        rows = sorted((r for r in noise_rows if r["mode"] == "continuous" and r["dt_int_s"] == dt),
                      key=lambda r: r["detector_dc_power_uW"])
        power = [r["detector_dc_power_uW"] for r in rows]
        ax.loglog(power, [r["ols_1sigma_gap_nm"] for r in rows], "--s", color=color,
                  label=f'{rows[0]["scan_wall_s"]:g} s OLS')
        ax.loglog(power, [r["fisher_1sigma_gap_nm"] for r in rows], "-o", color=color,
                  label=f'{rows[0]["scan_wall_s"]:g} s Fisher')
    ax.set(xlabel="Port 1 mean detector DC power (µW)", ylabel="Cavity-length 1σ (nm)",
           title="Frozen Stage 1 noise model with updated Port 1 DC workpoints")
    ax.grid(which="both", alpha=0.2)
    ax.legend(ncol=2, fontsize=8)
    fig.savefig(fig_dir / "stage1_noise_workpoints_v3.png", dpi=180)
    plt.close(fig)


def main():
    if optiland.__version__ != "0.6.1":
        raise RuntimeError(f"Expected Optiland 0.6.1, received {optiland.__version__}")
    ret = read(V2 / "return_fts_verification.json")
    kohler = read(V2 / "kohler_verification.json")
    pol = polarization_transfer(ret["geometry"])
    indices = load_c79_indices()
    geometry = geometry_transfer(kohler, ret, indices)
    bundle = load_frozen_bundle()
    data, legacy = assemble(bundle, geometry, solve_paths, [indices[w] for w in WAVE], pol)
    print(f"Three-step naked fused silica audit (uW): {legacy}", flush=True)

    rad = compute_radiometric_arrays(bundle, qe_mode="uv_si")
    old = float(np.mean(rad["ref_dc_W_mean"]) * 1e6)
    power_records = summarize(data, old)
    noise_rows = noise_comparison(bundle, rad, old, power_records)
    OUT.mkdir(parents=True, exist_ok=True)
    figures(power_records, noise_rows, old)
    npz = OUT / "spectral_transfer_v3.npz"
    np.savez_compressed(npz, **data)
    csv = OUT / "radiometric_stage2_workpoint_v3.csv"
    pd.DataFrame(noise_rows).to_csv(csv, index=False)
    output = {
        "schema_version": 3,
        "spectral_transfer": {"filename": npz.name, "sha256": digest(npz), **field_contract(data)},
        "stage1_comparison": {
            "filename": csv.name, "sha256": digest(csv),
            "method": "Frozen Stage 1 adjoint DFT and original AC/DC spectral shapes. Each comparison uses v3 Port 1 mean DC to rescale the frozen throughput. Stage 2 should consume the NPZ, not this scalar comparison.",
        },
        "stage2_acquisition": {
            "na_sample": 0.0125, "scan_mode": "continuous", "dt_int_s": 0.0001,
            "scan_wall_s": 20.0, "adc_bits": 24, "detector_port": "Port_1",
            "suggested_scenarios": {
                "main": "Diel_5050", "coated_comparison": "Metal_5050",
                "bare_control": "Uncoated_Control",
            },
        },
        "old_baseline_single_core_dc_uW": old,
        "uncoated_chief_ray_audit_200_600_uW": {
            **legacy, "basis": "NA=0.0125, v2 5 nm quadrature, +8 mm midpoint capture, two RF transmission factors for comparability. Production spectra count four RF interface crossings and use per-arm capture."
        },
        "polarization_transport": pol,
        **capture_summary(data),
        "power_records_at_zero_nominal_opd": power_records,
        "python_environment": {
            "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
            "pandas": pd.__version__, "matplotlib": matplotlib.__version__, "optiland": optiland.__version__,
        },
        "self_checks": {
            "chief_ray_polarization_swap_and_orthogonality": True,
            "legacy_three_step_power_closure": True,
            "v2_all_27_capture_matrices_and_135_midpoint_visibility_replay": True,
            "zero_scan_arm_pair_mean_opd_closure_both_ports": True,
            "passivity_and_complementary_phase_signs": True,
            "modulation_vs_port_dc_bounds": True,
            "stage1_exact_53334_bin_mapping": True,
            "stage1_finite_adjoint_dft_rows": len(noise_rows),
        },
    }
    write(OUT / "radiometric_stage2_workpoint_v3.json", output)
    print(f"Wrote {len(data)} arrays, {len(power_records)} port records, {len(noise_rows)} adjoint-DFT rows")


if __name__ == "__main__":
    main()
