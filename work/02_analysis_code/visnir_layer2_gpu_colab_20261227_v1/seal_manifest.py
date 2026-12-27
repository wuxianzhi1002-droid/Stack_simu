import sys
sys.dont_write_bytecode = True

import argparse
from pathlib import Path
from inputs import CODE, atomic_json, digest, read_json, run_input_snapshot
from verify_readonly import relative_inventory, verify


def seal(out, sample):
    dest = out / "manifest_sha256.json"
    if dest.exists():
        raise FileExistsError(dest)
    inputs = run_input_snapshot()
    summary = read_json(out / "summary.json")
    if sample:
        if summary["scored_fits"] != sample:
            raise ValueError(f"CPU sample must contain {sample} scored cases")
    elif summary["scored_fits"] != summary["scheduled_fits"]:
        raise ValueError("Cannot seal an incomplete production schedule")
    files = {p.relative_to(CODE).as_posix(): digest(p) for p in CODE.rglob("*")
             if p.is_file() and p.suffix != ".pyc" and "__pycache__" not in p.parts}
    atomic_json(dest, {"results": relative_inventory(out), "code": files, "inputs": inputs,
                       "scope": {2: "cpu_sample_two", 4: "cpu_smoke_four", 0: "production"}[sample]}, exclusive=True)
    verify(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    samples = parser.add_mutually_exclusive_group()
    samples.add_argument("--sample-two", action="store_true")
    samples.add_argument("--sample-smoke", action="store_true")
    args = parser.parse_args()
    seal(args.out, 4 if args.sample_smoke else 2 if args.sample_two else 0)
