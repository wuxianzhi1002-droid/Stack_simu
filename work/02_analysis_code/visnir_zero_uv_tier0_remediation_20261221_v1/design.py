"""Subset-specific robust E-optimal selection and optical power accounting."""
from common import *
from itertools import combinations
from scipy.integrate import simpson
from kernel import Nominal

# Manufacturer example or modeling proxy CW output, mW before attenuation.
LASER_MW = {405:50, 413:50, 445:50, 450:50, 488:50, 515:50, 520:50,
            633:20, 638:50, 660:50, 685:40, 785:50, 808:50, 830:50, 850:50, 905:100}
REVIEW_W = np.array([405, 450, 515, 638, 660, 685, 808, 905])
MARGIN_W = np.r_[413, REVIEW_W[1:]]
TOL = np.asarray(cb4.STRICT_LIMITS_8P) / (np.asarray(cb4.UNIT_TO_REPORT_8P) * SCALE)


def source_density(x, mode):
    sigma = .20 / np.sqrt(8 * np.log(2))
    g = lambda z, s: np.exp(-.5 * (z / s)**2) / (np.sqrt(2 * np.pi) * s)
    if mode == "Gaussian":
        return g(x, sigma)
    if mode == "4b-LSF":
        return .93 * g(x, .075) + .07 * g(x - .07, .095)
    centers = np.array([-.117, -.059, -.003, .054, .115])
    strengths = np.array([.10, .19, .37, .22, .12])
    gamma = .0035
    return .985 * np.sum(strengths * g(x[..., None] - centers, .010), axis=-1) + .015 * (
        gamma / (np.pi * (x**2 + gamma**2)))


def spectral_paths(w, mode):
    rows = []
    for k, center in enumerate(w):
        source = LASER_MW.get(int(center), 1.) if mode.startswith("5a") else 1.
        shape = "multimode" if mode == "5a-C" else "Gaussian" if mode == "5a-A" else "4b-LSF"
        loss = lambda x: path_transmission(w, k, x) if mode.startswith("5a") else np.ones_like(x)
        a = np.unique(np.r_[np.linspace(350., 400., 5001), 390., 398., 400.])
        small = simpson(source_density(a - center, shape) * loss(a) * longpass(a), x=a) if mode.startswith("5a") else 0.
        x = np.unique(np.r_[np.linspace(350., 1000., 65001), center + np.linspace(-2, 2, 8001)])
        d = source_density(x - center, shape)
        before = simpson(d, x=x)
        comb = simpson(d * loss(x), x=x)
        after = simpson(d * loss(x) * longpass(x), x=x)
        rows.append(dict(wave_nm=float(center), source_mw=source, integral_domain_nm=[350, 1000],
                         combiner_eff=comb / before, sample_eff=after / before,
                         sample_sub400_fraction=small / after))
    return rows


