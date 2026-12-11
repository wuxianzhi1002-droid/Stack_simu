"""Independent v1 reconstruction from frozen JSON and source, without importing v1."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261204_v1"


def unit(vector):
    return vector / np.linalg.norm(vector)


def segment_closest(a, b, c, d):
    """Exact active-set solution over [0, 1]², including parallel segments."""
    u, v = b - a, d - c
    delta = a - c
    u2, v2 = u @ u, v @ v
    candidates = [
        (0, np.clip(v @ delta / v2, 0, 1)),
        (1, np.clip(v @ (delta + u) / v2, 0, 1)),
        (np.clip(-u @ delta / u2, 0, 1), 0),
        (np.clip(u @ (v - delta) / u2, 0, 1), 1),
    ]
    matrix = np.column_stack((u, -v))
    pair, _, rank, _ = np.linalg.lstsq(matrix, -delta, rcond=None)
    if rank == 2 and np.all((0 <= pair) & (pair <= 1)):
        candidates.append(pair)
    s, t = min(candidates, key=lambda st: np.linalg.norm(delta + st[0] * u - st[1] * v))
    first, second = a + s * u, c + t * v
    return float(np.linalg.norm(first - second)), first, second


def calculate():
    k, r = [
        {key: np.asarray(value) if isinstance(value, list) else value
         for key, value in json.loads((OLD / file).read_text(encoding="utf-8"))["geometry"].items()}
        for file in ("kohler_verification.json", "return_fts_verification.json")
    ]
    efl = 406.4
    ca = np.sqrt(0.5)
    fp, xp = efl * (1 + ca) / 2, efl * ca
    z = k["d_in2"]
    x = unit((-k["d_out2"] - ca * z) / ca)
    y = np.cross(z, x)
    # Z(patch + u*x + v*y + sag_delta*z) is linear plus isotropic quadratic.
    linear = np.array([x[2] - z[2] * xp / (2 * fp), y[2]])
    quadratic = -z[2] / (4 * fp)
    g = np.linalg.norm(linear)

    def oap_zmax(radius):
        rho = min(radius, -g / (2 * quadratic)) if quadratic < 0 else radius
        return float(k["p_oap2"][2] + rho * g + quadratic * rho**2)

    def mirror_zmax(radius):
        return float(k["p_m_illum"][2] + radius * np.linalg.norm(k["n_m_illum"][:2]))

    a, b, c, d = [r[name] for name in ("p_oap5", "p_det", "p_oap4", "p_bs2_front")]
    distance, on_detector_segment, on_oap4_segment = segment_closest(a, b, c, d)
    direction = d - c
    near_detector = c + np.clip((b - c) @ direction / (direction @ direction), 0, 1) * direction
    return {
        "OAP2": {"center_mm": k["p_oap2"].tolist(), "z_max_clear_mm": oap_zmax(22.86),
                 "z_max_outer_mm": oap_zmax(25.4)},
        "M_illum": {"trace_radius_mm": 12.7, "v1_clearance_table_radius_mm": 6.35,
                    "z_max_trace_mm": mirror_zmax(12.7), "z_max_table_mm": mirror_zmax(6.35)},
        "crossing": {"distance_mm": distance, "point_detector_leg_mm": on_detector_segment.tolist(),
                     "point_oap4_leg_mm": on_oap4_segment.tolist(),
                     "detector_to_oap4_axis_mm": float(np.linalg.norm(b - near_detector)),
                     "crossing_to_detector_mm": float(np.linalg.norm(b - on_detector_segment))},
    }


if __name__ == "__main__":
    output = ROOT / "work/04_results_and_datasets/external_fts_high_throughput_optiland_20261208_v2"
    output.mkdir(parents=True, exist_ok=True)
    result = json.dumps(calculate(), indent=2)
    (output / "v1_read_only_audit.json").write_text(result + "\n", encoding="utf-8")
    print(result)
