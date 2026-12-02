"""Collect one completed, quiescent 0.01 degree run and verify remote SHA-256."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import tarfile

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ssh-config", required=True)
    p.add_argument("--alias", required=True)
    p.add_argument("--remote-root", type=PurePosixPath, required=True)
    p.add_argument("--disk-uuid", required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", args.alias) or args.alias.startswith("-"):
        p.error("Expected a configured SSH alias")
    if not args.remote_root.is_absolute() or args.remote_root.name != "michelson_5roi_tilt001_20261129_v1":
        p.error("Expected the exact isolated 0.01 degree run root")
    ssh = ["ssh", "-F", args.ssh_config, "-o", "BatchMode=yes", "-o",
           "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=12", "-o",
           "ServerAliveInterval=30", args.alias]
    root = shlex.quote(str(args.remote_root))
    uid = shlex.quote(args.disk_uuid)
    lock = shlex.quote(str(args.remote_root / 'logs/full_run.lock'))
    guard = (
        f'set -eu; cd {root}; test "$(findmnt -n -o UUID -T .)" = {uid}; '
        'test "$(cat logs/payload_production.exit)" = 0; '
        'test -s output/guard_filon_correction_01/data.npz; '
        'flock -s -n 9; '
    )
    listing = ('(find output logs -type f -print0; printf "%s\\0" payload.sha256) '
               '| sort -z | xargs -0 sha256sum')
    hashes = subprocess.check_output([*ssh, f'({guard} {listing}) 9<{lock}'])
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "remote_sha256.txt").write_bytes(hashes)
    command = f"({guard} tar -cf - -- output logs payload.sha256) 9<{lock}"
    with subprocess.Popen([*ssh, command], stdout=subprocess.PIPE) as proc:
        try:
            with tarfile.open(fileobj=proc.stdout, mode="r|") as package:
                for unit in package:
                    path = PurePosixPath(unit.name)
                    if (path.is_absolute() or ".." in path.parts or
                        path.parts[0] not in {"output", "logs", "payload.sha256"} or
                        not (unit.isfile() or unit.isdir())):
                        raise ValueError(f"Unexpected archive member {unit.name}")
                    package.extract(unit, path=args.output, filter="data")
        finally:
            proc.stdout.close()
        if proc.wait():
            raise RuntimeError(f"Remote tar exited {proc.returncode}")
    files = {}
    for line in hashes.decode().splitlines():
        digest, name = line.split("  ", 1)
        if sha(args.output / name) != digest:
            raise ValueError(f"Remote/local SHA-256 mismatch: {name}")
        files[name] = digest
    report = {"remote_root": str(args.remote_root), "disk_uuid": args.disk_uuid,
              "files": len(files), "manifest_sha256": sha(args.output / "remote_sha256.txt")}
    (args.output / "collection.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))

if __name__ == "__main__":
    main()
