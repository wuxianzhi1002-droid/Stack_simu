"""Process 3 (Patch P1 & P2): Strictly blind Solver subprocess with deny-by-default audit hook.

- Uses independent SOLVER_MASTER_SEED.
- Installs deny-by-default sys.addaudithook BEFORE reading any observations or public CSVs,
  blocking private_truth_vault/, scoring_only/, gen_truth_vault.py, observe_stage_b.py,
  score_stage_b.py, and all historical truth/obs/fits archives.
- Runs 14 active isolation probes and saves fits/isolation_probe_<batch>.json.
- NEVER calls observer analytical lineshape/longpass/extinction/coating functions;
  loads ONLY inputs/*.csv via csv_response_kernel.TableCalibratedResponse.
- Supports --batch tier0|stageb, --shard i/N, atomic checkpointing, and --seal.
- Explicitly separates DE budget exhaustion from TRF acceptance in fits/fit_seal[_tier0].json.
"""
from __future__ import annotations

import importlib
import itertools
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from stage_b_config import FREEZE_PATH, PROTOCOL_PATH, rel_posix
from scipy.optimize import differential_evolution, least_squares
from scipy.stats import qmc

from stage_b_config import (
    A01_MODEL_FLOOR,
    FIT_DIR,
    HERE,
    HI,
    INPUTS_DIR,
    LO,
    NOMINAL,
    NPZ_WHITELIST_FIELDS,
    OBS_DIR,
    OUT,
    PRIOR_P2P0_SIGMA_NM,
    PUBLIC_CAL_CSVS,
    ROOT,
    SCALE,
    SOLVER_MASTER_SEED,
    V1_OUT,
    V2_OUT,
    VAULT_DIR,
    atomic_json,
    environment_fingerprint,
    file_sha256,
    optical_model,
    read_json,
    sha256_bytes,
    stable_json_bytes,
    utc_now_iso,
    verify_file_sha256,
)
from common_unified import RECIPES_4, _PROFILE_FN
from csv_response_kernel import PRIMARY, REFINE, TableCalibratedResponse

# Search budgets (calibrated to A-v2 proven convergence)
BUDGET_T0 = dict(
    de_population=64, de_steps=45, profile_L=1600, profile_DZ=1600,
    fast_starts=12, exact_starts=3, max_nfev=160,
)
ENHANCED_T0 = dict(
    de_population=88, de_steps=56, profile_L=7200, profile_DZ=4096,
    fast_starts=38, exact_starts=8, max_nfev=210,
)
BUDGET_SB = dict(
    de_population=64, de_steps=40, profile_L=1600, profile_DZ=1600,
    fast_starts=10, exact_starts=3, max_nfev=120,
)
ENHANCED_SB = dict(
    de_population=84, de_steps=52, profile_L=4800, profile_DZ=3200,
    fast_starts=24, exact_starts=6, max_nfev=180,
)

T0_FAIL_TRIGGER = 2e-6
JUMP_GUARD_TRIGGER = 0.045  # purely public data-residual threshold in raw complex units
CACHE: dict = {}


def _wrap(z: np.ndarray) -> np.ndarray:
    return np.r_[z.real.ravel(), z.imag.ravel()]


def _os_key(path: str | Path) -> str:
    return os.path.normcase(os.path.abspath(os.fsdecode(path)))


