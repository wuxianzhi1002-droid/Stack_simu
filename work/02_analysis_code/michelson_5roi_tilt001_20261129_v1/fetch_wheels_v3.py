"""Fetch pinned PyPI wheels for the Linux GPU with per-file resumable range requests."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import re
from pathlib import Path
import time
import sys
from urllib.request import Request, urlopen

from prepare_run_v1 import HERE, ROOT

CACHE = ROOT / "work/06_environment/tilt001_cuda124_20261129_v1/wheels"
REQ = HERE / "requirements_cuda124_v1.txt"
CHUNK = 32 << 20

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def select(name, version):
    with urlopen(f"https://pypi.org/pypi/{name}/{version}/json", timeout=25) as response:
        records = json.load(response)["urls"]
    matches = []
    for row in records:
        fn = row["filename"]
        if not fn.endswith(".whl") or row["yanked"]:
            continue
        if fn.endswith("-py3-none-any.whl"):
            matches.append(row)
        elif ("manylinux" in fn and "x86_64" in fn
              and ("-cp310-cp310-" in fn or "-py3-none-" in fn)
              and all(int(n) <= 35 for n in re.findall(r"manylinux_2_(\d+)", fn))):
            matches.append(row)
    if name == "fastrlock":
        matches = [row for row in matches if ".manylinux_2_28_x86_64.whl" in row["filename"]]
    if len(matches) != 1:
        raise ValueError(f"Expected one wheel for {name}=={version}: {[x['filename'] for x in matches]}")
    return matches[0]

def fetch(item):
    name, version = item.split("==")
    spec = select(name, version)
    target = CACHE / spec["filename"]
    partial = target.with_suffix(".whl.incoming")
    total = spec["size"]
    sha = spec["digests"]["sha256"]
    if target.exists():
        if target.stat().st_size != total or digest(target) != sha:
            raise ValueError(f"Existing wheel failed verification: {target.name}")
        print(f"Reused {target.name}", flush=True)
        return
    remaining_failures = 8
    started = time.monotonic()
    while (offset := partial.stat().st_size if partial.exists() else 0) < total:
        end = min(offset + CHUNK, total) - 1
        try:
            request = Request(spec["url"], headers={"Range": f"bytes={offset}-{end}"})
            with urlopen(request, timeout=45) as response, partial.open("ab") as out:
                expected_range = f"bytes {offset}-{end}/{total}"
                if response.status != 206 or response.headers.get("Content-Range") != expected_range:
                    raise ValueError(f"Invalid range reply for {target.name}: {response.status}")
                size = end - offset + 1
                while size:
                    block = response.read(min(size, 1 << 20))
                    if not block:
                        raise OSError("Partial HTTP range ended prematurely")
                    out.write(block)
                    size -= len(block)
            remaining_failures = 8
        except (OSError, TimeoutError) as error:
            remaining_failures -= 1
            if not remaining_failures:
                raise
            print(f"Retry {target.name}: {type(error).__name__}, offset {offset:,}", flush=True)
            time.sleep(2)
    if partial.stat().st_size != total or digest(partial) != sha:
        raise ValueError(f"SHA-256 mismatch: {partial.name}")
    os.replace(partial, target)
    print(f"Verified {target.name} ({total:,} bytes in {time.monotonic()-started:.1f}s)", flush=True)

def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    selected = set(sys.argv[1:])
    requirements = [line for line in REQ.read_text().splitlines()
                    if line and (not selected or line.split("==")[0] in selected)]
    if selected and {line.split("==")[0] for line in requirements} != selected:
        raise ValueError("Unknown requested package")
    with ThreadPoolExecutor(max_workers=5) as pool:
        for _ in pool.map(fetch, requirements):
            pass

if __name__ == "__main__":
    main()