class Subsets:
    def __init__(self, grid, route, legacy=False):
        self.grid = np.asarray(grid, dtype=float)
        self.route = route
        self.legacy = legacy
        nominal = Nominal(self.grid, route, order=28, per_subset_path=False)
        self.pinv = nominal.demod[:, 1:, :]
        rad = pb.radiometry()
        self.total = rad.mean_total_dc_uW * 1e-6
        a, b, c = rad.channel_powers_W(self.grid, budget_mode="filtered_eq99x", filter_bw_nm=.05)
        self.a, self.b, self.cross = a, b, c
        self.resp, self.dark, self.shunt, self.cap = pb.detector(self.grid, "II")
        self.baseline = []
        self.mod = []
        self.jac = []
        for recipe in RECIPES_4:
            p = NOMINAL.copy()
            p[3:-1] = recipe
            dc, ac = nominal.frame_units(p)
            self.baseline.append(dc)
            self.mod.append(ac)
            offsets = np.diag(SCALE * 5e-5)
            j = np.stack([(nominal.eval(p + d) - nominal.eval(p - d)) / 1e-4 for d in offsets], axis=-1)
            self.jac.append(np.stack([j.real, j.imag], axis=-2) * TOL)
        self.baseline, self.mod, self.jac = map(np.asarray, (self.baseline, self.mod, self.jac))
        # Complex cross calibration must rotate each spectral field before frame projection.
        self.cross_phase = self.cross / np.maximum(np.abs(self.cross), 1e-30)
        if np.max(np.abs(self.cross_phase.imag)) > 1e-8:
            # Rotation also mixes the real and imaginary rows of the Jacobian.
            rotations = np.stack([np.stack([self.cross_phase.real, -self.cross_phase.imag], axis=-1),
                                  np.stack([self.cross_phase.imag, self.cross_phase.real], axis=-1)], axis=-2)
            self.jac = np.einsum("rkab,srkbi->srkai", rotations, self.jac)
            for j, recipe in enumerate(RECIPES_4):
                p = NOMINAL.copy()
                p[3:-1] = recipe
                self.mod[j] = np.einsum("rkn,knm,kn->rkm", nominal.field(p) * self.cross_phase[:, :, None],
                                        nominal.phase, nominal.weight).real

    def currents(self, idx, fixed=None):
        w = self.grid[idx]
        if fixed is not None:
            source = np.ones(len(idx))
            normalizer, dt = fixed
        elif self.route == "5a":
            source = np.array([LASER_MW.get(int(x), 50.) for x in w], dtype=float)
            source *= np.array([path_transmission(w, k, np.asarray(x)) for k, x in enumerate(w)]) * longpass(w)
            normalizer = self.total / np.mean((self.a[:, idx] + self.b[:, idx]) * source)
            dt = 1. / (4 * len(idx))
        else:
            # Equal modeled sample-plane total irradiance over selected bands.
            source = longpass(w)
            normalizer = self.total / np.mean((self.a[:, idx] + self.b[:, idx]) * source)
            dt = 1. / 6.
        a, b, c = (arr[:, idx] * (source * normalizer) for arr in (self.a, self.b, self.cross))
        dc = a * self.baseline[:, :, idx] + b
        frame = (dc[..., None] + np.abs(c[..., None]) * self.mod[:, :, idx]) * self.resp[idx, None]
        return w, frame, np.abs(c) * self.resp[idx], dt, source

    def matrices(self, idx, fixed=None, detail=False):
        w, frame, cross, dt, source = self.currents(idx, fixed)
        electrons = np.maximum(frame, 0) * dt / Q_E
        peak = 1.15 * np.max(frame, axis=(1, 3))
        groups = sorted(set(zip(self.dark[idx], self.shunt[idx], self.cap[idx])))
        var = electrons.copy()
        circs = []
        for dark, shunt, cap in groups:
            sel = (self.dark[idx] == dark) & (self.shunt[idx] == shunt) & (self.cap[idx] == cap)
            for j in range(len(RECIPES_4)):
                c = cb4.detector_circuit_params("step", dt, 1., 24, float(peak[j, sel].max()),
                                                i_dark_A=float(dark), c_j_F=float(cap))
                shunt_e2 = (4 * pb.base.K_B * 298.15 / shunt * c["b_eff_hz"]) * (dt / Q_E)**2
                var[j, :, sel] += dark * dt / Q_E + c["sigma_tia_e"]**2 + c["sigma_adc_quant_e"]**2 + shunt_e2
                if detail:
                    circs.append(dict(recipe=j+1, wavelengths_nm=w[sel].tolist(), peak_A=float(peak[j, sel].max()),
                                      dark_A=dark, shunt_ohm=shunt, cap_F=cap, shunt_e=np.sqrt(shunt_e2), **c))
        h = self.pinv[idx]
        cov = np.einsum("kam,srkm,kbm->srkab", h, var, h)
        cov /= ((cross * dt / Q_E)**2)[None, :, :, None, None]
        j = self.jac[:, :, idx, :, :]
        per = np.einsum("srkai,srkab,srkbj->skij", j, np.linalg.inv(cov), j)
        return per, circs

    def metrics(self, idx, fixed=None, detail=False):
        f, circuits = self.matrices(idx, fixed, detail)
        eig = np.linalg.eigvalsh(f.sum(axis=1))
        result = dict(wavelengths_nm=self.grid[idx].tolist(), worst_min_eig=float(eig[:, 0].min()),
                      recipe_min_eig=eig[:, 0].tolist(), worst_recipe=int(np.argmin(eig[:, 0]) + 1),
                      best_recipe=int(np.argmax(eig[:, 0]) + 1))
        if detail:
            w, frames, cross, dt, source = self.currents(idx, fixed)
            result.update(circuits=circuits, integration_s_per_frame=dt, source_factors=source.tolist(),
                          group_total_s=dt * (6 if self.route == "4b" else 4 * len(idx)),
                          peak_current_A_by_recipe_roi_channel=frames.max(axis=-1).tolist(),
                          effective_cross_e_per_roi_channel=(cross * dt / Q_E).tolist())
        return result


