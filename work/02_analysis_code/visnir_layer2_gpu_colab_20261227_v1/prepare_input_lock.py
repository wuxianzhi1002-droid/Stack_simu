import sys
sys.dont_write_bytecode = True

from pathlib import Path
from importlib.util import source_from_cache
from inputs import ANALYSIS, CODE, DATA, OPTICS_DATA, OUTPUT, STAGE, atomic_json, read_json, tree

if __name__ == "__main__":
    traced = [Path(path) for path in read_json(OUTPUT / "probe_reads.json")]
    frozen = [Path(source_from_cache(str(p))) if p.suffix == ".pyc" else p
              for p in traced if not p.is_relative_to(CODE)]
    frozen.extend([DATA / STAGE / "inputs", DATA / STAGE / "protocol_stage_b_exec_v3.json"])
    frozen.extend(OPTICS_DATA / p for p in (
        "layer2_injections_4b.csv", "layer2_injections_5a.csv", "pmma_thermal_trf_retries_5a.json"))
    atomic_json(CODE / "frozen_inputs.json", tree(frozen), exclusive=True)
