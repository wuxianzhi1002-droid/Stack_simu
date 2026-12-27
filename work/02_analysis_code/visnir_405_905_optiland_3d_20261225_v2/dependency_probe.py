"""Record first-observed project reads and loaded Python source paths in clean processes."""
from runtime_lock import ROOT, CODE, OUT, LOCK, digest, key, write_json, utc
import json
import os
from pathlib import Path
import sys

mode=sys.argv[1]
seen=set()


def observe(event,args):
    if event=="open" and isinstance(args[0],(str,bytes)):
        p=Path(os.fsdecode(args[0]))
        if p.is_absolute() and p.is_relative_to(ROOT) and not p.is_relative_to(OUT) and not p.is_relative_to(CODE):
            source = p
            if p.suffix == ".pyc":
                if p.parent.name=="__pycache__":
                    source=p.parent.parent/(p.name.split(".")[0]+".py")
                else:
                    source=p.with_suffix(".py")
            seen.add(source)


sys.addaudithook(observe)
if mode=="optics":
    from run_m1_m2_m3 import illum_geometry
    from config_and_base import cb
    illum_geometry()
    cb.load_frozen_bundle()
elif mode=="stage":
    from stage_models import optical_model, WAVELENGTHS, TableCalibratedResponse
    from run_layer2_gate import calibration, NOMINAL
    for name,route in (("4b_K10","4b"),("5a_K8_margin","5a")):
        w=WAVELENGTHS[name]
        cal,_=calibration(route)
        kernel=TableCalibratedResponse(w,route,cal,design_label=name)
        kernel.evaluate(NOMINAL)
else:
    raise ValueError(mode)
for mod in tuple(sys.modules.values()):
    path = getattr(mod,"__file__",None)
    if path:
        p=Path(path).resolve()
        if p.is_relative_to(ROOT) and not p.is_relative_to(CODE) and not p.is_relative_to(OUT):
            seen.add(p)
files={key(p):[p.stat().st_size,digest(p)] for p in sorted(seen) if p.is_file()}
with LOCK.open(encoding="utf-8") as stream:
    baseline=json.load(stream)["before"]
additional={k:v for k,v in files.items() if k not in baseline}
write_json(OUT/f"runtime_dependencies_{mode}.json",{"captured_utc":utc(),"files":files,
           "late_observed_outside_initial_roots":additional})
print(mode,len(files),len(additional))
