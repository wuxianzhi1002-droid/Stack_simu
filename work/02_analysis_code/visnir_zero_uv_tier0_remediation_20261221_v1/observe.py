"""Observation role: independent high-order integration, raw frames and seals."""
from common import *
from scipy.integrate import simpson
from scipy.special import ndtr
from design import source_density, LASER_MW

OBS = OUT / "observations"
TRUTH = OUT / "scoring_only"
ROUTES = ("4b_K10", "4b_K8", "5a_K8_margin", "5a_K10_margin", "4b_same8", "5a_same8")


def truths(designs):
    rng = np.random.default_rng(SEED)
    joint = [designs[k]["worst_recipe"] for k in ("4b_K10", "5a_K8_margin")]
    weak = RECIPES_4[joint[0] - 1]
    strong = RECIPES_4[designs["4b_K10"]["best_recipe"] - 1]
    return [
        NOMINAL,
        np.r_[90.015, .015, -.014, LO[3:-1] + .15, 9.55],
        np.r_[109.985, -.014, .015, HI[3:-1] - .15, -9.55],
        np.r_[98.7, -.009, -.012, strong, 4.3],
        np.r_[102.9, .012, .008, weak, -5.7],
        np.r_[96.1, .005, -.011, RECIPES_4[joint[1] - 1], 2.7],
        np.r_[rng.uniform(91., 109.), rng.uniform(-.014, .014, 2), rng.uniform(LO[3:-1]+1, HI[3:-1]-1), rng.uniform(-9., 9.)],
        np.r_[rng.uniform(91., 109.), rng.uniform(-.014, .014, 2), rng.uniform(LO[3:-1]+1, HI[3:-1]-1), rng.uniform(-9., 9.)],
    ]


def raw_powers(w, route, chosen):
    rad = pb.radiometry()
    a, b, c = rad.channel_powers_W(w, budget_mode="filtered_eq99x")
    if route == "5a":
        factor = np.array([LASER_MW.get(int(x), 50.) for x in w], dtype=float)
        factor *= np.array([path_transmission(w, k, np.asarray(x)) for k, x in enumerate(w)]) * longpass(w)
    else:
        factor = longpass(w)
    factor *= rad.mean_total_dc_uW * 1e-6 / np.mean((a+b) * factor)
    return a * factor, b * factor, np.abs(c) * factor


def spectrum(lam, center, route, case):
    shift = lam - center
    if case != "C":
        return source_density(shift, "Gaussian")
    if route == "5a":
        return source_density(shift, "multimode")
    # Top-hat pixel convolved with asymmetric two-component Gaussian optical LSF.
    width = .11
    def gaussian_box(x, s):
        return (ndtr((x + width/2)/s) - ndtr((x - width/2)/s)) / width
    return .93 * gaussian_box(shift, .074) + .07 * gaussian_box(shift - .072, .10)


def source_grid(center, route, case, refine):
    span = 6. if route == "5a" and case == "C" else 9 * .2 / np.sqrt(8 * np.log(2))
    n = (16384 if span > 1 else 2048) * refine
    return np.linspace(center - span, center + span, n + 1)


