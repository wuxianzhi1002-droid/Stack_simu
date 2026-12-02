from pathlib import Path
import shutil,hashlib
src=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/upstream/paper/material_caf2_2014.json')
dst=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/caf2_source_reference.json')
shutil.copyfile(src,dst)
print(hashlib.sha256(src.read_bytes()).hexdigest(),hashlib.sha256(dst.read_bytes()).hexdigest(),src.stat().st_size,dst.stat().st_size)
