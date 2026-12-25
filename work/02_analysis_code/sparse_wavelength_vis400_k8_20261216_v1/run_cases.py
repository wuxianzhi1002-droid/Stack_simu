"""Generate sealed observations, then solve using only observations and public inputs."""
from __future__ import annotations

import argparse
import io
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

from audit_freeze import OUT, RESULTS, VERSIONS, digest, read, write
from design import CONTROLS, NEW, load_context

import numpy as np

import blind_solver_v4 as frozen
import inversion_8p as algebraic
from common_baseline_v4 import SCALE_8P, atomic_bytes

MC_SEED_BASE = frozen.MC_SEED_BASE
TASK_V4_OUT = RESULTS / VERSIONS[3]
FULL_REGIMES = {
    "A00": "C3_S4_free_closedPZT",
    "A01": "C3_floor001_closedPZT",
    "A11": "C4_S4_prior_closedPZT",
}
DETECT_ONLY = "C1_E1_filt20s"
ABLATIONS = {
    "C2_B1b_T1": (1, 0), "C2_E2_T1": (0, 1), "C2_S3_B1bE2_T1": (1, 1),
}
BUNDLE = RAD = None


def init_worker():
    global BUNDLE, RAD
    BUNDLE, RAD = load_context()


def write_npz(path, **arrays):
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    atomic_bytes(path, buffer.getvalue())


def build_inputs():
    bundle, _ = load_context()
    designs = read(OUT / "m1_design.json")["downstream_wavelengths_nm"]
    nominal = np.asarray(bundle["theta_opt"], dtype=float)
    tasks, truth, priors = {}, {}, {}

    def add(stage, cfg, case, mode, theta, delta_t, seed, settings, variants, prior=None):
        key = f"{stage}__{cfg}__{mode}__{case:02d}"
        tasks[key] = {
            "stage": stage, "config": cfg, "case_id": case, "mode": mode, "seed": seed,
            "wave_nm": designs[cfg], "settings": settings, "variants": variants,
            "source": "specialty" if cfg in NEW else "matched_local_supplement",
        }
        truth[key] = {"theta": list(theta), "delta_T_K": delta_t}
        if prior is not None:
            priors[key] = list(prior)

    for cfg, dz in zip(NEW, (-3.25, 2.40)):
        param = np.r_[nominal, dz]
        args = dict(t_total_s=20.0, zero_noise=True, include_rf_top=False, linewidth_fwhm_nm=0.05)
        add("M2", cfg, 0, "algebraic_closure", param, 0.0, 0, args, {"A00": "closure"})
        add("M2", cfg, 0, "integrated_no_RF", param, 0.0, 0, args, {"A00": "integrated_no_RF"})
        rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 8888]))
        for seed in range(5):
            d_t = float(rng.uniform(-0.5, 0.5))
            dz_arm = float(rng.uniform(-5.0, 5.0))
            for dl in (0.05, 0.10):
                args_c0 = dict(t_total_s=1.0, zero_noise=True, linewidth_fwhm_nm=dl)
                mode = f"C0_zero_coupled_{dl:.2f}nm"
                add("M2", cfg, seed, mode, np.r_[nominal, dz_arm], d_t, seed, args_c0, {"A00": mode})

    for cfg in (*NEW, *CONTROLS):
        for seed in range(20):
            env_rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 7777, seed]))
            dz_arm, d_t = float(env_rng.uniform(-5.0, 5.0)), float(env_rng.uniform(-0.5, 0.5))
            param = np.r_[nominal, dz_arm]
            filt = dict(t_total_s=20.0, budget_mode="filtered_eq99x", eta_mono=0.30)
            add("M3", cfg, seed, DETECT_ONLY, param, d_t, seed, filt, {"A00": DETECT_ONLY})
            for mode, (b1b, e2) in ABLATIONS.items():
                opts = dict(b1b_tier=b1b, e2_tier=e2, t_total_s=1.0, enable_shot_read_noise=False)
                add("M3", cfg, seed, mode, param, d_t, seed, opts, {"A00": mode})
            opts = dict(filt, b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1,
                        pzt_scale_err=0.002, pzt_jitter_nm=0.2, lamp_fluct_rms=0.0015, use_monitor=True)
            prior_rng = np.random.default_rng(np.random.SeedSequence([MC_SEED_BASE, 9999, seed]))
            prior = nominal[3:7] + prior_rng.normal(0, 0.5, 4)
            add("M3", cfg, seed, "full", param, d_t, seed, opts, FULL_REGIMES, prior)

    original = TASK_V4_OUT / "blind_truth_table.json"
    seal = read(original.with_name("blind_truth_sealed_hashes.json"))
    if digest(original) != seal["blind_truth_table_sha256"]:
        raise RuntimeError("Frozen v4 truth digest mismatch")
    mid = [case for case in read(original)["cases"] if case["regime_band"] == "mid_100um"]
    if [case["case_id"] for case in mid] != list(range(10, 20)):
        raise RuntimeError("Unexpected v4 mid_100um IDs")
    for cfg in NEW:
        for case in mid:
            i = case["case_id"]
            opts = dict(t_total_s=1.0, b1b_tier=1, e2_tier=1, b3_tier=1, d1_tier=1, b2_tier=1,
                        pzt_scale_err=0.002, pzt_jitter_nm=0.2, lamp_fluct_rms=0.0015, use_monitor=True)
            add("M4", cfg, i, "mid_100um", case["theta_true"], case["delta_T_K"], 1000 + i, opts,
                {reg: reg for reg in ("A00", "A01", "A11")}, case["prior_unbiased_nm"])

    write(OUT / "case_plan.json", tasks)
    write(OUT / "score_truth.json", truth)
    write(OUT / "prior_centers.json", priors)
    write(OUT / "frozen_mid_truth.json", {"source_sha256": digest(original), "cases": mid})
    return tasks, truth