def exhaustive(model, k, min_center=405.):
    grid = model.grid
    fixed, _ = model.matrices(np.arange(len(grid)), (model.total / np.mean(model.a + model.b), .025))
    rows = []
    for ids in combinations(np.flatnonzero(grid >= min_center), k):
        idx = np.array(ids)
        if np.any(np.diff(grid[idx]) < 15):
            continue
        rec = model.metrics(idx)
        rows.append((rec["worst_min_eig"], tuple(ids),
                     float(np.linalg.eigvalsh(fixed[:, idx].sum(axis=1))[:, 0].min())))
    best = max(rows, key=lambda r: r[0])
    old = max(rows, key=lambda r: r[2])
    return (model.metrics(np.array(best[1]), detail=True), dict(valid=len(rows),
            fixed_pool_opt_wave_nm=grid[list(old[1])].tolist(), fixed_pool_score=old[2],
            fixed_pool_choice_rescored=old[0], subset_choice_fixed_pool_score=best[2]))


def broadband(model, k):
    from m1_design_and_gates import select_minimax_e_robust
    idx = np.arange(len(model.grid))
    fisher, _ = model.matrices(idx, (model.total / np.mean(model.a + model.b), 1/6))
    chosen = select_minimax_e_robust(fisher, model.grid, k, np.ones(8))
    # Improve the fixed-pool seed on the same subset-specific objective, one exchange at a time.
    for _ in range(3):
        prior = chosen.copy()
        for j in range(k):
            def score(i):
                trial = np.array(sorted([*chosen[:j], *chosen[j+1:], i]))
                return model.metrics(trial)["worst_min_eig"]
            chosen[j] = max((i for i in idx if i == chosen[j] or i not in chosen), key=score)
        if chosen == prior:
            break
    return model.metrics(np.array(sorted(chosen)), detail=True)


def run():
    from m1_design_and_gates import C1_POOL
    pool = np.sort(np.r_[C1_POOL[C1_POOL >= 405], 413.])
    laser = Subsets(pool, "5a")
    narrow = {}
    design_rows = []
    for k in (8, 10):
        for label, floor in (("all", 405), ("margin", 413)):
            best, extra = exhaustive(laser, k, floor)
            narrow[f"5a_K{k}_{label}"] = {**best, **extra}
            print("5a", k, label, best["wavelengths_nm"], best["worst_min_eig"], flush=True)
    for label, w in (("review", REVIEW_W), ("review_margin", MARGIN_W)):
        idx = np.searchsorted(pool, w)
        narrow["5a_K8_" + label] = laser.metrics(idx, detail=True)
    # Full integer center grid, with 0.20 nm optical FWHM as specified.
    wide = Subsets(np.arange(405, 901), "4b")
    designs = {**narrow}
    for k in (8, 10):
        designs[f"4b_K{k}"] = broadband(wide, k)
        print("4b", k, designs[f"4b_K{k}"]["wavelengths_nm"], designs[f"4b_K{k}"]["worst_min_eig"], flush=True)
    same = np.r_[MARGIN_W[:-1], 850.]
    designs["4b_same8"] = Subsets(same, "4b").metrics(np.arange(len(same)), detail=True)
    designs["5a_same8"] = laser.metrics(np.searchsorted(pool, same), detail=True)
    for label, item in designs.items():
        w = np.array(item["wavelengths_nm"])
        route = label[:2]
        for mode in (["5a-A", "5a-C"] if route == "5a" else ["4b-LSF"]):
            rows = spectral_paths(w, mode)
            source = np.array([r["source_mw"] for r in rows])
            comb = np.array([r["combiner_eff"] for r in rows])
            after = np.array([r["sample_eff"] for r in rows])
            sub = np.array([r["sample_sub400_fraction"] for r in rows])
            item[mode] = dict(paths=rows, source_weighted_combiner_eff=float(source @ comb / source.sum()),
                              source_weighted_sample_eff=float(source @ after / source.sum()),
                              sample_sub400_fraction=float((source * after) @ sub / (source @ after)))
        design_rows.append(dict(design=label, K=len(w), wave_nm=" ".join(map(str, w.astype(int))),
                                worst_eig=item["worst_min_eig"], worst_recipe=item["worst_recipe"]))
    band = np.linspace(350., 950., 60001)
    sub = band <= 400
    longpass_only = simpson(longpass(band[sub]), x=band[sub]) / simpson(longpass(band), x=band)
    atomic_json(OUT / "broadband_sample_band.json", dict(flat_405_to_900_sub400=0.,
                flat_350_to_950_longpass_only_sub400=float(longpass_only),
                note="Flat bin density; channel LSF resides downstream of this irradiance plane."))
    atomic_json(OUT / "designs.json", designs)
    write_csv(OUT / "designs_summary.csv", design_rows)


if __name__ == "__main__":
    run()