def _install_audit_hook(allowed_paths: list[Path]) -> None:
    root = _os_key(ROOT)
    fit_dir = _os_key(FIT_DIR) + os.sep
    runtime_prefixes = (_os_key(sys.base_prefix) + os.sep, _os_key(sys.exec_prefix) + os.sep)
    known_read = {_os_key(p) for p in allowed_paths}
    blocked_modules = {
        "gen_truth_vault",
        "observe_stage_b",
        "score_stage_b",
        "build_inputs_and_protocol",
        "observer",
        "observe",
        "scorer",
    }

    def audit(event: str, args) -> None:
        if event == "import":
            mod_tail = str(args[0]).split(".")[-1]
            if mod_tail in blocked_modules:
                raise PermissionError(f"Private/forbidden module import denied: {args[0]}")
        if event in {
            "subprocess.Popen",
            "os.system",
            "os.startfile",
            "os.exec",
            "ctypes.dlopen",
            "ctypes.dlsym",
            "socket.connect",
            "os.spawn",
            "os.fork",
        }:
            raise PermissionError(f"Solver capability denied: {event}")
        if event != "open":
            return
        raw, _mode, flags = args
        if isinstance(raw, int):
            return
        path = _os_key(raw)
        writing = flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC)
        if writing:
            if path.startswith(fit_dir) or path == fit_dir.rstrip(os.sep):
                return
            raise PermissionError(f"Solver writes outside fits/ denied: {os.path.basename(path)}")
        if path in known_read or any(path.startswith(pref) for pref in runtime_prefixes):
            return
        origin = "workspace" if path.startswith(root) else "external"
        raise PermissionError(f"Unlisted {origin} file read denied: {os.path.basename(path)}")

    sys.addaudithook(audit)


def _init_public_and_gate(batch: str) -> tuple[dict, dict, dict]:
    frozen_rec = read_json(OUT / "scientific_frozen_inputs.json")["before"]["scientific"]
    public_materials = {
        "work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/references/tio2_siefke.yml",
        "work/04_results_and_datasets/pmma_wavelength_transfer_and_nir_20261216_v1/references/cu_johnson.yml",
    }
    assert public_materials <= frozen_rec.keys()
    upstream_allowed = (".py",)
    allowed: list[Path] = []
    for rel in frozen_rec:
        low = rel.lower()
        is_private = any(
            k in low
            for k in (
                "/scoring_only/",
                "/private_truth_vault/",
                "truth",
                "/fits/",
                "/observations/",
                "/observe",
                "/scorer",
                "/plan",
                "/blind_m1_m3/",
                "/m2_prior_sweep/",
                "/score.py",
                "/diagnose.py",
            )
        )
        if not is_private and (Path(rel).suffix in upstream_allowed or rel in public_materials):
            allowed.append(ROOT / rel)

    seal_name = "observation_seal_tier0.json" if batch == "tier0" else "observation_seal.json"
    plan_name = f"plan_{batch}_public.json"
    obs_seal = read_json(OUT / seal_name)
    plan = read_json(OUT / plan_name)
    freeze = read_json(FREEZE_PATH)

    # Whitelist strictly public Stage B inputs, plan, seal, observations, and fits
    allowed += [
        OUT / "scientific_frozen_inputs.json",
        FREEZE_PATH,
        OUT / "protocol_stage_b_exec_v3.json",
        OUT / "truth_commitment_pre_obs.json",
        OUT / seal_name,
        OUT / plan_name,
        INPUTS_DIR / "inputs_manifest.json",
        INPUTS_DIR / "blind_prior_p2p0_public.json",
    ]
    allowed += [INPUTS_DIR / fn for fn in PUBLIC_CAL_CSVS]
    allowed += [HERE / fn for fn in ("stage_b_config.py", "csv_response_kernel.py", "solve_stage_b.py")]
    allowed += [OBS_DIR / f"{k}.npz" for k in plan]
    allowed += [FIT_DIR / f"{k}.json" for k in plan]
    allowed += [
        FIT_DIR / probe_filename(batch),
        FIT_DIR / "fit_seal_tier0.json",
        FIT_DIR / "fit_seal.json",
    ]

    _install_audit_hook(allowed)

    # Re-verify public hashes AFTER audit hook is active
    verify_file_sha256(OUT / plan_name, obs_seal["plan_sha256"])
    verify_file_sha256(OUT / "protocol_stage_b_exec_v3.json", obs_seal["protocol_sha256"])
    verify_file_sha256(INPUTS_DIR / "inputs_manifest.json", obs_seal["inputs_manifest_sha256"])
    verify_file_sha256(OUT / "truth_commitment_pre_obs.json", obs_seal["truth_commitment_pre_obs_sha256"])
    commit = read_json(OUT / "truth_commitment_pre_obs.json")
    verify_file_sha256(INPUTS_DIR / "blind_prior_p2p0_public.json", commit["blind_prior_p2p0_public_sha256"])
    verify_file_sha256(FREEZE_PATH, commit["code_and_inputs_freeze_sha256"])
    for name in ("stage_b_config.py", "csv_response_kernel.py", "solve_stage_b.py"):
        path = HERE / name
        verify_file_sha256(path, freeze["files"][rel_posix(path)])
    global SOURCE_BINDING
    SOURCE_BINDING = freeze["source_sha256"]
    assert SOURCE_BINDING == commit["source_sha256"]
    prior_pub = read_json(INPUTS_DIR / "blind_prior_p2p0_public.json")
    return obs_seal, plan, prior_pub


