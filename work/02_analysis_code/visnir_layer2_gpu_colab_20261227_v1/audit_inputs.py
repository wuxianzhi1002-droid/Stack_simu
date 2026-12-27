import sys
sys.dont_write_bytecode = True

import argparse
from pathlib import Path

from inputs import CODE, OUTPUT, atomic_json, protection_snapshot, read_json

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("--out", type=Path, default=OUTPUT)
    args = parser.parse_args()
    phase, out = args.phase, args.out
    paths = protection_snapshot()
    atomic_json(out / f"protected_{phase}.json", paths)
    if phase == "after":
        before = read_json(out / "protected_before.json")
        delta = [name for name in sorted(set(before) | set(paths)) if before.get(name) != paths.get(name)]
        caches = [p.as_posix() for root in (CODE, OUTPUT) for p in root.rglob("*")
                  if p.name == "__pycache__" or p.suffix in (".pyc", ".nbi", ".nbc")]
        atomic_json(out / "protected_check.json", {"files": len(paths), "changed": delta, "cache_artifacts": caches})
        if delta or caches:
            raise SystemExit(1)
    print(phase, len(paths))
