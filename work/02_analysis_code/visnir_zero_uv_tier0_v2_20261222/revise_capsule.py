"""Preserve the observer's initial capsule and authorize the documented policy correction."""
from public import *
from seal import OBS, ROLE_CODE, environment, stable, sha, file_match


def run():
    active=OUT/"capsule_public.json"
    seal_path=OUT/"observation_seal.json"
    immutable=OUT/"capsule_public_observer.json"
    obs_immutable=OUT/"observation_seal_observer.json"
    if immutable.exists():
        raise FileExistsError("Original observer capsule already preserved")
    old=read_json(active)
    old_seal=read_json(seal_path)
    file_match(active,old_seal["capsule_sha256"])
    for key,r in old_seal["records"].items():
        file_match(OBS/f"{key}.npz",r["npz"])
        file_match(OBS/f"{key}.json",r["diagnostic"])
    for name in ("observer.py","public.py","calibrated.py"):
        file_match(HERE/name,old["code"][name])
    file_match(HERE/"solver_initial.py",old["code"]["solver.py"])
    file_match(HERE/"seal_initial.py",old["code"]["seal.py"])
    file_match(HERE/"scorer_initial.py",old["code"]["scorer.py"])
    immutable.write_bytes(active.read_bytes())
    obs_immutable.write_bytes(seal_path.read_bytes())
    revised=dict(code={name:file_sha256(HERE/name) for name in ROLE_CODE},environment=environment(),
                 frozen_science_sha256=old["frozen_science_sha256"],review_attachment_sha256=old["review_attachment_sha256"])
    revised["run_id"]=sha(stable(revised))
    atomic_json(active,revised)
    atomic_json(seal_path,dict(old_seal,
        capsule_sha256=file_sha256(active),observer_initial_capsule_sha256=file_sha256(immutable),
        observer_initial_seal_sha256=file_sha256(obs_immutable),observer_run_id=old["run_id"],
        revision="Solver audit hook directory opener and lazy optical file capability repair. Immutable raw observations, plan, calibration and truth commitment carried forward."))
    print("Observer originals preserved; revised role capsule",revised["run_id"],flush=True)


if __name__=="__main__":
    run()
