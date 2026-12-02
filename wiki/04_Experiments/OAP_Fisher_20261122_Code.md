# OAP 联合 Fisher 信息分析代码

本页的 Python 代码块为实际执行版本。复现命令见同目录的 `OAP_Fisher_20261122_Reproduce.md`。

```python
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

BATCH = Path("work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1")
BUNDLE = BATCH / "bundle"
COLLECTION = BATCH / "collection_20261021_111120"
INVERSE = COLLECTION / "output/inverse_run01"
ROI_NAMES = ["C", "X-", "X+", "Y-", "Y+"]
NAMES = ["L", "beta_x", "beta_y", "HSQ", "PSS", "SOC", "TiO2"]
SCALES = np.array([0.001, 0.001, 0.001, 1, 1, 1, 1])


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class FrozenInputs:
    """Resolve calibration recovered from the completed run and frozen bundle assets."""
    def __truediv__(self, relative):
        if relative in ("data/known.json", "data/reference_calibration.npz"):
            return COLLECTION / relative
        return BUNDLE / relative


def metrics(fisher):
    eigenvalues = np.linalg.eigvalsh(fisher)
    rank = int(np.linalg.matrix_rank(fisher))
    if rank < len(fisher):
        return {"rank": rank, "condition": None, "sd": None}
    covariance = np.linalg.inv(fisher)
    sd = np.sqrt(np.diag(covariance))
    norms = np.sqrt(np.diag(fisher))
    return {
        "rank": rank, "condition": eigenvalues[-1] / eigenvalues[0],
        "sd": sd.tolist(), "corr": (covariance / np.outer(sd, sd)).tolist(),
        "fisher_cosine": (fisher / np.outer(norms, norms)).tolist(),
        "vif": ((sd * norms) ** 2).tolist(),
    }


def gram(rows):
    rows = rows.reshape(-1, 7)
    return rows.T @ rows


def main():
    manifest = load_json(INVERSE / "manifest.json")
    summary = load_json(INVERSE / "summary.json")
    observations = COLLECTION / "data/observations.npz"
    gh5 = COLLECTION / "output/fullband_job_stream01/fullband_GH5.npz"
    code = BUNDLE / "code/inverse_backend_v2.py"
    assert digest(observations) == manifest["observation_sha256"]
    assert digest(code) == manifest["new_sources"]["inverse_backend_v2.py"]
    assert digest(gh5) == "e1d0efb72eb333c9a9605559caddd56ae3fa29435b5721c35bd95d603f7a6646"
    sys.path.insert(0, str(code.parent.resolve()))
    import inverse_backend_v2 as backend

    backend.ROOT = FrozenInputs()
    model = backend.UnknownFilm(config=manifest["configuration"], backend="numpy-diagnostic")
    with np.load(observations, allow_pickle=False) as data:
        wave = data["wavelength_nm"]
        obs = data["spectra"]
    with np.load(gh5, allow_pickle=False) as data:
        np.testing.assert_array_equal(wave, data["wavelength_nm"])
        np.testing.assert_array_equal(obs, data["roi_spectra"])
    with np.load(INVERSE / "joint_spectra.npz", allow_pickle=False) as data:
        np.testing.assert_array_equal(wave, data["wavelength_nm"])
        np.testing.assert_array_equal(obs, data["observed"])
        stored_prediction = data["predicted"]
        np.testing.assert_array_equal(stored_prediction - obs, data["residual"])
    np.testing.assert_array_equal(wave, model.b.axis)
    model.b.set_observations(obs)

    u = np.array(summary["best"]["parameters"])
    residual, scaled = model.evaluate_local(u / backend.SCALE)
    prediction_error = np.max(np.abs(residual.reshape(obs.shape) + obs - stored_prediction))
    assert prediction_error < 1e-9
    singular = np.linalg.svd(scaled, compute_uv=False)
    expected = np.array(summary["best"]["scaled_Jacobian_singular_values"])
    np.testing.assert_allclose(singular, expected, rtol=1e-5, atol=0)
    jac = (scaled * (SCALES / backend.SCALE)).reshape(5, -1, 7)
    fine = []
    for i, step in enumerate(backend.FD / 2):
        shift = np.zeros(7)
        shift[i] = step
        values = model.predict(np.stack([u + shift, u - shift]))
        fine.append((values[0] - values[1]) * (SCALES[i] / (2 * step)))
    fine = np.stack(fine, axis=-1)
    fd_error = (np.linalg.norm((fine - jac).reshape(-1, 7), axis=0)
                / np.linalg.norm(jac.reshape(-1, 7), axis=0))
    assert np.max(fd_error) < 1e-5

    fisher = gram(jac)
    full = metrics(fisher)
    sd = np.array(full["sd"])
    # Numerical residual is model discrepancy. Scaling by its RMS is illustrative only.
    rms = float(np.sqrt(np.mean(residual**2)))
    geometry, films = [0, 1, 2], [3, 4, 5, 6]
    fgg = fisher[np.ix_(geometry, geometry)]
    fgf = fisher[np.ix_(geometry, films)]
    fff = fisher[np.ix_(films, films)]
    film_schur = fff - fgf.T @ np.linalg.solve(fgg, fgf)
    np.testing.assert_allclose(metrics(film_schur)["sd"], sd[films], rtol=1e-12)

    bands = [(200, 300), (300, 400), (400, 500), (500, 600)]
    masks = [(wave >= a) & ((wave < b) if b < 600 else (wave <= b)) for a, b in bands]
    band_f = np.stack([gram(jac[:, mask]) for mask in masks])
    channel_f = np.stack([gram(channel) for channel in jac])
    np.testing.assert_allclose(band_f.sum(0), fisher, atol=1e-9)
    np.testing.assert_allclose(channel_f.sum(0), fisher, atol=1e-9)

    def relative(matrix):
        row = metrics(matrix)
        if row["sd"] is not None:
            row["relative_sd"] = (np.array(row["sd"]) / sd).tolist()
        return {k: row.get(k) for k in ("rank", "condition", "relative_sd")}

    x_diff = (jac[2] - jac[1]) / np.sqrt(2)
    y_diff = (jac[4] - jac[3]) / np.sqrt(2)
    common = np.stack([jac[0], (jac[1] + jac[2]) / np.sqrt(2),
                       (jac[3] + jac[4]) / np.sqrt(2)])
    parity = np.stack([gram(common), gram(x_diff), gram(y_diff)])
    np.testing.assert_allclose(parity.sum(0), fisher, atol=1e-9)

    rho_checks = {}
    for rho in (0.5, 0.9):
        white = np.concatenate([jac[:, :1], (jac[:, 1:] - rho * jac[:, :-1]) /
                                np.sqrt(1 - rho**2)], axis=1)
        ar = metrics(gram(white))
        rho_checks[str(rho)] = {"corr": ar["corr"], "vif": ar["vif"],
                                "relative_sd": (np.array(ar["sd"]) / sd).tolist()}

    anchors = {}
    for index in (0, 3, 4, 5, 6):
        keep = [k for k in range(7) if k != index]
        fixed_sd = np.sqrt(np.diag(np.linalg.inv(fisher[np.ix_(keep, keep)])))
        anchors[NAMES[index]] = dict(zip((NAMES[k] for k in keep), (fixed_sd / sd[keep]).tolist()))

    min_mode = np.linalg.eigh(fisher)[1][:, 0]
    film_mode = np.linalg.eigh(film_schur)[1][:, 0]
    film_mode = film_mode * np.sign(film_mode[1])
    combined_mode = np.r_[-np.linalg.solve(fgg, fgf @ film_mode), film_mode]
    combined_mode /= combined_mode[4]
    # Keep all five channels in each band. Simulate dropping a band without reallocating exposure.
    data = {
        "parameters": u.tolist(), "scales_physical": SCALES.tolist(),
        "rms": rms, "sample_count": list(obs.shape), "prediction_max_error": prediction_error,
        "singular_relative_error": np.max(np.abs(singular / expected - 1)),
        "fd_relative_column_error": fd_error.tolist(), "fisher_per_unit_variance": fisher.tolist(),
        "full": full, "film_schur": film_schur.tolist(),
        "conditional_film_sd": metrics(fff)["sd"],
        "weakest_joint_mode": min_mode.tolist(),
        "weakest_film_mode_with_geometry_profiled_pss_one": combined_mode.tolist(),
        "illustrative_residual_scaled_sd": (sd * rms).tolist(),
        "band_diagonal_share": (np.diagonal(band_f, axis1=1, axis2=2) / np.diag(fisher)).tolist(),
        "band_only": {str(a): relative(block) for (a, _), block in zip(bands, band_f)},
        "band_drop": {str(a): relative(fisher - block) for (a, _), block in zip(bands, band_f)},
        "channel_diagonal_share": (np.diagonal(channel_f, axis1=1, axis2=2) / np.diag(fisher)).tolist(),
        "roi_subsets": {"/".join(ROI_NAMES[i] for i in indices): relative(channel_f[list(indices)].sum(0))
                        for size in (1, 3, 4, 5) for indices in combinations(range(5), size)},
        "parity_diagonal_share": (np.diagonal(parity, axis1=1, axis2=2) / np.diag(fisher)).tolist(),
        "known_parameter_relative_sd": anchors,
        "ar1_scenarios": rho_checks,
    }
    print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
```
