import sys
sys.dont_write_bytecode = True

import argparse
import hashlib
import json
from pathlib import Path
from inputs import OUTPUT, atomic_json, digest, np, read_json, verify_commitment
from design_n200 import MASTER_SEED, STRATA, plan, public_specimens
from fit import bounds


def generate(out):
    if (out / "truth_commitment.json").exists():
        return verify_commitment(out)
    if any((out / name).exists() for name in ("observations", "fits")):
        raise RuntimeError("Cannot precommit truth after observation or fitting")
    specimens = public_specimens()
    truth_stream, prior_stream, nonce_stream = np.random.SeedSequence(MASTER_SEED).spawn(3)
    rng, prior_rng, nonce = (np.random.default_rng(stream) for stream in (truth_stream, prior_stream, nonce_stream))
    truth, prior = {}, {}
    for sid, record in specimens.items():
        group, j = record["stratum"], record["stratum_index"]
        mean = np.array(record["public_recipe_nm"])
        low, high = bounds(mean)
        films = rng.uniform(np.maximum(low[3:7]+1, mean-5), np.minimum(high[3:7]-1, mean+5))
        gap, tilt, dz = rng.uniform(92, 108), rng.uniform(-.009, .009, size=2), rng.uniform(-5, 5)
        if group == STRATA[1][0]:
            if j % 3 != 1:
                gap = rng.uniform(90.02, 91) if j % 2 == 0 else rng.uniform(109, 109.98)
            if j % 3 != 0:
                layer = (j // 2) % 4
                margin = rng.uniform(.3, 1.0)
                films[layer] = low[3+layer]+margin if j % 2 == 0 else high[3+layer]-margin
        elif group == STRATA[2][0]:
            tilt = rng.choice([-1., 1.], size=2)*rng.uniform(.01, .015, size=2)
            dz = rng.choice([-1., 1.])*rng.uniform(7, 9.6)
        elif group == STRATA[3][0]:
            films = np.maximum(low[3:7]+.3, mean+rng.uniform(-2, 2, size=4))
        truth[sid] = np.r_[gap, tilt, films, dz].tolist()
        prior[sid] = (films+prior_rng.normal(0, 2, size=4)).tolist()
    data = {
        "private/truth.json": {"specimens": truth, "nonce": nonce.bytes(32).hex(), "master_seed": MASTER_SEED},
        "public_prior.json": {"sigma_nm": 2., "centers_nm": prior},
        "public_plan.json": {"specimens": specimens, "rows": plan(specimens)},
    }
    for name, content in data.items():
        path = out / name
        if path.exists():
            if read_json(path) != content:
                raise RuntimeError(f"Conflicting preregistration file: {name}")
        else:
            atomic_json(path, content, exclusive=True)
    lock = {"files": {name: digest(out / name) for name in data}}
    atomic_json(out / "truth_commitment.json", lock, exclusive=True)
    return lock



if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(json.dumps(generate(args.out)))
