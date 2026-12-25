"""Module M1/M3 Wavelength Design (6-recipe Minimax Robust E-opt), Dichroic Combiner Efficiency,
and L2 Numerical Consistency Gates (2x quadrature refinement + zero-noise same-model blind closure)."""
from __future__ import annotations

import itertools
import sys
import time
from concurrent.futures import ProcessPoolExecutor

sys.dont_write_bytecode = True

import numpy as np

from common_unified import (
    OUT_DIR,
    RECIPES_4,
    RECIPES_5,
    IntegratedCavityGH,
    UnifiedCavityModel,
    atomic_json,
    cb4,
    detector_params_unified,
    pb,
    simulate_acquisition_unified,
    snapshot_frozen_inputs,
    solve_blind_unified,
    stack_meta,
    verify_model_consistency,
    write_csv,
)

# Commercial CW laser candidate pools (nm)
C1_POOL = np.array([375, 405, 445, 450, 488, 515, 520, 633, 638, 660, 685, 785, 808, 830, 850, 905], dtype=float)
C2_POOL = np.array([266, 355, 375, 405, 450, 488, 520, 532, 594, 638, 785, 830, 850], dtype=float)


def zoned_linewidth(wave_nm: np.ndarray, uv_fwhm: float = 0.05, vis_fwhm: float = 0.20, split_nm: float = 400.0) -> np.ndarray:
    w = np.asarray(wave_nm, dtype=float)
    return np.where(w < split_nm, uv_fwhm, vis_fwhm)


def _jacobian_gh_single_recipe(args: tuple) -> dict:
    wave_nm, theta, stack, material, dl_arr, gh_order = args
    meta = stack_meta(stack)
    scale, unit = meta["scale"], meta["unit"]
    n_p = meta["n_params"]
    geom = pb.geometry()
    ig = IntegratedCavityGH(wave_nm, geom, stack=stack, material=material, linewidth_fwhm_nm=dl_arr, order=gh_order)

    def eval_vec(p):
        z = ig.evaluate_complex(p)  # (5, W)
        return np.concatenate((z.real.T, z.imag.T), axis=-1)  # (W, 10)

    diffs = []
    for step in (1e-4, 0.5e-4):
        shifts = np.diag(scale * step)
        j = np.stack([(eval_vec(theta + d) - eval_vec(theta - d)) / (2.0 * step) for d in shifts], axis=-1)
        diffs.append(j)
    j1, j2 = diffs
    norms = np.linalg.norm(j1.reshape(-1, n_p), axis=0)
    max_rel = float(np.max(np.linalg.norm((j1 - j2).reshape(-1, n_p), axis=0) / np.maximum(norms, 1e-30)))
    if max_rel > 1e-5:
        raise ValueError(f"Jacobian step-halving check failed: {max_rel:.3e}")

    # Noise variance at K=10 (dt = 1/(4*10)) under equal_total_power with matched detector & linewidth
    w = np.asarray(wave_nm, float)
    rad = pb.radiometry()
    pa, pb_w, cross = rad.channel_powers_W(w, budget_mode="equal_total_power", filter_bw_nm=0.05)
    resp, dark, rsh, cj = detector_params_unified(w, material, broad=True)
    m_dc = UnifiedCavityModel(w, geom, stack=stack, material=material)
    dc = resp[None, :] * (pa * m_dc.evaluate_dc(theta) + pb_w)
    ac = resp[None, :] * np.abs(cross * ig.evaluate_complex(theta))
    peak = 1.15 * np.max(dc + ac, axis=0)
    dt = 1.0 / 40.0
    tia = {}
    for c_val, d_val, r_val in sorted(set(zip(cj, dark, rsh))):
        mask = (cj == c_val) & (dark == d_val) & (rsh == r_val)
        ci = cb4.detector_circuit_params("step", dt, 1.0, 24, float(peak[mask].max()), i_dark_A=float(d_val), c_j_F=float(c_val))
        shunt_e = np.sqrt(4.0 * pb.base.K_B * 298.15 / r_val * ci["b_eff_hz"]) * dt / cb4.Q_E if np.isfinite(r_val) else 0.0
        ci["sigma_tia_e"] = float(np.hypot(ci["sigma_tia_e"], shunt_e))
        tia[(c_val, d_val, r_val)] = ci
    var_e = np.maximum(dc, 0.0) * dt / cb4.Q_E + dark[None, :] * dt / cb4.Q_E
    var_e += np.array([tia[(c, d, r)]["sigma_tia_e"] ** 2 + tia[(c, d, r)]["sigma_adc_quant_e"] ** 2 for c, d, r in zip(cj, dark, rsh)])[None, :]
    cross_e = np.abs(cross) * resp[None, :] * dt / cb4.Q_E
    var_r = 0.5 * var_e / np.maximum(cross_e ** 2, 1e-60)
    var_obs = np.concatenate((var_r.T, var_r.T), axis=-1)  # (W, 10)

    j_phys = j2 / (scale * unit)
    whitened = j_phys / np.sqrt(var_obs)[..., None]  # (W, 10, n_p)
    fisher = np.einsum("wmi,wmj->wij", whitened, whitened)  # (W, n_p, n_p)
    return {
        "fisher": fisher,
        "j_scaled": j2,
        "whitened": whitened,
        "max_rel_diff": max_rel,
    }


