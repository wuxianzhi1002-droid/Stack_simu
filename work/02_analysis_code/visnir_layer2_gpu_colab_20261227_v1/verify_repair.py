import sys
sys.dont_write_bytecode = True

import os
from tempfile import NamedTemporaryFile
from inputs import (CODE, OUTPUT, atomic_json, digest, protection_snapshot, read_json, tree)
from verify_readonly import verify

SMOKE = OUTPUT / "g1_cpu_smoke/final"
BASELINE = OUTPUT / "cpu_reference_g0.json"
ARCHIVE = OUTPUT / "g0_pre_fix"
FINAL_REFERENCE = OUTPUT / "g0_repair_final" / BASELINE.name


def publish_reference():
    candidate = read_json(FINAL_REFERENCE)
    for route in ("4b", "5a"):
        end = candidate["routes"][route]["end_to_end"]
        if end["truth_observation_and_score_only"][0] != 104.53 or len(end["local_runs"]) < 4:
            raise ValueError("Final G0 does not contain the prescribed blind search")
    original = ARCHIVE / BASELINE.name
    original_lock = read_json(ARCHIVE / "before_repair.json")["original_g0"]
    if tree([original])[original.as_posix()] != original_lock[original.as_posix()]:
        raise ValueError("Archived original G0 changed")
    if BASELINE.exists() and digest(BASELINE) not in (digest(original), digest(FINAL_REFERENCE)):
        intermediate = ARCHIVE / "intermediate_cpu_reference_g0.json"
        if not intermediate.exists():
            with intermediate.open("xb") as stream:
                stream.write(BASELINE.read_bytes())
        elif digest(intermediate) != digest(BASELINE):
            raise ValueError("Unrecognized intermediate G0 reference")
    with NamedTemporaryFile(dir=BASELINE.parent, delete=False) as stream:
        temp = stream.name
        stream.write(FINAL_REFERENCE.read_bytes())
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, BASELINE)


def audit_repair():
    before = read_json(ARCHIVE / "before_repair.json")
    old_sample = tree([OUTPUT / "g1_cpu_sample"])
    baseline = tree([ARCHIVE / BASELINE.name])
    protected = protection_snapshot()
    protected_before = read_json(OUTPUT / "protected_before.json")
    protected_delta = sorted(k for k in protected.keys() | protected_before.keys()
                             if protected.get(k) != protected_before.get(k))
    verified = verify(SMOKE)
    caches = [p.as_posix() for root in (CODE, OUTPUT) for p in root.rglob("*")
              if p.name == "__pycache__" or p.suffix in (".pyc", ".nbi", ".nbc")]
    old_sample_matches = old_sample == before["old_sample"]
    old_baseline_matches = all(value == before["original_g0"][path] for path, value in baseline.items())
    report = {"protected_files": len(protected), "protected_changes": protected_delta,
              "old_sample_file_count": len(old_sample), "old_sample_unchanged": old_sample_matches,
              "old_g0_unchanged": old_baseline_matches, "old_g0_sha256": digest(ARCHIVE / BASELINE.name),
              "new_g0_sha256": digest(BASELINE), "new_g0_pass": read_json(BASELINE)["pass"],
              "new_smoke_manifest_sha256": digest(SMOKE / "manifest_sha256.json"),
              "new_smoke_sealed_files": len(verified["results"]),
              "new_smoke_gate": read_json(SMOKE / "smoke_gate.json"), "cache_artifacts": caches}
    atomic_json(OUTPUT / "repair_checks.json", report)
    if not (old_sample_matches and old_baseline_matches and not protected_delta and not caches):
        raise ValueError("Preservation or cache check failed")
    print("Protected", len(protected), "| old sample", len(old_sample), "| new manifest", len(verified["results"]))


if __name__ == "__main__":
    if sys.argv[1:] == ["--publish-g0"]:
        publish_reference()
    elif not sys.argv[1:]:
        audit_repair()
    else:
        raise SystemExit("Use --publish-g0 or no arguments")