def paths(key):
    return OUT / "observations" / f"{key}.npz", OUT / "solutions" / f"{key}.json"


def acquire(key, task, score_truth):
    obs_path, _ = paths(key)
    settings = {
        "pzt_mode": "per_channel_4step", "pzt_scale_err": 0.0, "pzt_jitter_nm": 0.0,
        "lamp_fluct_rms": 0.0, "use_monitor": False,
        "b1b_tier": 0, "e2_tier": 0, "b3_tier": 0, "d1_tier": 0, "b2_tier": 0,
        "linewidth_fwhm_nm": 0.05, "r_top_mode": "diel_ar_0p5pct",
        "use_spectral_integral": True, "include_rf_top": True,
    }
    settings.update(task["settings"])
    wave = np.asarray(task["wave_nm"])
    theta = np.asarray(score_truth["theta"])
    raw_demod = {}
    demodulate = frozen.demodulate_mstep_gls

    def capture_frames(frames, opd, w, z_ref):
        raw_demod.update(frames_after_monitor_e=frames.copy(), z_ref_e=z_ref.copy())
        return demodulate(frames, opd, w, z_ref)

    if task["mode"] == "algebraic_closure":
        # Same distinct algebraic check as v2 M2. Every coupled case uses the integral.
        settings["use_spectral_integral"] = False
        detect = algebraic.detector_circuit_params
        captured_circuit = {}

        def capture_circuit(*args, **kwargs):
            circuit = detect(*args, **kwargs)
            captured_circuit.update(circuit)
            return circuit

        v2_demodulate = algebraic.demodulate_mstep_gls
        algebraic.demodulate_mstep_gls = capture_frames
        algebraic.detector_circuit_params = capture_circuit
        try:
            acq = algebraic.simulate_pzt_acquisition_8p(
                wave, theta, BUNDLE["geometry"], RAD, seed=task["seed"],
                delta_T_K=score_truth["delta_T_K"], **settings,
            )
        finally:
            algebraic.demodulate_mstep_gls = v2_demodulate
            algebraic.detector_circuit_params = detect
        acq["circuit"] = captured_circuit
        acq["opd_true_nm"] = acq["opd_nom_nm"]
        raw_demod["algebraic_demod_max_abs_error"] = np.max(np.abs(acq["r_hat"] - acq["rc_true_clean_8p"]))
    else:
        frozen.demodulate_mstep_gls = capture_frames
        try:
            acq = frozen.simulate_pzt_acquisition_v4(
                wave, theta, BUNDLE["geometry"], RAD, seed=task["seed"],
                delta_T_K=score_truth["delta_T_K"], **settings,
            )
        finally:
            frozen.demodulate_mstep_gls = demodulate
    circ = acq["circuit"]
    write_npz(
        obs_path, wave_nm=wave, r_hat=acq["r_hat"], sigma_r=acq["sigma_r"],
        saturation_count=acq["saturation_count"], dt_step_s=acq["dt_step_s"],
        opd_nom_nm=acq["opd_nom_nm"], opd_true_nm=acq["opd_true_nm"],
        rf_ohm=circ["rf_ohm"], sigma_tia_e=circ["sigma_tia_e"], e_well=circ["e_well"],
        **raw_demod,
    )
    return digest(obs_path)