def compute_6recipe_fishers(
    grid: np.ndarray,
    *,
    stack: str,
    material: str,
    dl_arr: np.ndarray,
    gh_order: int = 16,
    workers: int = 6,
) -> tuple[np.ndarray, list[dict]]:
    recipes = RECIPES_4 if stack == "four" else RECIPES_5
    meta = stack_meta(stack)
    base_nom = meta["nominal"]
    tasks = []
    for rec in recipes:
        th = base_nom.copy()
        th[3:-1] = rec
        tasks.append((grid, th, stack, material, dl_arr, gh_order))
    if workers > 1 and len(grid) > 30:
        with ProcessPoolExecutor(max_workers=min(workers, len(tasks))) as pool:
            results = list(pool.map(_jacobian_gh_single_recipe, tasks))
    else:
        results = [_jacobian_gh_single_recipe(t) for t in tasks]
    f_stack = np.stack([r["fisher"] for r in results], axis=0)  # (6, W, n_p, n_p)
    return f_stack, results


def select_minimax_e_robust(
    fisher_batch: np.ndarray,
    grid: np.ndarray,
    k_target: int,
    tol_vec: np.ndarray,
    *,
    min_spacing_nm: float = 0.0,
) -> list[int]:
    """6-recipe Minimax robust E-optimal selection (A2_worst_E): greedy + up to 3 rounds of 1-swap,
    maximizing min_{r=1..6} lambda_min(M_r(S) + 1e-12 I), with optional pairwise spacing constraint."""
    n_p = fisher_batch.shape[-1]
    batch = fisher_batch * (tol_vec[:, None] * tol_vec[None, :])[None, None, :, :]
    reg = 1e-12 * np.eye(n_p)
    current = np.zeros_like(batch[:, 0])
    n_w = batch.shape[1]
    chosen: list[int] = []

    def score(m):
        return np.linalg.eigvalsh(m + reg)[..., 0].min(axis=0)

    def valid_remaining(exclude_list: list[int]) -> np.ndarray:
        rem = []
        for idx in range(n_w):
            if idx in exclude_list:
                continue
            if min_spacing_nm > 0.0 and any(abs(grid[idx] - grid[c]) < min_spacing_nm - 1e-9 for c in exclude_list):
                continue
            rem.append(idx)
        return np.array(rem, dtype=int)

    for _ in range(k_target):
        rem = valid_remaining(chosen)
        if len(rem) == 0:
            raise RuntimeError(f"Cannot satisfy min_spacing_nm={min_spacing_nm} for K={k_target}")
        vals = score(current[:, None] + batch[:, rem])
        best = int(rem[int(np.argmax(vals))])
        chosen.append(best)
        current = current + batch[:, best]

    for _ in range(3):
        improved = False
        cur_val = float(score(current))
        for pos in range(k_target):
            old = chosen[pos]
            others = [chosen[j] for j in range(k_target) if j != pos]
            rem = valid_remaining(others)
            if len(rem) == 0:
                continue
            stripped = current - batch[:, old]
            vals = score(stripped[:, None] + batch[:, rem])
            best_pos = int(np.argmax(vals))
            if float(vals[best_pos]) > cur_val + 1e-11:
                new_idx = int(rem[best_pos])
                chosen[pos] = new_idx
                current = stripped + batch[:, new_idx]
                cur_val = float(vals[best_pos])
                improved = True
        if not improved:
            break
    return sorted(chosen)


def exhaustive_minimax_e_check(
    fisher_batch: np.ndarray,
    grid: np.ndarray,
    k_target: int,
    tol_vec: np.ndarray,
    min_spacing_nm: float,
) -> dict:
    """Exact global optimum check for small discrete commercial laser libraries (C1/C2)."""
    n_p = fisher_batch.shape[-1]
    batch = fisher_batch * (tol_vec[:, None] * tol_vec[None, :])[None, None, :, :]
    reg = 1e-12 * np.eye(n_p)
    best_val = -1.0
    best_sub = None
    n_valid = 0
    for comb in itertools.combinations(range(len(grid)), k_target):
        w = grid[list(comb)]
        if np.min(np.diff(w)) < min_spacing_nm - 1e-9:
            continue
        n_valid += 1
        m = batch[:, list(comb)].sum(axis=1) + reg[None, :, :]
        val = float(np.linalg.eigvalsh(m)[:, 0].min())
        if val > best_val:
            best_val = val
            best_sub = list(comb)
    return {
        "n_valid_subsets": n_valid,
        "global_opt_indices": best_sub,
        "global_opt_wave_nm": grid[best_sub].tolist() if best_sub is not None else None,
        "global_opt_worst_eig": best_val,
    }