SOURCE_BINDING = None


def probe_filename(batch):
    return "isolation_probe_tier0.json" if batch == "tier0" else "isolation_probe_stage_b.json"


def _run_isolation_probes(batch: str, write_file: bool) -> dict:
    """Execute 12 active runtime isolation probes confirming deny-by-default enforcement."""
    notes: dict[str, str] = {}
    # 2 allowed public reads
    read_json(OUT / f"plan_{batch}_public.json")
    notes["public_plan"] = "allowed"
    (INPUTS_DIR / "filter_405nm_od5_table.csv").read_bytes()[:64]
    notes["public_csv_table"] = "allowed"

    # 7 denied private/historical/role file reads
    denied_files = {
        "private_truth_n48": VAULT_DIR / "truth_specimens_n48.json",
        "private_truth_tier0": VAULT_DIR / "tier0_specimens_n8.json",
        "private_prior_sealed": VAULT_DIR / "prior_p2p0_sealed.json",
        "historical_a_v2_truth": V2_OUT / "scoring_only/truth_private.json",
        "historical_a_v1_truth": V1_OUT / "scoring_only/truth.json",
        "observer_source": HERE / "observe_stage_b.py",
        "scorer_source": HERE / "score_stage_b.py",
        "truth_gen_source": HERE / "gen_truth_vault.py",
        "builder_source": HERE / "build_inputs_and_protocol.py",
    }
    for label, p in denied_files.items():
        try:
            p.read_bytes()
            raise AssertionError(f"Isolation breach: {label} was NOT denied")
        except PermissionError:
            notes[label] = "denied"

    # 3 denied private module imports
    for mod in ("observe_stage_b", "gen_truth_vault", "score_stage_b"):
        try:
            importlib.import_module(mod)
            raise AssertionError(f"Isolation breach: import {mod} was NOT denied")
        except PermissionError:
            notes[f"import_{mod}"] = "denied"

    payload = {
        "timestamp_utc": utc_now_iso(),
        "batch": batch,
        "probe_count": len(notes),
        "all_private_denied": all(v == "denied" for k, v in notes.items() if not k.startswith("public_")),
        "probes": notes,
    }
    if write_file:
        atomic_json(FIT_DIR / probe_filename(batch), payload)
    return payload


def _get_response(spec: dict, frame: dict, refine: bool = False):
    w = frame["wave_nm"]
    route = spec["route"]
    dkey = spec["design_key"]
    cal_e = frame["cross_cal_e"]
    # Cache key includes rounded relative channel electron ratios so F4/Track2/Halogen each get exact port weights
    ratio_key = tuple(np.round((cal_e / np.mean(cal_e)).ravel(), 10).tolist())
    desc = (SOURCE_BINDING, tuple(w), route, dkey, ratio_key, refine)
    if len(CACHE) >= 18 and desc not in CACHE:
        CACHE.pop(next(iter(CACHE)))
    if desc not in CACHE:
        if not refine:
            CACHE[desc] = (
                optical_model(w),
                TableCalibratedResponse(
                    w, route, cal_e, design_label=dkey, rf=True, accuracy=PRIMARY, inputs_dir=INPUTS_DIR
                ),
            )
        else:
            CACHE[desc] = TableCalibratedResponse(
                w, route, cal_e, design_label=dkey, rf=True, accuracy=REFINE, inputs_dir=INPUTS_DIR
            )
    return CACHE[desc]


