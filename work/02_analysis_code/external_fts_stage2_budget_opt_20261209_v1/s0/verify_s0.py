"""Independently recompute the S0 artifact and freeze comparison fingerprints."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import ROOT, OUT, read, digest

RESULT = OUT / "s0_20261210"

def main():
    current = read(RESULT / "phase1_manifest.json")
    before = read(RESULT / "frozen_before.json")
    after = read(RESULT / "frozen_after.json")
    derived = {name: {"before": before.get(name), "after": after.get(name)}
               for name in sorted(before.keys() | after.keys()) if before.get(name) != after.get(name)}
    assert len(before) == current["frozen_files_before"]
    assert len(after) == current["frozen_files_after"]
    assert derived == current["difference"]
    for name, expected in current["artifacts"].items():
        assert digest(ROOT / name) == expected, name
    old = read(OUT / "phase1_manifest.json")
    for name, expected in old["artifacts"].items():
        assert digest(ROOT / name) == expected, f"Historical evidence changed: {name}"
    for relative_path, expected in current["critical_inputs"].items():
        path = OUT.parent / relative_path
        name = path.relative_to(ROOT).as_posix()
        assert before[name] == after[name] == digest(path) == expected
    seal = read(RESULT / "blind_seal.json")
    for name, expected in seal["checkpoints"].items():
        assert digest(RESULT / "checkpoints" / name) == expected
    timing = read(RESULT / "s0_timing_and_estimates.json")
    assert timing["completed_fit_pairs"] == 40 and timing["peak_fit_concurrency"] == 6
    print(f"Verified {len(current['artifacts'])} S0 artifacts and {len(old['artifacts'])} preserved qualification artifacts.")
    print(f"Frozen differences ({len(derived)}): {derived}")
    if derived:
        raise RuntimeError("Frozen inputs changed within the S0 run")

if __name__ == "__main__":
    main()