def calculate(w, route, p, case, refine):
    delay = opd(w, route)
    a, b, c = raw_powers(w, route, w)
    exposure = 1 / (4 * len(w)) if route == "5a" else 1 / 6.
    response = pb.detector(w, "II")[0]
    # Each physical channel may leak into other serial exposures at the chosen extinction.
    spill = np.zeros((len(w), len(w)))
    if route == "5a" and case == "C":
        ii, jj = np.indices(spill.shape)
        spill = np.where(ii != jj, 10.**(-(30. + (np.abs(ii-jj) % 3) * 5) / 10.), 0.)
    frames = np.zeros((5, len(w), delay.shape[-1]))
    checks = []
    for k, center in enumerate(w):
        lam = source_grid(center, route, case, refine)
        transmission = longpass(lam)
        if route == "5a":
            transmission *= path_transmission(w, k, lam)
        power = spectrum(lam, center, route, case) * transmission
        power /= simpson(power, x=lam)
        photon = power * lam * 1e-9 / HC
        detector = pb.detector(lam, "II")[0]
        quantum = detector * Q_E * HC / (lam * 1e-9 * Q_E**2)
        current_density = power * detector
        effective_response = simpson(current_density, x=lam)
        check_photon = simpson(photon * quantum * Q_E, x=lam)
        nu = (1 / lam)[::-1]
        power_nu = power[::-1] / nu**2
        photon_nu = photon[::-1] / nu**2
        checks.append(dict(wavelength_nm=float(center), power_lambda=simpson(power, x=lam),
                           power_wavenumber=simpson(power_nu, x=nu), photon_lambda=simpson(photon, x=lam),
                           photon_wavenumber=simpson(photon_nu, x=nu),
                           response_A_W=effective_response, response_from_photons_A_W=check_photon))
        m = optical(lam)
        field = m.evaluate_complex(p[:7], linewidth_fwhm_nm=0.)
        dc_cavity = m.evaluate_dc(p)
        if case != "A":
            phase_rf = 4 * np.pi * pb.glass_ii(lam) * 3.e6 / lam
            if case == "C":
                magnitude = np.sqrt(.005) * (1 + .12 * (.6 + (lam - 650.) / 500.))
                coating_phase = .12 * (lam - 405.) / 500.
            else:
                magnitude = np.sqrt(.005)
                coating_phase = 0.
            surface = -magnitude * np.exp(1j * coating_phase)
            series = (surface * np.exp(-1j * phase_rf) +
                      (1 - magnitude**2) * field / (1 + surface * field * np.exp(1j * phase_rf))) / .995
            dc_cavity = np.abs(series)**2 + np.maximum(dc_cavity - np.abs(field)**2, 0.)
            field = series
        field = field * np.exp(-4j * np.pi * 1000. * p[-1] / lam)
        rate_w = simpson(dc_cavity * current_density, x=lam)
        dc_e_A = a[:, k] * rate_w + b[:, k] * effective_response
        for j in [k, *np.flatnonzero(spill[:, k])]:
            shift_phase = 2 * np.pi * delay[j][:, None] / lam
            rate = simpson((field[:, None, :] * np.exp(-1j * shift_phase)).real * current_density, x=lam)
            # Frequency-averaged start-of-exposure phase reference is calibrated per ROI.
            gain = 1. if j == k else spill[j, k]
            frames[:, j, :] += gain * (dc_e_A[:, None] + c[:, k, None] * rate) * exposure / Q_E
        response[k] = effective_response
    calibration = c * response * exposure / Q_E
    x = design_matrix(w, delay)
    r = np.empty((5, len(w)), dtype=complex)
    for j in range(len(w)):
        coeff = np.linalg.lstsq(x[j], (frames[:, j, :] / calibration[:, j, None]).T, rcond=None)[0]
        r[:, j] = coeff[1] + 1j * coeff[2]
    return r, frames, calibration, checks


def run():
    designs = read_json(OUT / "designs.json")
    OBS.mkdir(exist_ok=True)
    TRUTH.mkdir(exist_ok=True)
    truth = truths(designs)
    atomic_json(TRUTH / "truth.json", {f"{i:02d}": p.tolist() for i, p in enumerate(truth)})
    plan, obs, prediction_checks = {}, {}, []
    for label in ROUTES:
        route = label[:2]
        w = np.asarray(designs[label]["wavelengths_nm"])
        for case in "ABC":
            for i, p in enumerate(truth):
                key = f"{label}__{case}__{i:02d}"
                path = OBS / f"{key}.npz"
                pcheck = OBS / f"{key}_integration.json"
                plan[key] = dict(route=route, gate=case, wavelengths_nm=w.tolist())
                if not path.exists() or not pcheck.exists():
                    coarse, f0, _, _ = calculate(w, route, p, case, 1)
                    fine, f1, normalization, checks = calculate(w, route, p, case, 2)
                    np.savez_compressed(path, wave_nm=w, r_hat=fine, sigma_r=np.ones_like(fine.real),
                                        frames_e=f1, opd_nom_nm=opd(w, route), cross_cal_e=normalization)
                    atomic_json(pcheck, dict(key=key, refinement_max_r=np.max(np.abs(fine-coarse)),
                        refinement_max_frame_rel=np.max(np.abs(f0-f1)) / np.max(f1),
                        demod_condition_numbers=np.linalg.cond(design_matrix(w, opd(w, route))).tolist(),
                        spectral=checks))
                obs[key] = dict(observation=file_sha256(path), integration=file_sha256(pcheck))
                prediction_checks.append(read_json(pcheck))
            print("observed", label, case, flush=True)
    atomic_json(OUT / "plan.json", plan)
    atomic_json(OUT / "observation_seal.json", {"plan": file_sha256(OUT / "plan.json"), "observations": obs})
    atomic_json(TRUTH / "truth_seal.json", {"truth": file_sha256(TRUTH / "truth.json")})
    write_csv(OUT / "integration_summary.csv", [{k:v for k,v in row.items() if k not in ("spectral", "demod_condition_numbers")}
                                                | {"max_condition": max(row["demod_condition_numbers"])}
                                                for row in prediction_checks])


if __name__ == "__main__":
    run()
