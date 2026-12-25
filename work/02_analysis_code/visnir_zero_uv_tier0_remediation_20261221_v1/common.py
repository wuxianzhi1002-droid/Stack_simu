"""Shared frozen optical inputs, public acquisition settings and file I/O."""
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[name] = "1"

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAG = HERE.name
OUT = ROOT / "work/04_results_and_datasets" / TAG
OLD = HERE.parent / "visnir_prior_commercial_laser_20261221_v1"
OLD_OUT = OUT.parent / OLD.name
REPORT = ROOT / "wiki/04_Experiments/VisNIR_ZeroUV_Tier0_Remediation_20261221_v1.md"
OLD_REPORT = REPORT.with_name("VisNIR_WideSlit_PriorSweep_CommercialLaser_20261221_v1.md")
REVIEW = Path("C:/Users/wuxianzhi/AppData/Roaming/orca/agent-session-attachments/2fe6a60c-48da-4173-bb3f-2c8603ec000b/visnir_independent_review_53afc99916c3.md")
sys.path.insert(0, str(OLD))

import numpy as np
from scipy.special import expit
from common_unified import (BOUNDS_HI_4 as HI, BOUNDS_LO_4 as LO, RECIPES_4, SCALE_8P as SCALE,
    UnifiedCavityModel, atomic_json, cb4, file_sha256, pb, read_json, write_csv)

META_P = ("L0_um", "beta_x_deg", "beta_y_deg", "PMMA_nm", "PSS_nm", "SOC_nm", "TiO2_nm", "dz_arm_um")
NOMINAL = np.r_[100., 0., 0., RECIPES_4[0], 0.]
SEED = 2026122107
LP_LO, LP_HI = 390., 408.
GEOM = pb.geometry()
Q_E = cb4.Q_E
HC = 6.62607015e-34 * 299792458.


def longpass(w):
    """Synthetic 400 nm edge: 1e-4 through 390, 0.5 of passband at 400, 0.95 from 408."""
    return np.interp(w, [LP_LO, 398, 400, 402, LP_HI], [1e-4, .076, .475, .874, .95])


def path_transmission(centers, k, w):
    edges = (centers[1:] + centers[:-1]) / 2
    scale = .02 * edges / (2 * np.log(9.))
    t = np.prod(.97 * expit((np.asarray(w)[..., None] - edges[:k]) / scale[:k]), axis=-1)
    if k < len(edges):
        t *= .99 * expit((edges[k] - w) / scale[k])
    return t


def opd(w, route):
    if route == "4b":
        return np.broadcast_to(154. * np.arange(6), (len(w), 6)).copy()
    return w[:, None] * np.arange(4) / 4.


def design_matrix(w, delays):
    phase = 2 * np.pi * delays / w[:, None]
    return np.stack([np.ones_like(phase), np.cos(phase), np.sin(phase)], axis=-1)


def optical(w):
    return UnifiedCavityModel(w, GEOM, stack="four", material="II")


def rf_fold(w, field, variant=0.):
    phase = np.exp(4j * np.pi * pb.glass_ii(w) * 3e6 / w)
    r = -np.sqrt(.005) * (1 + variant * (.6 + (w - 650.) / 500.))
    r = r * np.exp(1j * variant * (w - 405.) / 500.)
    return (r / phase + (1 - np.abs(r)**2) * field / (1 + r * field * phase)) / .995


def freeze(stage):
    reference = read_json(OLD_OUT / "frozen_input_hashes.json")["before"]
    old_manifest = read_json(OLD_OUT / "manifest_sha256.json")
    # Historical manifest hashes are independently checked in report generation.
    registry = {"wiki/log.md", "wiki/sources.md", "wiki/05_CodeNotes/Analysis_Code_Function_Index.md"}
    keys = sorted(set(reference) | {str(p.relative_to(ROOT)).replace("\\", "/") for p in (
        OLD_REPORT, OLD_OUT / "manifest_sha256.json", OLD_OUT / "frozen_input_hashes.json",
        OLD_OUT / "m1_m3_designs.json", OLD / "common_unified.py", OLD / "m1_design_and_gates.py",
        OLD / "generate_figures_and_audit.py", OLD / "REPRODUCE.md")})
    scientific = {k: file_sha256(ROOT / k) for k in keys if k not in registry}
    shared = {k: file_sha256(ROOT / k) for k in sorted(registry)}
    external = {"independent_review": file_sha256(REVIEW)}
    path = OUT / "scientific_frozen_inputs.json"
    old_match = {"scientific_different": [k for k in scientific if k in reference and scientific[k] != reference[k]],
                 "shared_different": [k for k in shared if k in reference and shared[k] != reference[k]]}
    snapshot = {"scientific": scientific, "shared_wiki_registry": shared, "external": external,
                "historical_comparison": old_match}
    if stage == "before":
        if path.exists():
            old = read_json(path)
            assert scientific == old["before"]["scientific"] and external == old["before"]["external"]
            return
        atomic_json(path, {"before": snapshot})
    else:
        old = read_json(path)
        old["after"] = snapshot
        old["scientific_equal"] = old["before"]["scientific"] == scientific and old["before"]["external"] == external
        old["shared_equal"] = old["before"]["shared_wiki_registry"] == shared
        atomic_json(path, old)
        assert old["scientific_equal"]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    freeze(sys.argv[1])
