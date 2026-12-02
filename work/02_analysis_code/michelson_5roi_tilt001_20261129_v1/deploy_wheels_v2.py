"""Check official wheel hashes locally, deploy the wheelhouse, and install offline."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import tarfile
from urllib.request import urlopen
import io

from prepare_run_v1 import HERE, ROOT

WHEELS = ROOT / "work/06_environment/tilt001_cuda124_20261129_v1/wheels"
REQUIREMENTS = HERE / "requirements_cuda124_v1.txt"

def audit_one(path):
    name, version = path.name.split("-")[:2]
    with urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=25) as response:
        metadata = json.load(response)
    record = next(item for item in metadata["urls"] if item["filename"] == path.name)
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if digest != record["digests"]["sha256"] or path.stat().st_size != record["size"]:
        raise ValueError(f"Official wheel byte/hash mismatch for {path.name}")
    return path, digest, record["size"]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ssh-config", required=True)
    p.add_argument("--alias", required=True)
    p.add_argument("--base", type=PurePosixPath, required=True)
    p.add_argument("--disk-uuid", required=True)
    args = p.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", args.alias) or args.alias.startswith("-"):
        p.error("Expected a configured SSH alias")
    if not args.base.is_absolute() or args.base == PurePosixPath("/") or ".." in args.base.parts:
        p.error("Expected an absolute data root")
    wheels = sorted(WHEELS.glob("*.whl"))
    names = {line.split("==")[0].replace("-", "_").lower(): line.split("==")[1]
             for line in REQUIREMENTS.read_text().splitlines() if line}
    selected = {path.name.split("-")[0].lower(): path.name.split("-")[1] for path in wheels}
    if selected != names or len(wheels) != len(names):
        raise ValueError("Wheelhouse does not match the pinned requirements")
    with ThreadPoolExecutor(max_workers=6) as pool:
        entries = list(pool.map(audit_one, wheels))
    sums = [f"{digest}  {path.name}\n" for path, digest, _ in entries]
    req = REQUIREMENTS.read_bytes()
    sums.append(f"{hashlib.sha256(req).hexdigest()}  {REQUIREMENTS.name}\n")
    payload = "".join(sums).encode()
    manifest = WHEELS.parent / "wheels.sha256"
    if manifest.exists():
        if manifest.read_bytes() != payload:
            raise ValueError("Wheel manifest changed")
    else:
        with manifest.open("xb") as f:
            f.write(payload)
    ssh = ["ssh", "-F", args.ssh_config, "-o", "BatchMode=yes", "-o",
           "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=12", "-o",
           "ServerAliveInterval=30", args.alias]
    directory = shlex.quote(str(args.base / "wheels_tilt001_cu124_v2"))
    environment = shlex.quote(str(args.base / "env_tilt001_cu124_v2"))
    base = shlex.quote(str(args.base))
    uuid = shlex.quote(args.disk_uuid)
    guard = f'set -eu; test "$(findmnt -n -o UUID -T {base})" = {uuid}; '
    cmd = f"{guard} umask 027; mkdir {directory}; cd {directory}; tar -kx -f -; sha256sum --quiet -c wheels.sha256"
    print(f"Validated {len(entries)} wheels, {sum(n for _, _, n in entries):,} bytes", flush=True)
    with subprocess.Popen([*ssh, cmd], stdin=subprocess.PIPE) as proc:
        try:
            with tarfile.open(fileobj=proc.stdin, mode="w|", bufsize=1 << 20) as archive:
                for path, _, size in entries:
                    archive.add(path, arcname=path.name, recursive=False)
                    print(f"Streamed {path.name} ({size:,} bytes)", flush=True)
                archive.add(REQUIREMENTS, arcname=REQUIREMENTS.name, recursive=False)
                entry = tarfile.TarInfo("wheels.sha256")
                entry.size = len(payload)
                archive.addfile(entry, io.BytesIO(payload))
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"Wheel transfer or checksum exited {proc.returncode}")
    installer = (HERE / "bootstrap_offline_v2.sh").read_bytes()
    subprocess.run([*ssh, f"{guard} exec bash -s -- {environment} {directory}"],
                   input=installer, check=True)
    print(f"Offline environment verified: {environment}/venv/bin/python", flush=True)

if __name__ == "__main__":
    main()
