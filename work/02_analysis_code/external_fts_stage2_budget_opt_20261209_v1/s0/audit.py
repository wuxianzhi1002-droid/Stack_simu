"""Snapshot the frozen inputs separately from the earlier qualification."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit as original

original.OUT = original.OUT / "s0_20261210"

if __name__ == "__main__":
    original.main(sys.argv[1])

