"""Deploy the verified allowlist or provision its isolated CUDA environment over SSH."""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import subprocess
import tarfile

from prepare_run_v1 import HERE, ROOT, RUN, load, verified_files

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("environment", "payload"))
    parser.add_argument("--ssh-config", required=True)
    parser.add_argument("--alias", required=True)
    parser.add_argument("--target", type=PurePosixPath, required=True)
    parser.add_argument("--disk-uuid", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9._-]+", args.alias) or args.alias.startswith("-"):
        parser.error("Expected a configured SSH alias")
    if args.target.parent == PurePosixPath("/") or not args.target.is_absolute() or ".." in args.target.parts:
        parser.error("An isolated absolute child directory is required")
    ssh = ["ssh", "-F", args.ssh_config, "-o", "BatchMode=yes", "-o",
           "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=10", "-o",
           "ServerAliveInterval=30", "-o", "ServerAliveCountMax=3", args.alias]
    parent = shlex.quote(str(args.target.parent))
    destination = shlex.quote(str(args.target))
    uuid = shlex.quote(args.disk_uuid)
    guard = f'set -eu; test "$(findmnt -n -o UUID -T {parent})" = {uuid}; '
    if args.stage == "environment":
        script = (HERE / "bootstrap_cuda124_v1.sh").read_bytes()
        subprocess.run([*ssh, f"{guard} exec bash -s -- {destination}"], input=script, check=True)
        return
    manifest = load(ROOT / RUN / "manifest.json")
    files = list(verified_files(manifest))
    command = f"{guard} umask 027; mkdir {destination}; cd {destination}; tar -kx -f -; sha256sum --quiet -c payload.sha256"
    with subprocess.Popen([*ssh, command], stdin=subprocess.PIPE) as proc:
        try:
            total = 0
            shown = 0
            with tarfile.open(fileobj=proc.stdin, mode="w|", bufsize=1 << 20) as archive:
                for name, source in files:
                    archive.add(source, arcname=name, recursive=False)
                    total += manifest["files"][name]["bytes"]
                    if total - shown >= 128 * (1 << 20):
                        print(f"Streamed {total:,} of {manifest['payload_bytes']:,} bytes", flush=True)
                        shown = total
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"Remote transfer or checksum failed ({proc.returncode})")
    print(json.dumps({"status": "verified", "files": len(files),
                      "bytes": total, "remote_root": str(args.target)}))

if __name__ == "__main__":
    main()
