import sys
sys.dont_write_bytecode = True

from functools import lru_cache
import inspect
from pathlib import Path
from tempfile import NamedTemporaryFile
import os
from inputs import atomic_json, digest, load_contract, np, read_json
from compat import NumPyCompatibility, stage
from design_n200 import OBS_FIELDS, TIERS, observer_spec
from gpu_backend import spatial_matrix, spatial_power
import observe_stage_b as frozen


@lru_cache(maxsize=32)
def grating_grid(k, pressure, fast_mc):
    con = load_contract()
    center = con["K10_nm"][k]
    lo, hi = max(405., center-1.), min(905., center+1.)
    detector_knots = stage.pb.SI_W
    # Split at every LSF knot so composite Simpson never spans a density kink.
    breaks = np.r_[center+con["offsets_nm"], detector_knots, 405.+np.array([-5, -2, 0, 2, 5, 8])]
    edges = np.unique(np.r_[lo, breaks[(breaks > lo) & (breaks < hi)], hi])
    a, b = edges[:-1], edges[1:]
    fractions = np.arange(5, dtype=float)/4
    wave = (a[:, None] + (b-a)[:, None]*fractions).ravel()
    quadrature = (((b-a)/12)[:, None]*np.array([1, 4, 2, 4, 1])).ravel()
    offsets = wave-center
    lsf = np.stack([np.interp(offsets, con["offsets_nm"], con["lsf_density_5x10x401"][r, k],
                              left=0, right=0) for r in con["roi_to_core_map"]])
    if pressure:
        # Retain the Stage B relative calibration perturbation on the physical kernel.
        ref = frozen.analytical_4b_lsf(offsets, pert=0.)
        pert = frozen.analytical_4b_lsf(offsets, pert=pressure)
        lsf *= pert/np.maximum(ref, np.finfo(float).tiny)
    flux = lsf * frozen.smooth_lp_405_od5(wave) * quadrature
    mass = flux.sum(axis=-1)
    wt = (flux/mass[:, None])*stage.pb.detector(wave, "II")[0]
    return wave, wt, mass, wt.sum(axis=-1)


def channel_grid(waves, route, k, pert_cal, ref=1, fast_mc=False):
    if route == "4b":
        return grating_grid(k, pert_cal, fast_mc)
    return frozen._channel_spectral_grid(waves, route, k, pert_cal, ref=ref, fast_mc=fast_mc)


def radiometry(route, design_key, **kwargs):
    rad = frozen._compute_channel_radiometry(route, design_key, **kwargs).copy()
    if route == "4b":
        response = np.stack([grating_grid(k, 0., False)[3] for k in range(len(stage.WAVELENGTHS[design_key]))], axis=1)
        rad["cal_e"] = rad["cross_W"]*response*(rad["dt_step_s"]/stage.Q_E)
    return rad


def phase_by_roi(route):
    con = load_contract()
    arm = int(route == "5a")
    index = np.searchsorted(con["W18_nm"], con["K8_nm"] if arm else con["K10_nm"])
    factor = con["H_A"][0, arm][:, index]*con["H_B"][0, arm][:, index].conj()
    return factor/abs(factor)


@lru_cache(maxsize=4)
def observer(route, calibrated):
    phase = phase_by_roi(route)
    spatial = spatial_matrix(load_contract()) if calibrated else None

    def apply_capture(components):
        if spatial is None:
            return components
        # k indexes incident wavelength, j the demodulation channel, and m the step.
        return spatial_power(spatial, components)

    src = inspect.getsource(frozen.simulate_observation)
    replacements = {
        "    assert tier_cfg is not None": "    assert tier_cfg is not None and spec['track'] == 'track1_irradiance_exposure'",
        "        dc_spec = dc_tot @ wt_det  # (5,)": "        dc_spec = (dc_tot * wt_det).sum(axis=-1)",
        "        wt_sum = float(wt_det.sum())": "        wt_sum = wt_det.sum(axis=-1)",
        "                mod_jm = ((z_cal * intra_phase) * wt_det[None, :]) @ e_pzt":
            "                mod_jm = ((z_cal * intra_phase) * wt_det) @ e_pzt\n"
            "                mod_jm *= physical_phase[:, k]",
        "    frames = components.sum(axis=1) * fluct[None, :, :]":
            "    components = apply_capture(components)\n    frames = components.sum(axis=1) * fluct[None, :, :]",
    }
    for old, new in replacements.items():
        if src.count(old) != 1:
            raise RuntimeError(f"Frozen observer interface changed: {old}")
        src = src.replace(old, new)
    scope = vars(frozen).copy()
    scope.update(np=NumPyCompatibility(), _channel_spectral_grid=channel_grid,
                 _compute_channel_radiometry=radiometry, physical_phase=phase, apply_capture=apply_capture)
    exec(compile(src, "<layer2_stage_b_observer>", "exec"), scope)
    return scope["simulate_observation"]


def observe(row, parameters):
    tiers = read_json(stage.PROTOCOL_PATH)["perturbation_tiers_and_drift"]
    cfg = dict(tiers[TIERS[1] if row["tier"] == TIERS[2] else row["tier"]])
    if row["tier"] == TIERS[2]:
        # A registered joint-background sensitivity with the F03b common-air control.
        cfg.update(speckle_pct=0., b3_tier=2, b3_mode="common_air")
    return observer(row["route"], row["arm"] != "A")(observer_spec(row), np.asarray(parameters), tier_cfg=cfg)


def files_for(out, row):
    parent = out / "observations"
    return parent / f"{row['obs_id']}.npz", parent / f"{row['obs_id']}.json"


def save_observation(out, row, parameters, signature):
    path, diagnostic_path = files_for(out, row)
    if diagnostic_path.exists():
        check_observation(out, row, signature)
        return
    payload, diagnostic = observe(row, parameters)
    if set(payload) != OBS_FIELDS:
        raise ValueError("Observation whitelist violation")
    realized = diagnostic.pop("_realized")
    diagnostic["speckle_rms"] = float(np.sqrt(np.mean(abs(realized["speckle_delta_field"])**2)))
    diagnostic["psd_violation"] = bool(np.min(np.linalg.eigvalsh(realized["covariance_real_imag"])) < -1e-15)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            temp = Path(stream.name)
            try:
                np.savez_compressed(stream, **payload)
                stream.flush()
                os.fsync(stream.fileno())
            except BaseException:
                stream.close()
                temp.unlink()
                raise
        try:
            os.link(temp, path)
        except FileExistsError:
            pass
        finally:
            temp.unlink()
    with np.load(path, allow_pickle=False) as archive:
        if set(archive.files) != OBS_FIELDS or any(
            not np.array_equal(archive[k], payload[k], equal_nan=True) for k in OBS_FIELDS
        ):
            raise ValueError(f"Conflicting unsealed observation: {path}")
    lock = {"signature": signature, "sha256": digest(path), "diagnostic": diagnostic}
    try:
        atomic_json(diagnostic_path, lock, exclusive=True)
    except FileExistsError:
        check_observation(out, row, signature)


def check_observation(out, row, signature):
    path, diagnostic_path = files_for(out, row)
    lock = read_json(diagnostic_path)
    if lock["signature"] != signature or digest(path) != lock["sha256"]:
        raise ValueError(f"Observation signature mismatch: {path}")
    return lock