def evaluate_subset_6recipes(
    wave_nm: np.ndarray,
    *,
    stack: str,
    material: str,
    dl_arr: np.ndarray,
    gh_order: int = 20,
) -> dict:
    """Evaluate exact K-channel scaled condition number, worst-recipe min Fisher eigenvalue, and CRLB across 6 recipes."""
    meta = stack_meta(stack)
    tol = meta["tol"]
    n_p = meta["n_params"]
    recipes = RECIPES_4 if stack == "four" else RECIPES_5
    base_nom = meta["nominal"]
    w = np.asarray(wave_nm, float)
    dl_vec = np.broadcast_to(np.asarray(dl_arr, float), w.shape)
    dt = 1.0 / (4.0 * len(w))
    geom = pb.geometry()
    rad = pb.radiometry()
    pa, pb_w, cross = rad.channel_powers_W(w, budget_mode="equal_total_power", filter_bw_nm=0.05)
    resp, dark, rsh, cj = detector_params_unified(w, material, broad=True)
    ig = IntegratedCavityGH(w, geom, stack=stack, material=material, linewidth_fwhm_nm=dl_vec, order=gh_order)
    m_dc = UnifiedCavityModel(w, geom, stack=stack, material=material)

    per_recipe = []
    for r_idx, rec in enumerate(recipes, 1):
        th = base_nom.copy()
        th[3:-1] = rec
        # Exact central difference Jacobian
        shifts = np.diag(meta["scale"] * 0.5e-4)
        def ev(p):
            z = ig.evaluate_complex(p)
            return np.concatenate((z.real.T, z.imag.T), axis=-1)
        j_s = np.stack([(ev(th + d) - ev(th - d)) / 1e-4 for d in shifts], axis=-1)
        s_vals = np.linalg.svd(j_s.reshape(-1, n_p), compute_uv=False)
        kappa = float(s_vals[0] / s_vals[-1])

        dc = resp[None, :] * (pa * m_dc.evaluate_dc(th) + pb_w)
        ac = resp[None, :] * np.abs(cross * ig.evaluate_complex(th))
        peak = 1.15 * np.max(dc + ac, axis=0)
        tia = {}
        for c_val, d_val, r_val in sorted(set(zip(cj, dark, rsh))):
            mask = (cj == c_val) & (dark == d_val) & (rsh == r_val)
            ci = cb4.detector_circuit_params("step", dt, 1.0, 24, float(peak[mask].max()), i_dark_A=float(d_val), c_j_F=float(c_val))
            shunt_e = np.sqrt(4.0 * pb.base.K_B * 298.15 / r_val * ci["b_eff_hz"]) * dt / cb4.Q_E if np.isfinite(r_val) else 0.0
            ci["sigma_tia_e"] = float(np.hypot(ci["sigma_tia_e"], shunt_e))
            tia[(c_val, d_val, r_val)] = ci
        var_e = np.maximum(dc, 0.0) * dt / cb4.Q_E + dark[None, :] * dt / cb4.Q_E
        var_e += np.array([tia[(c, d, r)]["sigma_tia_e"] ** 2 + tia[(c, d, r)]["sigma_adc_quant_e"] ** 2 for c, d, r in zip(cj, dark, rsh)])[None, :]
        cross_e = np.abs(cross) * resp[None, :] * dt / cb4.Q_E
        var_r = 0.5 * var_e / np.maximum(cross_e ** 2, 1e-60)
        var_obs = np.concatenate((var_r.T, var_r.T), axis=-1)

        j_phys = j_s / (meta["scale"] * meta["unit"])
        wj = (j_phys / np.sqrt(var_obs)[..., None]).reshape(-1, n_p)
        _, sv_f, vh = np.linalg.svd(wj * tol, full_matrices=False)
        min_eig = float(sv_f[-1] ** 2)
        logdet = float(2.0 * np.sum(np.log(np.maximum(sv_f, 1e-300))))
        transform = (vh.T / np.maximum(sv_f, 1e-300)) * tol[:, None]
        cov = transform @ transform.T
        crlb = np.sqrt(np.diag(cov))
        per_recipe.append(
            {
                "recipe": r_idx,
                "film_nm": rec.tolist(),
                "kappa_scaled": kappa,
                "tol_fisher_min_eig": min_eig,
                "tol_fisher_logdet": logdet,
                "crlb_gap_nm": float(crlb[0]),
                "crlb_max_film_nm": float(np.max(crlb[3:-1])),
                "crlb_1sigma": crlb.tolist(),
            }
        )

    return {
        "wavelengths_nm": w.tolist(),
        "linewidth_fwhm_nm": dl_vec.tolist(),
        "K": int(len(w)),
        "min_spacing_nm": float(np.min(np.diff(np.sort(w)))),
        "nominal_kappa_scaled": per_recipe[0]["kappa_scaled"],
        "worst_kappa_scaled": float(max(r["kappa_scaled"] for r in per_recipe)),
        "nominal_min_eig": per_recipe[0]["tol_fisher_min_eig"],
        "worst_min_eig": float(min(r["tol_fisher_min_eig"] for r in per_recipe)),
        "worst_crlb_gap_nm": float(max(r["crlb_gap_nm"] for r in per_recipe)),
        "worst_crlb_max_film_nm": float(max(r["crlb_max_film_nm"] for r in per_recipe)),
        "per_recipe": per_recipe,
    }


