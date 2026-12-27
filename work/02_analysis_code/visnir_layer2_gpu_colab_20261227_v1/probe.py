import sys
sys.dont_write_bytecode = True

from pathlib import Path
from time import perf_counter
from inputs import gate_calibration, np, load_contract, CODE, OUTPUT, atomic_json

opened = set()


def trace(event, args):
    if event != "open" or not isinstance(args[0], (str, bytes)):
        return
    path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
    if path.is_relative_to(Path.cwd()) and path.is_file():
        opened.add(path.relative_to(Path.cwd()).as_posix())


sys.addaudithook(trace)
from gpu_backend import Backend
from compat import stage, csv_kernel
import observe_stage_b

print("scale", stage.SCALE, "centers", stage.GEOM["centers_nm"], flush=True)
for route in ("4b", "5a"):
    cal, sigma = gate_calibration(route)
    began = perf_counter()
    backend = Backend("numpy", route, cal)
    print(route, len(backend.lam), "init", perf_counter()-began, flush=True)
    p = stage.NOMINAL
    for b in (1, 17, 64):
        began = perf_counter()
        z = backend.predict(np.tile(p, (b, 1)))
        print(route, b, perf_counter()-began, np.max(abs(z[0]-backend.ref.evaluate(p))), flush=True)
atomic_json(OUTPUT / "probe_reads.json", sorted(opened))
