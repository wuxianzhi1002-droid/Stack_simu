import sys
sys.dont_write_bytecode = True

import argparse
import io
import json
from pathlib import Path
import tarfile

from inputs import CODE, OUTPUT, digest, read_json, run_input_snapshot


def stage_bundle(destination):
    inputs = run_input_snapshot()
    reference = OUTPUT / "cpu_reference_g0.json"
    if not read_json(reference)["pass"]:
        raise RuntimeError("CPU G0 reference has a failed gate")
    files = sorted({*(Path(p) for p in inputs), reference, *(p for p in CODE.rglob("*") if p.is_file())})
    if any(p.suffix in (".pyc", ".nbi", ".nbc") or "__pycache__" in p.parts for p in files):
        raise ValueError("Input bundle contains a cache artifact")
    manifest = {p.as_posix(): digest(p) for p in files}
    with destination.open("xb") as stream, tarfile.open(fileobj=stream, mode="w:gz") as archive:
        for path in files:
            archive.add(path, arcname=path.as_posix(), recursive=False)
        raw = json.dumps(manifest, sort_keys=True).encode()
        entry = tarfile.TarInfo("layer2_transport_sha256.json")
        entry.size = len(raw)
        archive.addfile(entry, io.BytesIO(raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("destination", type=Path)
    destination = parser.parse_args().destination
    stage_bundle(destination)
    print(destination.as_posix(), digest(destination))
