"""Registered Phase 1 workload, including the conditional S1 release matrix."""
from itertools import product

SEEDS = range(5)
TIGHT = {
    "C3": .5, "E2": .0005, "B1b": (.001, 2e-5), "A2b": .0005, "C1": 1.5,
    "B3": .5, "B2a": (.1, .05), "D1": (.5, 5e-4, .05), "C2b": .20,
    "C4c": (.005, 5e-5), "B1a": 1e-4, "B4": .05, "B2b": (2e-4, 1e-4),
    "D2a": .001, "D2b": .0005, "A2a": .005, "A3": .001, "B5": 1e-5,
    "D3": .001, "C4a": .00005, "C4b": 1e-6, "ENV_COMMON": (0., 0.), "A1": .0005,
}
CENTERS = ((.5, .10), (1., .10), (2., .10), (1., .15), (1., .30))
RELEASE = {"C3": (1., 2.), "E2": (.001, .002), "B1b": ((.003, 2e-5), (.005, 2e-5)),
           "C1": (2., 5.), "A2b": (.001, .003)}
WIDE = dict(TIGHT, C3=2., E2=.002, C2a=.30, C5=2.)
SIGMA_CAL_NM = .22

def workload():
    rows = []
    for chain, route, seed in product(("mc2_main_tier1_drift", "mc3_simultaneous_power_monitor"),
                                      ("orig", "mask", "rerank", "both"), SEEDS):
        rows.append(dict(stage="S0", route=route, group=chain, seed=seed, mode="real_proj"))
    for (z, jitter), seed in product(CENTERS, SEEDS):
        rows.append(dict(stage="S1", route="both", group="center", seed=seed,
                         mode="real_proj", values=dict(TIGHT, C5=z, C2a=jitter)))
    for factor, levels in RELEASE.items():
        for adjusted, seed in product(levels, SEEDS):
            rows.append(dict(stage="S1", route="both", group="conditional_release", seed=seed,
                             mode="real_proj", change={factor: adjusted}, requires_passing_center=True))
    for monitor, rms, seed in product(("M1", "M2"), (.0005, .0002), SEEDS):
        rows.append(dict(stage="S1", route="both", group=monitor, seed=seed, mode="real_proj",
                         values=dict(TIGHT, C5=1., C2a=.10, A1=rms)))
    for delta, interference, seed, mode in product((-5., -2., 2., 5.), (False, True), SEEDS,
                                                    ("real_proj", "phase_corr_cal", "complex")):
        rows.append(dict(stage="S2", route="both", group="zpd_dispersion", seed=seed, mode=mode,
                         zpd=delta, middle_interference=interference))
    for offset, prior, seed in product((0., -.15, .15), ("pss_only", "all4"), SEEDS):
        rows.append(dict(stage="S3", route="both", group=prior, seed=seed, mode="map",
                         bias_nm=offset, sigma_cal_nm=SIGMA_CAL_NM, values=WIDE))
    return rows

def cost_class(row):
    if row["stage"] == "S0":
        return row["route"]
    return {"complex": "complex", "map": "map"}.get(row["mode"], "both")