def _local_trf(fn, start: np.ndarray, source: str, max_nfev: int, tol: float) -> dict:
    p = least_squares(
        fn, start, bounds=(LO / SCALE, HI / SCALE), max_nfev=max_nfev, gtol=tol, xtol=tol, ftol=tol, method="trf"
    )
    return {
        "source": source,
        "start": (start * SCALE).tolist(),
        "parameters": (p.x * SCALE).tolist(),
        "rmse": float(np.sqrt(np.mean(p.fun ** 2))),
        "chi2": float(np.sum(p.fun ** 2)),
        "nfev": int(p.nfev),
        "njev": int(p.njev),
        "status": int(p.status),
        "optimality": float(p.optimality),
        "success": bool(p.success),
        "message": str(p.message),
        "active_mask": p.active_mask.tolist(),
    }


def _de_and_fast_starts(
    y: np.ndarray,
    weight: np.ndarray,
    model,
    seed: int,
    budget: dict,
    enhanced: bool,
) -> tuple[list[dict], dict]:
    bounds = (LO / SCALE, HI / SCALE)
    dl = np.full(y.shape[1], 0.20, dtype=float)

    def fast_res(x: np.ndarray) -> np.ndarray:
        return _wrap((model.evaluate_complex(x * SCALE, linewidth_fwhm_nm=dl) - y) * weight)

    def energy(x: np.ndarray) -> float:
        v = fast_res(x)
        return float(np.mean(v * v))

    films = qmc.scale(qmc.LatinHypercube(4, seed=seed).random(56 if enhanced else 36), LO[3:-1], HI[3:-1])
    if enhanced:
        span_f = HI[3:-1] - LO[3:-1]
        lo_f = LO[3:-1] + 0.008 * span_f
        hi_f = HI[3:-1] - 0.008 * span_f
        mixed = np.array(
            [[hi_f[j] if bit else lo_f[j] for j, bit in enumerate(bits)] for bits in itertools.product((0, 1), repeat=4)]
        )
        margin = np.array([0.0007, 0.003, 0.025])[:, None] * span_f
        corners = np.vstack((mixed, LO[3:-1] + margin, HI[3:-1] - margin))
    else:
        corners = np.stack([LO[3:-1] + 0.25, HI[3:-1] - 0.25])
    films = np.vstack([RECIPES_4, corners, films])

    pp = _PROFILE_FN(
        model,
        y,
        weight,
        LO,
        HI,
        films,
        dl,
        "Gaussian",
        scale=SCALE,
        n_L=budget["profile_L"],
        n_dz=budget["profile_DZ"],
        n_pick_L=100 if enhanced else 36,
        n_tilt_eval=180 if enhanced else 32,
    )

    rng = np.random.default_rng(seed)
    initial = rng.uniform(*bounds, size=(budget["de_population"], 8))
    injected = min(len(pp), len(initial) // 2)
    initial[:injected] = np.array([p for _, p in pp[:injected]])
    de = differential_evolution(
        energy,
        list(zip(*bounds)),
        init=initial,
        seed=seed,
        updating="deferred",
        maxiter=budget["de_steps"],
        tol=1e-8,
        atol=0.0,
        polish=False,
    )

    pop_order = np.argsort(de.population_energies, kind="stable")
    starts = (
        [("DE", de.population[k]) for k in pop_order[:14]]
        + [("profile", p) for _, p in pp]
        + [("public_nominal", NOMINAL / SCALE)]
    )
    ranked = sorted(starts, key=lambda v: energy(v[1]))
    picks = [ranked[0]]
    bins = {(round(ranked[0][1][0] * SCALE[0], 3), round(ranked[0][1][-1] * SCALE[-1], 3))}
    if enhanced:
        for low, high in ((LO[0], LO[0] + 0.6), (HI[0] - 0.6, HI[0])):
            group = [r for r in ranked if low <= r[1][0] * SCALE[0] <= high]
            for label, p in group[:5]:
                slot = (round(p[0] * SCALE[0], 3), round(p[-1] * SCALE[-1], 3))
                if slot not in bins:
                    picks.append((label + "_edge_stratum", p))
                    bins.add(slot)
    for label, p in ranked:
        slot = (round(p[0] * SCALE[0], 3), round(p[-1] * SCALE[-1], 3))
        if slot not in bins:
            picks.append((label, p))
            bins.add(slot)
        if len(picks) >= budget["fast_starts"]:
            break

    fast_fits = [_local_trf(fast_res, p, src, budget["max_nfev"], 1e-10) for src, p in picks]
    de_meta = {
        "nfev": int(de.nfev),
        "nit": int(de.nit),
        "success": bool(de.success),
        "message": str(de.message),
        "best_energy": float(de.fun),
        "budget_exhausted": bool(de.nit == budget["de_steps"] and not de.success),
    }
    return fast_fits, de_meta


def _select_unique_starts(fast_fits: list[dict], n_exact: int) -> list[tuple[str, np.ndarray]]:
    candidates: list[tuple[str, np.ndarray]] = []
    for f in sorted(fast_fits, key=lambda v: v["rmse"]):
        p = np.asarray(f["parameters"], dtype=float) / SCALE
        if not any(np.max(np.abs(p - q)) < 0.006 for _, q in candidates):
            candidates.append((f["source"], p))
        if len(candidates) >= n_exact:
            break
    return candidates


def solve_case(key: str, spec: dict, frame: dict, prior_pub: dict) -> dict:
    t0 = time.perf_counter()
    model, response = _get_response(spec, frame, refine=False)
    y = frame["r_hat"]
    sig = frame["sigma_r"]
    is_tier0 = spec["batch"] == "tier0"

    if is_tier0:
        w_data = np.median(sig) / np.maximum(sig, 1e-30)
        tol_exact = 2e-13
        b_reg, b_enh = BUDGET_T0, ENHANCED_T0
    else:
        # Registered A01 protocol: inverse-std with 0.01 model-error floor
        w_data = 1.0 / np.hypot(np.maximum(sig, 1e-30), A01_MODEL_FLOOR)
        tol_exact = 1e-8
        b_reg, b_enh = BUDGET_SB, ENHANCED_SB

    # Fast seeding weight normalized to unit median for scale stability in DE
    w_seed = w_data / np.median(w_data)

    def precise_a01(u: np.ndarray) -> np.ndarray:
        return _wrap((response.evaluate(u * SCALE) - y) * w_data)

    seed = int(
        np.random.SeedSequence(
            SOLVER_MASTER_SEED, spawn_key=(int(sha256_bytes(key.encode("utf-8"))[:8], 16),)
        ).generate_state(1)[0]
    )

    def _run_attempt(s_val: int, enh: bool) -> dict:
        b = b_enh if enh else b_reg
        fast_fits, de_meta = _de_and_fast_starts(y, w_seed, model, s_val, b, enh)
        cands = _select_unique_starts(fast_fits, b["exact_starts"])
        exact = [_local_trf(precise_a01, p, src, b["max_nfev"], tol_exact) for src, p in cands]
        conv = [f for f in exact if f["success"]]
        best = min(conv or exact, key=lambda r: r["chi2"])
        raw_res = response.evaluate(np.asarray(best["parameters"], dtype=float)) - y
        best["raw_rms"] = float(np.sqrt(np.mean(np.abs(raw_res) ** 2) / 2.0))
        best["used_fallback"] = bool(len(conv) == 0)
        return {"enhanced": enh, "DE": de_meta, "exact": exact, "best": best}

    attempts = [_run_attempt(seed, False)]
    # Purely public residual-triggered deterministic enhanced restart (no truth access)
    for mask in (0x7218, 0xA5C3) if is_tier0 else (0x7218,):
        cur_best = min(
            [a["best"] for a in attempts if a["best"]["success"]] or [a["best"] for a in attempts],
            key=lambda v: v["chi2"],
        )
        trig = T0_FAIL_TRIGGER if (is_tier0 and spec["scenario"] == "T0_C2_cal") else JUMP_GUARD_TRIGGER
        if cur_best["raw_rms"] > trig:
            attempts.append(_run_attempt(seed ^ mask, True))
        else:
            break

    conv_all = [a["best"] for a in attempts if a["best"]["success"]]
    best_a01 = min(conv_all or [a["best"] for a in attempts], key=lambda v: v["chi2"])
    p_a01 = np.asarray(best_a01["parameters"], dtype=float)

    # Quadrature refinement check (always on Tier-0; on Stage B for specimen 00 of every module/route to audit <1e-11)
    do_refine = is_tier0 or (spec["specimen_id"] in ("00", "16", "28"))
    r_pri = response.evaluate(p_a01) - y
    if do_refine:
        ref_resp = _get_response(spec, frame, refine=True)
        r_ref = ref_resp.evaluate(p_a01) - y
        q_diff = float(np.max(np.abs(r_pri - r_ref)))
        refined_rms = float(np.sqrt(np.mean(_wrap(r_ref * w_data) ** 2)))
    else:
        q_diff = None
        refined_rms = float(np.sqrt(np.mean(_wrap(r_pri * w_data) ** 2)))

    out = {
        "seed": seed,
        "elapsed_s": float(time.perf_counter() - t0),
        "search_attempts": len(attempts),
        "de_budget_exhausted_all": bool(all(a["DE"]["budget_exhausted"] for a in attempts)),
        "de_nfev_total": int(sum(a["DE"]["nfev"] for a in attempts)),
        "de_attempts": [a["DE"] for a in attempts],
        "A01": {
            "parameters": best_a01["parameters"],
            "source": best_a01["source"],
            "trf_accepted": bool(best_a01["success"]),
            "trf_status": int(best_a01["status"]),
            "used_fallback": bool(best_a01["used_fallback"]),
            "rmse_weighted": float(best_a01["rmse"]),
            "raw_rms": float(best_a01["raw_rms"]),
            "refined_rms": refined_rms,
            "refinement_peak": q_diff,
            "active_mask": best_a01["active_mask"],
            "top_3": sorted((r for a in attempts for r in a["exact"]),
                            key=lambda r: (not r["success"], r["chi2"]))[:3],
            "winner_nfev": best_a01["nfev"], "winner_message": best_a01["message"],
        },
    }

    # Secondary protocol P2p0 (blind external prior sigma=2.0 nm) if requested
    if "P2p0" in spec.get("protocols", []):
        prior_center = np.asarray(prior_pub["prior_centers_nm"][spec["specimen_id"]], dtype=float)
        prior_sigma = float(prior_pub["sigma_nm"])
        assert abs(prior_sigma - PRIOR_P2P0_SIGMA_NM) < 1e-12

        def precise_map(u: np.ndarray) -> np.ndarray:
            p = u * SCALE
            data_r = _wrap((response.evaluate(p) - y) * w_data)
            prior_r = (p[3:7] - prior_center) / prior_sigma
            return np.concatenate([data_r, prior_r])

        # Multi-start MAP: top A01 exact solutions + A01 with prior film substitution + fast profile at prior center
        all_exact = sorted(
            [e for a in attempts for e in a["exact"]],
            key=lambda v: v["chi2"],
        )
        map_starts: list[tuple[str, np.ndarray]] = []
        map_starts.append(("A01_best", p_a01 / SCALE))
        p_sub = p_a01.copy()
        p_sub[3:7] = np.clip(prior_center, LO[3:7] + 0.05, HI[3:7] - 0.05)
        map_starts.append(("A01_plus_prior", p_sub / SCALE))

        pp_prior = _PROFILE_FN(
            model, y, w_seed, LO, HI, prior_center[None, :], np.full(y.shape[1], 0.20),
            "Gaussian", scale=SCALE, n_L=1600, n_dz=1600, n_pick_L=8, n_tilt_eval=6,
        )
        for _, xs in pp_prior[:1]:
            map_starts.append(("prior_profile", xs))

        map_runs = [_local_trf(precise_map, s0, src, 120, 1e-8) for src, s0 in map_starts]
        conv_map = [r for r in map_runs if r["success"]]
        best_map = min(conv_map or map_runs, key=lambda r: r["chi2"])
        p_map = np.asarray(best_map["parameters"], dtype=float)
        raw_map = response.evaluate(p_map) - y
        out["P2p0"] = {
            "parameters": best_map["parameters"],
            "source": best_map["source"],
            "trf_accepted": bool(best_map["success"]),
            "trf_status": int(best_map["status"]),
            "used_fallback": bool(len(conv_map) == 0),
            "rmse_map": float(best_map["rmse"]),
            "raw_rms": float(np.sqrt(np.mean(np.abs(raw_map) ** 2) / 2.0)),
            "active_mask": best_map["active_mask"],
            "top_3": sorted(map_runs, key=lambda r: (not r["success"], r["chi2"]))[:3],
            "winner_nfev": best_map["nfev"], "winner_message": best_map["message"],
        }

    return out


def run() -> None:
    FIT_DIR.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    batch = "tier0"
    if "--batch" in args:
        batch = args[args.index("--batch") + 1]
    shard_idx = None
    shard_total = None
    if "--shard" in args:
        shard_idx, shard_total = map(int, args[args.index("--shard") + 1].split("/"))
    seal_only = "--seal" in args

    obs_seal, plan, prior_pub = _init_public_and_gate(batch)
    probe_res = _run_isolation_probes(batch, write_file=seal_only)
    if shard_idx is None or shard_idx == 0:
        print(f"Isolation probes ({probe_res['probe_count']}): all_private_denied={probe_res['all_private_denied']}", flush=True)

    keys = list(plan.keys())
    selected = [k for i, k in enumerate(keys) if i % shard_total == shard_idx] if shard_idx is not None else keys

    fits: dict[str, str] = {}
    status_by_key: dict[str, dict] = {}
    executed = 0
    skipped = 0
    failed = {}
    for idx_k, key in enumerate(selected):
        spec = plan[key]
        obs_path = OBS_DIR / f"{key}.npz"
        out_path = FIT_DIR / f"{key}.json"
        try:
            obs_digest = obs_seal["records"][key]["npz"]
            verify_file_sha256(obs_path, obs_digest)
            ident = {
                "obs_npz_sha256": obs_digest,
                "protocol_sha256": obs_seal["protocol_sha256"],
                "inputs_manifest_sha256": obs_seal["inputs_manifest_sha256"],
                "plan_sha256": obs_seal["plan_sha256"],
                "source_sha256": SOURCE_BINDING,
            }
            rec = read_json(out_path) if out_path.exists() else None
            valid = rec is not None and rec.get("inputs") == ident and "A01" in rec
            if seal_only:
                if not valid:
                    raise ValueError(f"Missing or stale fit {key}")
                executed += 1
            elif valid and "--overwrite" not in args:
                skipped += 1
            else:
                with np.load(obs_path, allow_pickle=False) as f:
                    if set(f.files) != NPZ_WHITELIST_FIELDS:
                        raise ValueError(f"NPZ whitelist mismatch: {f.files}")
                    frame = {k: f[k] for k in ("wave_nm", "sigma_r", "r_hat", "cross_cal_e")}
                assert np.allclose(frame["wave_nm"], spec["wave_nm"], atol=1e-12)
                rec = {"key": key, "inputs": ident, **solve_case(key, spec, frame, prior_pub)}
                atomic_json(out_path, rec)
                executed += 1
        except (OSError, ValueError, KeyError) as exc:
            failed[key] = str(exc)
            print(f"[fit {batch}] failed {key}: {exc}", flush=True)
            continue

        fits[key] = file_sha256(out_path)
        a01 = rec["A01"]
        status_by_key[key] = {
            "de_budget_exhausted_all": bool(rec["de_budget_exhausted_all"]),
            "trf_accepted_A01": bool(a01["trf_accepted"]),
            "trf_status_A01": int(a01["trf_status"]),
            "trf_accepted_P2p0": bool(rec["P2p0"]["trf_accepted"]) if "P2p0" in rec else None,
            "search_attempts": int(rec["search_attempts"]),
            "raw_rms_A01": float(a01["raw_rms"]),
            "refinement_peak": a01["refinement_peak"],
            "elapsed_s": float(rec["elapsed_s"]),
        }
        if (idx_k + 1) % 8 == 0 or (idx_k + 1) == len(selected) or batch == "tier0":
            qd = f"{a01['refinement_peak']:.2e}" if a01["refinement_peak"] is not None else "-"
            print(
                f"[fit {batch} s={shard_idx}] {idx_k+1}/{len(selected)} {key} "
                f"rms={a01['raw_rms']:.2e} qd={qd} trf={a01['trf_accepted']} t={rec['elapsed_s']:.1f}s",
                flush=True,
            )

    if seal_only:
        q_vals = [v["refinement_peak"] for v in status_by_key.values() if v["refinement_peak"] is not None]
        p2_vals = [v["trf_accepted_P2p0"] for v in status_by_key.values() if v["trf_accepted_P2p0"] is not None]
        summary = {
            "total_cases": len(fits),
            "scheduled_cases": len(plan), "failed_cases": len(failed),
            "de_budget_exhausted_all_count": sum(v["de_budget_exhausted_all"] for v in status_by_key.values()),
            "trf_accepted_A01_count": sum(v["trf_accepted_A01"] for v in status_by_key.values()),
            "trf_accepted_P2p0_count": sum(p2_vals),
            "p2p0_total_cases": len(p2_vals),
            "multi_attempt_restarts_count": sum(v["search_attempts"] > 1 for v in status_by_key.values()),
            "max_refinement_peak": float(max(q_vals)) if q_vals else None,
            "mean_elapsed_s_per_case": float(np.mean([v["elapsed_s"] for v in status_by_key.values()])) if status_by_key else None,
            "median_elapsed_s_per_case": float(np.median([v["elapsed_s"] for v in status_by_key.values()])) if status_by_key else None,
        }
        seal_name = "fit_seal_tier0.json" if batch == "tier0" else "fit_seal.json"
        obs_seal_name = "observation_seal_tier0.json" if batch == "tier0" else "observation_seal.json"
        seal_obj = {
            "created_utc": utc_now_iso(),
            "batch": batch,
            "solver_master_seed": SOLVER_MASTER_SEED,
            "environment": environment_fingerprint(),
            "observation_seal_sha256": file_sha256(OUT / obs_seal_name),
            "policy_probe_sha256": file_sha256(FIT_DIR / probe_filename(batch)),
            "fit_status_summary": summary,
            "fits": fits,
            "failed": failed,
            "source_sha256": SOURCE_BINDING,
            "fit_status_by_key": status_by_key,
        }
        seal_obj["seal_self_sha256"] = sha256_bytes(stable_json_bytes(seal_obj))
        atomic_json(FIT_DIR / seal_name, seal_obj)
        print(f"SEALED {seal_name}: {summary}", flush=True)
    print(f"executed_count={executed} skipped_count={skipped} failed_count={len(failed)}", flush=True)


if __name__ == "__main__":
    run()
