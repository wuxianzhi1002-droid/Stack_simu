"""Run the affected production stages with an isolated result tree."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from pathlib import Path
import sys

import replay as r

EARLY = {
    "m1": ("run_m1_m2_m3.py", "M1"),
    "m4": ("run_m4_m5_m6.py", "M4"),
    "5a_both_neg": ("run_layer2_gate.py", "5a", "--thermal-slice", "both", "-1"),
    "5a_air_neg": ("run_layer2_gate.py", "5a", "--thermal-slice", "air_only", "-1"),
    "5a_both_pos": ("run_layer2_gate.py", "5a", "--thermal-slice", "both", "1"),
    "5a_air_pos": ("run_layer2_gate.py", "5a", "--thermal-slice", "air_only", "1"),
    "5a_etalon_neg": ("run_layer2_gate.py", "5a", "--thermal-slice", "etalon_only", "-1"),
    "5a_etalon_pos": ("run_layer2_gate.py", "5a", "--thermal-slice", "etalon_only", "1"),
    "m2": ("run_m1_m2_m3.py", "M2"),
    "m3": ("run_m1_m2_m3.py", "M3"),
    "m5": ("run_m4_m5_m6.py", "M5_ghosts", "M5_hsq", "M5_pzt"),
    "spectral": ("spectral_audit.py",),
    "combiner": ("laser_combiner_3d.py",),
    "4b_thermal": ("run_layer2_gate.py", "4b", "--thermal-only"),
    "4b_gate": ("run_layer2_gate.py", "4b"),
    "5a_gate": ("run_layer2_gate.py", "5a"),
    "4b_projection": ("run_layer2_gate.py", "4b", "--projection-check"),
    "5a_projection": ("run_layer2_gate.py", "5a", "--projection-check"),
}
AFTER = {
    "contract": ("build_contract.py",),
    "redlines": ("score_film_redline.py",),
    "retry": ("retry_thermal_fit.py",),
    "gates": ("check_contract.py",),
    "figures": ("make_figures.py",),
    "report": ("write_results.py",),
}

def main():
    for required in (r.SNAPSHOT,r.OUT/"windows_native_before.json"):
        if not required.is_file():
            raise FileNotFoundError(required)
    started = r.rt.utc()
    for part in ("logs","reads","runtime_cache"):
        (r.OUT / part).mkdir(exist_ok=True)
    r.rt.write_json(r.OUT/"replay_plan.json", {
        "utc_start":started,
        "command":sys.orig_argv,
        "old_inputs_used_for_layer2":r.rt.key(r.FIRST / "optical_transfer_contract_405_905_v2.npz"),
        "script_inputs":r.rt.inventory([*r.FOLLOWUP_CODE.glob("*.py"),*r.FOLLOWUP_CODE.parent.glob("*.py")]),
        "early":EARLY,
        "dependent":AFTER,
    }, mode="x")
    statuses={}
    workers=min(8,os.cpu_count() or 1)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        tasks={pool.submit(r.launch,tag,*cmd):tag for tag,cmd in EARLY.items()}
        for future in as_completed(tasks):
            tag=tasks[future]
            statuses[tag]=future.result()
            print(tag,statuses[tag],r.rt.utc(),flush=True)
    for tag,command in AFTER.items():
        dependencies={
            "contract":("m1","m2","m4","m5","spectral"),
            "redlines":tuple(x for x in EARLY if x.startswith("5a_") and "gate" not in x and "projection" not in x)+("4b_thermal",),
            "retry":("redlines",), "gates":("contract","redlines","4b_gate","5a_gate"),
            "figures":("redlines","m1","m2","m3","m4","m5","spectral","combiner"),
            "report":("retry","gates","figures"),
        }[tag]
        if any(statuses.get(item) != 0 for item in dependencies):
            statuses[tag]="blocked"
        else:
            statuses[tag]=r.launch(tag,*command)
        print(tag,statuses[tag],r.rt.utc(),flush=True)
    r.rt.write_json(r.OUT/"replay_status.json",{"utc_start":started,"utc_end":r.rt.utc(),"status":statuses},mode="x")
    return int(any(s!=0 for s in statuses.values()))

if __name__=="__main__":
    raise SystemExit(main())
