"""Authorize documented solver/calibrated capsule revision while preserving observer originals."""
from public import *
from seal import OBS, ROLE_CODE, environment, stable, sha, file_match


def run():
    active=OUT/"capsule_public.json"
    seal_path=OUT/"observation_seal.json"
    immutable=OUT/"capsule_public_observer.json"
    obs_immutable=OUT/"observation_seal_observer.json"
    assert immutable.exists() and obs_immutable.exists(), "Observer originals must already be preserved"
    orig_cap=read_json(immutable)
    orig_seal=read_json(obs_immutable)
    file_match(immutable,orig_seal["capsule_sha256"])
    # Verify observer.py and all raw observations/plan/calibration/truth commitment remain 100% untouched
    file_match(HERE/"observer.py",orig_cap["code"]["observer.py"])
    file_match(HERE/"public.py",orig_cap["code"]["public.py"])
    file_match(OUT/"plan_public.json",orig_seal["plan_sha256"])
    file_match(OUT/"calibration_public.json",orig_seal["calibration_sha256"])
    for key,r in orig_seal["records"].items():
        file_match(OBS/f"{key}.npz",r["npz"])
        file_match(OBS/f"{key}.json",r["diagnostic"])
    revised=dict(
        code={name:file_sha256(HERE/name) for name in ROLE_CODE},
        environment=environment(),
        frozen_science_sha256=orig_cap["frozen_science_sha256"],
        review_attachment_sha256=orig_cap["review_attachment_sha256"],
    )
    revised["run_id"]=sha(stable(revised))
    atomic_json(active,revised)
    atomic_json(seal_path,dict(
        orig_seal,
        capsule_sha256=file_sha256(active),
        observer_initial_capsule_sha256=file_sha256(immutable),
        observer_initial_seal_sha256=file_sha256(obs_immutable),
        observer_run_id=orig_cap["run_id"],
        revision=(
            "V2-rev2: (1) Fixed calibrated.py Chebyshev sub-panel width <= 0.32 nm within +/-1.05 nm "
            "so 4b/5a span<=1 nm kernels converge to ~1e-13 (resolving 2.66e-4 quadrature error); "
            "(2) Added public residual-triggered enhanced multi-start restarts, 16 mixed public film-box "
            "corners, sharded execution preserving per-process audit hook, and explicit DE-vs-TRF breakdown "
            "in fit_seal.json. Observer code, raw frames, plan, calibration and truth commitment unchanged."
        ),
    ))
    print("Updated capsule run_id:", revised["run_id"], flush=True)


if __name__=="__main__":
    run()