def fit_one(key, task, priors, expected_hash):
    obs_path, fit_path = paths(key)
    if digest(obs_path) != expected_hash:
        raise RuntimeError(f"Observation hash mismatch: {key}")
    try:
        with np.load(obs_path, allow_pickle=False) as obs:
            wave, r_hat, sigma_r = (obs[name] for name in ("wave_nm", "r_hat", "sigma_r"))
        trace = []
        least_squares = frozen.least_squares
        differential_evolution = frozen.differential_evolution
        de_trace = {}

        def capture_ls(fun, x0, *args, **kwargs):
            sol = least_squares(fun, x0, *args, **kwargs)
            trace.append({
                "objective": fun.__name__, "start": (x0 * SCALE_8P).tolist(),
                "end": (sol.x * SCALE_8P).tolist(), "cost": float(sol.cost),
                "success": bool(sol.success), "status": int(sol.status),
                "nfev": sol.nfev, "njev": sol.njev, "message": str(sol.message),
            })
            return sol

        def capture_de(fun, bounds, *args, **kwargs):
            sol = differential_evolution(fun, bounds, *args, **kwargs)
            de_trace.update(
                seed=kwargs["seed"], initial_population=(kwargs["init"] * SCALE_8P).tolist(),
                final_population=(sol.population * SCALE_8P).tolist(),
                final_energies=sol.population_energies.tolist(), iterations=int(sol.nit),
                nfev=int(sol.nfev), success=bool(sol.success), message=str(sol.message),
            )
            return sol

        frozen.least_squares = capture_ls
        frozen.differential_evolution = capture_de
        try:
            fit = frozen.solve_blind_sparse_8p_v4(
                wave, r_hat, sigma_r, BUNDLE["geometry"],
                gap_bounds_um=(90.0, 110.0), dz_bounds_um=(-10.0, 10.0),
                linewidth_fwhm_nm=task["settings"].get("linewidth_fwhm_nm", 0.05),
                film_prior_unbiased_nm=None if priors is None else np.asarray(priors),
                run_a01="A01" in task["variants"], run_a11="A11" in task["variants"],
                run_a10=False, run_a11_biased=False,
            )
        finally:
            frozen.least_squares = least_squares
            frozen.differential_evolution = differential_evolution
    except Exception as exc:
        write(fit_path, {"exception": repr(exc), "observation_sha256": expected_hash})
        raise
    write(fit_path, {"observation_sha256": expected_hash, "fit": fit, "least_squares": trace, "de": de_trace})
    return fit["seconds"], all(fit[f"{reg}_success"] for reg in task["variants"])


def generate():
    tasks, truth = build_inputs()
    init_worker()
    seals = {}
    for key, task in tasks.items():
        seals[key] = acquire(key, task, truth[key])
    write(OUT / "observation_seal.json", {
        "before_solve": True,
        "truth_sha256": digest(OUT / "score_truth.json"),
        "prior_centers_sha256": digest(OUT / "prior_centers.json"),
        "plan_sha256": digest(OUT / "case_plan.json"),
        "observations": seals,
    })
    print(f"Generated and sealed {len(seals)} cases", flush=True)


def solve(workers, stage, limit):
    tasks = read(OUT / "case_plan.json")
    seal = read(OUT / "observation_seal.json")
    if digest(OUT / "case_plan.json") != seal["plan_sha256"]:
        raise RuntimeError("Case plan changed after seal")
    if digest(OUT / "prior_centers.json") != seal["prior_centers_sha256"]:
        raise RuntimeError("Prior inputs changed after seal")
    priors = read(OUT / "prior_centers.json")
    selected = [
        (key, task) for key, task in tasks.items()
        if (stage == "all" or task["stage"] == stage)
        and (not paths(key)[1].exists() or "fit" not in read(paths(key)[1]))
    ]
    if limit is not None:
        selected = selected[:limit]
    if not selected:
        print("All requested solutions already present", flush=True)
        return
    start = time.monotonic()
    # Frozen v4 solver is CPU-only. Limit processes and BLAS threads on the shared host.
    with ProcessPoolExecutor(max_workers=workers, initializer=init_worker) as pool:
        runs = {
            pool.submit(fit_one, key, task, priors.get(key), seal["observations"][key]): key
            for key, task in selected
        }
        failures = []
        for n, future in enumerate(as_completed(runs), 1):
            key = runs[future]
            try:
                secs, converged = future.result()
                print(f"{n}/{len(runs)} {key} {secs:.2f}s converged={converged}", flush=True)
            except Exception as exc:
                failures.append(key)
                print(f"{n}/{len(runs)} {key} EXCEPTION {exc!r}", flush=True)
    print(f"Elapsed {time.monotonic() - start:.2f}s; exceptions={failures}", flush=True)
    if failures:
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=["generate", "solve"])
    parser.add_argument("--workers", type=int, default=3, choices=[1, 2, 3, 4])
    parser.add_argument("--stage", choices=["all", "M2", "M3", "M4"], default="all")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if not (OUT / "frozen_input_hashes.json").is_file():
        raise RuntimeError("Take frozen input snapshot first")
    if args.phase == "generate":
        if (OUT / "observation_seal.json").exists():
            raise FileExistsError("Observation inputs already sealed")
        generate()
    else:
        solve(args.workers, args.stage, args.limit)


if __name__ == "__main__":
    main()

