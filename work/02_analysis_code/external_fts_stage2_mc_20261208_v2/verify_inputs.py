"""Record a full read-only inventory of Stage 2 frozen dependencies."""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parent
V3_CODE = CODE.with_name("external_fts_high_throughput_optiland_20261208_v3")
sys.path.insert(0, str(V3_CODE))
from verify_v3 import V2, digest, frozen_inventory, inventory, read, write, check_equal  # noqa: E402

V3 = V2.with_name(V3_CODE.name)
V3_MANIFEST = V3 / "v3_verification_manifest.json"


def input_inventory():
    published = read(V3_MANIFEST)
    current = frozen_inventory()
    paths = [p for directory in (V3_CODE, V3) for p in directory.rglob("*") if p.is_file()]
    actual = inventory(p for p in paths if p != V3_MANIFEST)
    check_equal(published["v3_files"], actual, "Published v3 fingerprint")
    return {**current, **actual, **inventory([V3_MANIFEST])}


if __name__ == "__main__":
    mode, filename = sys.argv[1:]
    path = Path(filename)
    current = input_inventory()
    if mode == "snapshot":
        write(path, current)
    elif mode == "verify":
        check_equal(read(path), current, "Frozen before/after")
    else:
        raise ValueError(mode)
    print(f"{mode}: {len(current)} frozen file digests")