def model_dichroic_cascade_spec(
    wls_nm: np.ndarray,
    *,
    edge_rel_pct: float = 2.0,
    t_pass: float = 0.97,
    r_refl: float = 0.99,
) -> dict:
    """Cascaded dichroic mirror combiner efficiency per task specification:
    2% 10%-90% transition edge width, passband T_pass = 97%, reflection R_refl = 99%.
    Evaluate both short-to-long (longpass) and long-to-short (shortpass) cascade ordering."""
    w = np.sort(np.asarray(wls_nm, dtype=float))
    n_k = len(w)
    cutoffs = 0.5 * (w[:-1] + w[1:])

    def eval_order(direction: str) -> np.ndarray:
        eff = np.ones(n_k, dtype=float)
        for m, lam_c in enumerate(cutoffs):
            edge_nm = (edge_rel_pct / 100.0) * lam_c
            s = edge_nm / 4.394449  # ln(9) * 2 = 4.394449 for 10%-90%
            if direction == "shortpass":
                # Stage m transmits shorter w[:m+1], reflects longer w[m+1]
                eff[: m + 1] *= t_pass / (1.0 + np.exp((w[: m + 1] - lam_c) / s))
                eff[m + 1] *= r_refl / (1.0 + np.exp((lam_c - w[m + 1]) / s))
            else:
                # Stage m reflects shorter w[m], transmits longer w[m+1:]
                eff[m] *= r_refl / (1.0 + np.exp((w[m] - lam_c) / s))
                eff[m + 1 :] *= t_pass / (1.0 + np.exp((lam_c - w[m + 1 :]) / s))
        return eff

    eff_sp = eval_order("shortpass")
    eff_lp = eval_order("longpass")
    # Pick ordering with higher minimum efficiency (typically longpass puts shortest UV at fewest passes)
    best_dir = "longpass" if float(np.min(eff_lp)) >= float(np.min(eff_sp)) else "shortpass"
    eff = eff_lp if best_dir == "longpass" else eff_sp
    return {
        "edge_rel_pct": edge_rel_pct,
        "t_pass": t_pass,
        "r_refl": r_refl,
        "cascade_direction": best_dir,
        "min_spacing_nm": float(np.min(np.diff(w))),
        "per_channel_efficiency": eff.tolist(),
        "min_efficiency": float(np.min(eff)),
        "mean_efficiency": float(np.mean(eff)),
        "max_efficiency": float(np.max(eff)),
        "shortpass_min_eff": float(np.min(eff_sp)),
        "shortpass_mean_eff": float(np.mean(eff_sp)),
        "longpass_min_eff": float(np.min(eff_lp)),
        "longpass_mean_eff": float(np.mean(eff_lp)),
    }


