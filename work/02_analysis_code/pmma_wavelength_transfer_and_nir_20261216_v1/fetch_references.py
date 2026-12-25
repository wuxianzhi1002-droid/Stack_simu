"""Download and verify pinned public-domain optical tabulations."""
from urllib.request import urlopen
import argparse
import hashlib
from freeze import OUT

REVISION = "e6d15e364f70de1cad8a96a20f75689f2fba8b21"
BASE = f"https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/{REVISION}/"
FILES = {
    "cu_johnson.yml": ("database/data/main/Cu/nk/Johnson.yml", "265ef243207866361daff0544b5d11fe7142bb2ec79681913546d4334f81a009"),
    "tio2_siefke.yml": ("database/data/main/TiO2/nk/Siefke.yml", "9b03947949e54cd98f58a989bd031a5fddb1a36a9d9f7fd64d5ff2bd68c2885c"),
    "tio2_devore_o.yml": ("database/data/main/TiO2/nk/Devore-o.yml", "0bd080dd5246e6d11e63ad35ef1f58154b2555b550c990f3808914cd84bc71bc"),
    "tio2_devore_e.yml": ("database/data/main/TiO2/nk/Devore-e.yml", "6aab1b27b6ba0d3928b5a8edd97657e2df5397e8056f127aae541106aa5b646f"),
    "pmma_sultanova.yml": ("database/data/organic/(C5H8O2)n%20-%20poly(methyl%20methacrylate)/nk/Sultanova.yml",
                           "7ab2a92e75476c29702210d50be32b1c12840557f735d808c2d651153de953ea"),
}
def checked(data, expected, name):
    result = hashlib.sha256(data).hexdigest()
    if result != expected:
        raise ValueError(f"Reference SHA mismatch: {name}, {result}")
    return data

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-source", action="store_true")
    args = parser.parse_args()
    for name, (suffix, expected) in FILES.items():
        path = OUT / "references" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if args.verify_source or not path.exists():
            with urlopen(BASE + suffix, timeout=30) as source:
                data = checked(source.read(), expected, name)
            if not path.exists():
                path.write_bytes(data)
        checked(path.read_bytes(), expected, name)
        print(name, expected)

