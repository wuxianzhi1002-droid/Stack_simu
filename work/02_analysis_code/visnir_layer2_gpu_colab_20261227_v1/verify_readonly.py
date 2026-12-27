import sys
sys.dont_write_bytecode = True

import argparse
import os
from pathlib import Path
from inputs import CODE, digest, read_json, tree


def prohibit_writes():
    mutations = {"os.mkdir", "os.rmdir", "os.remove", "os.rename", "os.link", "os.symlink",
                 "os.chmod", "os.truncate", "os.utime"}
    def audit(event, args):
        writing = event == "open" and bool(args[2] & (
            os.O_CREAT | os.O_TRUNC | os.O_APPEND | os.O_WRONLY | os.O_RDWR))
        if writing or event in mutations:
            raise PermissionError("Read-only verifier cannot write to disk")
    sys.addaudithook(audit)


def relative_inventory(out):
    return {Path(name).relative_to(out).as_posix(): item for name, item in tree([out]).items()
            if Path(name) != out / "manifest_sha256.json"}


def verify(out):
    manifest = read_json(out / "manifest_sha256.json")
    actual = relative_inventory(out)
    expected = manifest["results"]
    if actual != expected:
        diff = [p for p in sorted(set(actual) | set(expected)) if actual.get(p) != expected.get(p)]
        raise ValueError(f"Sealed result inventory mismatch: {diff[:20]}")
    for name, sha in manifest["code"].items():
        if digest(CODE / name) != sha:
            raise ValueError(f"Sealed source changed: {name}")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    prohibit_writes()
    print("Read-only verified", len(verify(args.out)["results"]))
