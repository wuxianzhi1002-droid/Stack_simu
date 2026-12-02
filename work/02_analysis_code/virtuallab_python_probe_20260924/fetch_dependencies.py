"""Fetch pure Python.NET wheels from official PyPI, verify published hashes."""
import hashlib
import json
from pathlib import Path
import urllib.request

target = Path(__file__).resolve().parent / "wheels"
target.mkdir(exist_ok=True)
records = []
for name in ("pythonnet", "clr_loader"):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/json", timeout=30) as response:
        data = json.load(response)
    wheel = next(w for w in data["urls"] if w["filename"].endswith("-none-any.whl"))
    dest = target / wheel["filename"]
    urllib.request.urlretrieve(wheel["url"], dest)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    assert digest == wheel["digests"]["sha256"]
    records.append({"name": name, "version": data["info"]["version"],
                    "url": wheel["url"], "sha256": digest, "file": dest.name})
    print(dest.name, digest, flush=True)
(target / "sources.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