def run_l2_gates(designs: dict) -> dict:
    """Execute L2 Gate G1 (2x quadrature grid refinement + RF Etalon visibility)
    and Gate G2 (no-RF-window zero-noise same-model full blind closure)."""
    print("Running L2 Gate G1: 2x quadrature grid refinement & RF Etalon visibility...", flush=True)
    gate1_rows = []
    vis_rows = []

    test_configs = [
        ("Opt250_0p05nm", "four", "II", designs["Opt250_0p05nm"]["wavelengths_nm"], designs["Opt250_0p05nm"]["linewidth_fwhm_nm"]),
        ("VisNIR_400_900_0p20nm", "four", "II", designs["VisNIR_400_900_0p20nm"]["wavelengths_nm"], designs["VisNIR_400_900_0p20nm"]["linewidth_fwhm_nm"]),
        ("VisNIR_400_900_0p05nm", "four", "II", designs["VisNIR_400_900_0p05nm"]["wavelengths_nm"], designs["VisNIR_400_900_0p05nm"]["linewidth_fwhm_nm"]),
        ("PureNIR_700_1650_0p50nm", "four", "II", designs["PureNIR_700_1650_0p50nm"]["wavelengths_nm"], designs["PureNIR_700_1650_0p50nm"]["linewidth_fwhm_nm"]),
        ("PureNIR_700_1650_0p05nm", "four", "II", designs["PureNIR_700_1650_0p05nm"]["wavelengths_nm"], designs["PureNIR_700_1650_0p05nm"]["linewidth_fwhm_nm"]),
        ("BARC_Opt250_0p05nm", "five", "II", designs["BARC_Opt250_0p05nm"]["wavelengths_nm"], designs["BARC_Opt250_0p05nm"]["linewidth_fwhm_nm"]),
        ("BARC_VisNIR_400_900_0p20nm", "five", "II", designs["BARC_VisNIR_400_900_0p20nm"]["wavelengths_nm"], designs["BARC_VisNIR_400_900_0p20nm"]["linewidth_fwhm_nm"]),
        ("C1_K10", "four", "II", designs["C1_K10"]["wavelengths_nm"], designs["C1_K10"]["linewidth_fwhm_nm"]),
        ("C1_K8", "four", "II", designs["C1_K8"]["wavelengths_nm"], designs["C1_K8"]["linewidth_fwhm_nm"]),
        ("C2_K10_zoned", "four", "II", designs["C2_K10_zoned"]["wavelengths_nm"], designs["C2_K10_zoned"]["linewidth_fwhm_nm"]),
        ("C2_K10_0p05nm", "four", "II", designs["C2_K10_0p05nm"]["wavelengths_nm"], designs["C2_K10_0p05nm"]["linewidth_fwhm_nm"]),
    ]

    th4_test = np.array([102.3, 0.008, -0.006, 36.0, 11.5, 44.0, 37.5, 2.5], dtype=float)
    th5_test = np.array([102.3, 0.008, -0.006, 33.0, 48.0, 11.0, 42.0, 38.0, 2.5], dtype=float)

    for cname, stack, mat, w_list, dl_list in test_configs:
        w = np.asarray(w_list, float)
        dl = np.asarray(dl_list, float)
        th = th4_test if stack == "four" else th5_test
        a1 = simulate_acquisition_unified(w, th, stack=stack, material=mat, linewidth_fwhm_nm=dl, zero_noise=True, include_rf_top=True, grid_refine=1)
        a2 = simulate_acquisition_unified(w, th, stack=stack, material=mat, linewidth_fwhm_nm=dl, zero_noise=True, include_rf_top=True, grid_refine=2)
        a_norf = simulate_acquisition_unified(w, th, stack=stack, material=mat, linewidth_fwhm_nm=dl, zero_noise=True, include_rf_top=False, grid_refine=1)
        ig = IntegratedCavityGH(w, pb.geometry(), stack=stack, material=mat, linewidth_fwhm_nm=dl, order=20)
        r_gh = ig.evaluate_complex(th)

        diff_1x_2x = float(np.max(np.abs(a1["r_hat"] - a2["r_hat"])))
        diff_gh_norf = float(np.max(np.abs(r_gh - a_norf["r_hat"])))
        etalon_leak = float(np.max(np.abs(a1["r_hat"] - a_norf["r_hat"])))
        assert diff_1x_2x < 1e-6, f"Gate G1 2x refine failed on {cname}: {diff_1x_2x}"
        assert diff_gh_norf < 1e-9, f"GH-20 vs trapz no-RF mismatch on {cname}: {diff_gh_norf}"

        # Analytical RF etalon & cavity visibility per channel
        v_rf_list, v_cav_list = [], []
        for wk, dlk in zip(w, dl):
            ng = float(pb.group_index(np.array([wk]), mat)[0])
            opd_rf = 2.0 * ng * 3.0e6
            opd_cav = 2.0 * 100_000.0
            pref = np.pi ** 2 / (4.0 * np.log(2.0))
            v_rf = float(np.exp(-pref * (dlk * opd_rf / (wk ** 2)) ** 2))
            v_cav = float(np.exp(-pref * (dlk * opd_cav / (wk ** 2)) ** 2))
            v_rf_list.append(v_rf)
            v_cav_list.append(v_cav)
            vis_rows.append({"config": cname, "wavelength_nm": wk, "fwhm_nm": dlk, "v_rf_etalon": v_rf, "v_cav_100um": v_cav})

        gate1_rows.append(
            {
                "config": cname,
                "stack": stack,
                "material": mat,
                "fwhm_desc": f"{dl.min():.2f}-{dl.max():.2f}nm" if dl.min() != dl.max() else f"{dl[0]:.2f}nm",
                "max_diff_1x_vs_2x": diff_1x_2x,
                "max_diff_gh20_vs_trapz_noRF": diff_gh_norf,
                "max_rf_etalon_complex_leak": etalon_leak,
                "max_v_rf_etalon": max(v_rf_list),
                "min_v_cav_100um": min(v_cav_list),
                "gate1_pass": bool(diff_1x_2x < 1e-6 and diff_gh_norf < 1e-9),
            }
        )
        print(
            f"  G1 {cname:26s} | 1x-2x={diff_1x_2x:.2e} | GH-trapz={diff_gh_norf:.2e} | "
            f"RF_leak={etalon_leak:.2e} | maxV_RF={max(v_rf_list):.2e} | minV_cav={min(v_cav_list):.3f}",
            flush=True,
        )

    print("Running L2 Gate G2: No-RF-window zero-noise same-model FULL BLIND closure...", flush=True)
    closure_configs = [
        ("Opt250_0p05nm", "four", "II"),
        ("VisNIR_400_900_0p20nm", "four", "II"),
        ("PureNIR_700_1650_0p50nm", "four", "II"),
        ("BARC_Opt250_0p05nm", "five", "II"),
        ("BARC_VisNIR_400_900_0p20nm", "five", "II"),
        ("C1_K10", "four", "II"),
        ("C2_K10_zoned", "four", "II"),
    ]
    gate2_rows = []
    for cname, stack, mat in closure_configs:
        w = np.asarray(designs[cname]["wavelengths_nm"], float)
        dl = np.asarray(designs[cname]["linewidth_fwhm_nm"], float)
        th = th4_test if stack == "four" else th5_test
        meta = stack_meta(stack)
        acq = simulate_acquisition_unified(
            w, th, stack=stack, material=mat, linewidth_fwhm_nm=dl, zero_noise=True, include_rf_top=False, grid_refine=1
        )
        sol = solve_blind_unified(
            w, acq["r_hat"], acq["sigma_r"], stack=stack, material=mat, linewidth_fwhm_nm=dl, zero_noise_closure=True
        )
        est_gh = np.asarray(sol["closure"]["parameters"], float)
        err_gh = np.abs((est_gh - th) * meta["unit"])
        est_an = np.asarray(sol["analytic_best"]["parameters"], float)
        err_an = np.abs((est_an - th) * meta["unit"])
        passed = bool(sol["closure"]["success"] and err_gh[0] < 1e-3 and np.max(err_gh[3:-1]) < 1e-4)
        gate2_rows.append(
            {
                "config": cname,
                "stack": stack,
                "gh_success": bool(sol["closure"]["success"]),
                "gh_rmse": float(sol["closure"]["rmse"]),
                "gh_abs_gap_nm": float(err_gh[0]),
                "gh_abs_beta_max_deg": float(max(err_gh[1], err_gh[2])),
                "gh_max_film_err_nm": float(np.max(err_gh[3:-1])),
                "gh_abs_dz_arm_nm": float(err_gh[-1]),
                "analytic_abs_gap_nm": float(err_an[0]),
                "analytic_max_film_err_nm": float(np.max(err_an[3:-1])),
                "seconds": float(sol["seconds"]),
                "gate2_pass": passed,
            }
        )
        print(
            f"  G2 {cname:26s} | GH |dL0|={err_gh[0]:.2e} nm, max_film={np.max(err_gh[3:-1]):.2e} nm "
            f"(analytic: {err_an[0]:.3f}/{np.max(err_an[3:-1]):.3f} nm) | pass={passed}",
            flush=True,
        )
        assert passed, f"Gate G2 closure failed on {cname}: {gate2_rows[-1]}"

    return {"gate1_refinement": gate1_rows, "gate1_visibility": vis_rows, "gate2_closure": gate2_rows}


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    snap = snapshot_frozen_inputs(OUT_DIR / "frozen_input_hashes.json", phase="before")
    model_chk = verify_model_consistency()
    print(f"Frozen inputs verified ({snap['count']} files); model checks max diff = {max(model_chk.values()):.2e}", flush=True)

    designs = {}
    meta4 = stack_meta("four")
    meta5 = stack_meta("five")

    # ---- 1. M1 4-layer PMMA 6-recipe Minimax Robust E-opt designs (Caliber II + Caliber I controls) ----
    m1_specs = [
        ("Opt250_0p05nm", "four", "II", np.arange(250.0, 601.0, 1.0), 0.05, 10),
        ("VisNIR_400_900_0p20nm", "four", "II", np.arange(400.0, 901.0, 1.0), 0.20, 10),
        ("PureNIR_700_1650_0p50nm", "four", "II", np.arange(700.0, 1651.0, 1.0), 0.50, 10),
        # Caliber I design controls for dispersion comparison
        ("Opt250_CalI_0p05nm", "four", "I", np.arange(250.0, 601.0, 1.0), 0.05, 10),
        ("VisNIR_CalI_0p20nm", "four", "I", np.arange(400.0, 901.0, 1.0), 0.20, 10),
        ("PureNIR_CalI_0p50nm", "four", "I", np.arange(700.0, 1651.0, 1.0), 0.50, 10),
        # M1 5-layer BARC 9-param (Caliber II + Caliber I reference)
        ("BARC_Opt250_0p05nm", "five", "II", np.arange(250.0, 601.0, 1.0), 0.05, 10),
        ("BARC_VisNIR_400_900_0p20nm", "five", "II", np.arange(400.0, 901.0, 1.0), 0.20, 10),
        ("BARC_Opt250_CalI_0p05nm", "five", "I", np.arange(250.0, 601.0, 1.0), 0.05, 10),
        ("BARC_VisNIR_CalI_0p20nm", "five", "I", np.arange(400.0, 901.0, 1.0), 0.20, 10),
    ]

    for name, stack, mat, grid, fwhm, k_t in m1_specs:
        ts = time.perf_counter()
        dl_grid = np.full(len(grid), fwhm, dtype=float)
        f_batch, _ = compute_6recipe_fishers(grid, stack=stack, material=mat, dl_arr=dl_grid, gh_order=16, workers=6)
        tol = meta4["tol"] if stack == "four" else meta5["tol"]
        idx = select_minimax_e_robust(f_batch, grid, k_t, tol, min_spacing_nm=0.0)
        w_sel = grid[idx]
        ev = evaluate_subset_6recipes(w_sel, stack=stack, material=mat, dl_arr=np.full(k_t, fwhm))
        ev["design"] = name
        ev["group"] = "M1"
        ev["stack"] = stack
        ev["material"] = mat
        ev["window_nm"] = [float(grid[0]), float(grid[-1])]
        ev["min_spacing_constraint_nm"] = 0.0
        ev["dichroic_2pct_97_99"] = model_dichroic_cascade_spec(w_sel)
        designs[name] = ev
        print(
            f"  Design {name:28s} ({time.perf_counter()-ts:.1f}s) | K={k_t} | worst_kappa={ev['worst_kappa_scaled']:7.1f} | "
            f"worst_eig={ev['worst_min_eig']:8.3f} | w={w_sel.astype(int).tolist()}",
            flush=True,
        )

    # Add narrow-slit (0.05 nm) paired controls sharing exact same wavelengths
    for base_name, ctrl_name in (
        ("VisNIR_400_900_0p20nm", "VisNIR_400_900_0p05nm"),
        ("PureNIR_700_1650_0p50nm", "PureNIR_700_1650_0p05nm"),
    ):
        w_sel = np.asarray(designs[base_name]["wavelengths_nm"], float)
        ev = evaluate_subset_6recipes(w_sel, stack="four", material="II", dl_arr=np.full(len(w_sel), 0.05))
        ev["design"] = ctrl_name
        ev["group"] = "M1_ctrl"
        ev["stack"] = "four"
        ev["material"] = "II"
        ev["window_nm"] = designs[base_name]["window_nm"]
        ev["min_spacing_constraint_nm"] = 0.0
        ev["dichroic_2pct_97_99"] = designs[base_name]["dichroic_2pct_97_99"]
        designs[ctrl_name] = ev

    # ---- 2. M3 Commercial CW Laser Libraries C1 & C2 (min spacing >= 15 nm) ----
    m3_pools = [
        ("C1", "II", C1_POOL, np.full(len(C1_POOL), 0.20)),
        ("C1_CalI", "I", C1_POOL, np.full(len(C1_POOL), 0.20)),
        ("C2", "II", C2_POOL, zoned_linewidth(C2_POOL, 0.05, 0.20, 400.0)),
        ("C2_CalI", "I", C2_POOL, zoned_linewidth(C2_POOL, 0.05, 0.20, 400.0)),
    ]
    exhaustive_audit = {}
    for pool_tag, mat, pool_w, pool_dl in m3_pools:
        f_batch, _ = compute_6recipe_fishers(pool_w, stack="four", material=mat, dl_arr=pool_dl, gh_order=20, workers=1)
        for k_t in (10, 8):
            suffix = "_zoned" if pool_tag.startswith("C2") else ""
            name = f"{pool_tag}_K{k_t}{suffix}"
            idx = select_minimax_e_robust(f_batch, pool_w, k_t, meta4["tol"], min_spacing_nm=15.0)
            w_sel = pool_w[idx]
            dl_sel = pool_dl[idx]
            ex = exhaustive_minimax_e_check(f_batch, pool_w, k_t, meta4["tol"], min_spacing_nm=15.0)
            # Verify whether greedy+3-swap reached exact global optimum (if not, report gap and keep global opt / verify)
            greedy_eig = float(
                np.linalg.eigvalsh(
                    (f_batch[:, idx] * (meta4["tol"][:, None] * meta4["tol"][None, :])[None, None, :, :]).sum(axis=1)
                    + 1e-12 * np.eye(8)[None, :, :]
                )[:, 0].min()
            )
            ex["greedy_3swap_wave_nm"] = w_sel.tolist()
            ex["greedy_3swap_worst_eig"] = greedy_eig
            ex["matched_global_opt"] = bool(abs(greedy_eig - ex["global_opt_worst_eig"]) <= 1e-9 * max(1.0, abs(ex["global_opt_worst_eig"])))
            exhaustive_audit[name] = ex

            ev = evaluate_subset_6recipes(w_sel, stack="four", material=mat, dl_arr=dl_sel)
            ev["design"] = name
            ev["group"] = "M3" if mat == "II" else "M3_CalI"
            ev["stack"] = "four"
            ev["material"] = mat
            ev["window_nm"] = [float(pool_w[0]), float(pool_w[-1])]
            ev["min_spacing_constraint_nm"] = 15.0
            ev["dichroic_2pct_97_99"] = model_dichroic_cascade_spec(w_sel)
            ev["matched_global_opt"] = ex["matched_global_opt"]
            designs[name] = ev
            dc = ev["dichroic_2pct_97_99"]
            print(
                f"  Design {name:28s} | K={k_t} | worst_kappa={ev['worst_kappa_scaled']:7.1f} | "
                f"worst_eig={ev['worst_min_eig']:8.3f} | globOpt={ex['matched_global_opt']} | "
                f"dichroic min/mean={dc['min_efficiency']*100:.1f}%/{dc['mean_efficiency']*100:.1f}% | w={w_sel.astype(int).tolist()}",
                flush=True,
            )

    # Add C2 uniform 0.05 nm controls (same wavelengths as C2_K10_zoned & C2_K8_zoned)
    for k_t in (10, 8):
        z_name = f"C2_K{k_t}_zoned"
        c_name = f"C2_K{k_t}_0p05nm"
        w_sel = np.asarray(designs[z_name]["wavelengths_nm"], float)
        ev = evaluate_subset_6recipes(w_sel, stack="four", material="II", dl_arr=np.full(k_t, 0.05))
        ev["design"] = c_name
        ev["group"] = "M3_ctrl"
        ev["stack"] = "four"
        ev["material"] = "II"
        ev["window_nm"] = designs[z_name]["window_nm"]
        ev["min_spacing_constraint_nm"] = 15.0
        ev["dichroic_2pct_97_99"] = designs[z_name]["dichroic_2pct_97_99"]
        designs[c_name] = ev

    # Save design tables
    summary_rows = []
    for name, d in designs.items():
        dc = d["dichroic_2pct_97_99"]
        summary_rows.append(
            {
                "design": name,
                "group": d["group"],
                "stack": d["stack"],
                "material": d["material"],
                "K": d["K"],
                "min_spacing_nm": d["min_spacing_nm"],
                "nominal_kappa_scaled": d["nominal_kappa_scaled"],
                "worst_kappa_scaled": d["worst_kappa_scaled"],
                "nominal_min_eig": d["nominal_min_eig"],
                "worst_min_eig": d["worst_min_eig"],
                "worst_crlb_gap_nm": d["worst_crlb_gap_nm"],
                "worst_crlb_max_film_nm": d["worst_crlb_max_film_nm"],
                "dichroic_min_eff": dc["min_efficiency"],
                "dichroic_mean_eff": dc["mean_efficiency"],
                "dichroic_dir": dc["cascade_direction"],
                "wavelengths_nm": ",".join(f"{x:g}" for x in d["wavelengths_nm"]),
                "fwhm_nm": ",".join(f"{x:g}" for x in d["linewidth_fwhm_nm"]),
            }
        )
    atomic_json(
        OUT_DIR / "m1_m3_designs.json",
        {
            "model_consistency": model_chk,
            "designs": designs,
            "exhaustive_audit_m3": exhaustive_audit,
        },
    )
    write_csv(OUT_DIR / "m1_m3_design_summary.csv", summary_rows)

    # ---- 3. Run L2 Numerical Consistency Gates (G1 & G2) ----
    gates = run_l2_gates(designs)
    atomic_json(OUT_DIR / "l2_numerical_gates.json", gates)
    write_csv(OUT_DIR / "l2_gate1_refinement.csv", gates["gate1_refinement"])
    write_csv(OUT_DIR / "l2_gate1_visibility.csv", gates["gate1_visibility"])
    write_csv(OUT_DIR / "l2_gate2_closure.csv", gates["gate2_closure"])

    print(f"M1/M3 designs and L2 gates completed in {time.perf_counter()-t0:.1f} s.", flush=True)


if __name__ == "__main__":
    main()
