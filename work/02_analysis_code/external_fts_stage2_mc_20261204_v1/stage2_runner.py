"""Build blind observations and commit one atomic checkpoint per case."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True

import numpy as np

from stage2_noise_generator import Acquisition, OUT, CODE, WORKPOINT, cases, case
from stage2_blind_solver import solve
from fit_seven_v1 import OBSERVATION, GEOMETRY, INSTRUMENT, hash_file


def atomic_bytes(path, content):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        temp = Path(stream.name)
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path, record):
    atomic_bytes(path,(json.dumps(record,indent=2,allow_nan=False)+"\n").encode())


def fingerprint():
    sources = [WORKPOINT, OBSERVATION, GEOMETRY, INSTRUMENT, Path(__file__)]
    for name in ("stage2_noise_generator", "stage2_blind_solver",
                 "physics_chain", "stage1_bias_sweep", "stage1_random_covariance",
                 "fit_seven_de_v3", "fit_seven_v1"):
        sources.append(Path(sys.modules[name].__file__))
    from physics_chain import FIT_DE03_JSON, EQ99X_CSV
    sources.extend((FIT_DE03_JSON,EQ99X_CSV))
    return hashlib.sha256("".join(hash_file(p) for p in sources).encode()).hexdigest()


def init_worker():
    global acquisition
    acquisition = Acquisition()


def finite_fit(obs, fit):
    from fit_seven_v1 import PointModel, projection, refine, read_reference
    b = acquisition.bundle
    spline, slow_opd, knots, _ = read_reference()
    ratio, _, mask, _ = obs
    project, match = projection(8,b["opd_m"],(b["ref_ac"],b["ref_spec"]),mask,
                                (knots,spline,slow_opd),
                                (b["internal_nm"],b["electron_weight"]),b["geometry"])
    model = PointModel(b["wave_valid"],b["geometry"])
    # Convert Stage 2 point-calibrated observations to the finite baseline.
    finite_obs = ratio + project(b["theta_opt"]) - acquisition.nominal
    result,_ = refine(project,model,fit["theta_wls"],finite_obs,np.ones(mask.sum(),dtype=bool))
    return dict(fit=result,reference_match=match)


def execute(spec, signature, audit=False):
    observations, diagnostics = acquisition.generate(spec)
    source = OUT/"checkpoints"/(spec["case_id"]+".json")
    if audit:
        original = json.loads(source.read_text(encoding="utf-8"))
        if original["signature"] != signature or original["case"] != spec:
            raise ValueError(f"Stale source checkpoint {source}")
        source_hash = hash_file(source)
        audits = {fit["estimator_mode"]: finite_fit(obs,fit)
                  for obs,fit in zip(observations,original["fits"],strict=True)}
        atomic_json(OUT/"finite_audit"/source.name,dict(
            case_id=spec["case_id"],checkpoint_sha256=source_hash,estimators=audits))
        return
    fits = [solve(*obs,scratch=OUT) for obs in observations]
    atomic_json(source,dict(case=spec,signature=signature,fits=fits,diagnostics=diagnostics))
    print(spec["case_id"],[round(fit["seconds"],3) for fit in fits],flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch",required=True,choices=(
        "mc1","mc2","mc3","mc4","finite_audit","smoke","zero","benchmark"))
    parser.add_argument("--workers",type=int,default=1)
    parser.add_argument("--resume",action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    if args.batch in ("zero","benchmark"):
        init_worker()
        zero = args.batch=="zero"
        obs,_ = acquisition.generate(case(args.batch,0,factor="E1"),zero=zero)
        report = solve(*obs[0],scratch=OUT)
        if zero:
            gap = acquisition.bundle["theta_opt"][0]
            report["abs_dL_nm"] = {name: abs(report[name][0]-gap)*1000
                                   for name in ("theta_ols","theta_wls")}
        atomic_json(OUT/(args.batch+".json"),report)
        print(args.batch,report["seconds"],report.get("abs_dL_nm"),flush=True)
        if zero and max(report["abs_dL_nm"].values()) >= .05:
            raise RuntimeError("Zero-noise gap closure failed")
        return
    started = perf_counter()
    signature = fingerprint()
    audit = args.batch=="finite_audit"
    pending = []
    for spec in cases(args.batch):
        name = spec["case_id"]+".json"
        source = OUT/"checkpoints"/name
        path = OUT/("finite_audit" if audit else "checkpoints")/name
        if path.exists():
            if not args.resume:
                raise FileExistsError(f"Use --resume for {path}")
            record = json.loads(path.read_text(encoding="utf-8"))
            valid = (record["checkpoint_sha256"]==hash_file(source) if audit else
                     record["signature"]==signature and record["case"]==spec)
            if not valid:
                raise ValueError(f"Stale checkpoint {path}")
        else:
            pending.append(spec)
    with ProcessPoolExecutor(max_workers=args.workers,initializer=init_worker) as pool:
        futures = [pool.submit(execute,spec,signature,audit) for spec in pending]
        for future in futures:
            future.result()
    print(f"{args.batch}: {len(pending)} new cases in {perf_counter()-started:.3f} s")


if __name__ == "__main__":
    main()

