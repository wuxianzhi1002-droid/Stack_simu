from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[5]
TASK=ROOT/"work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1"
sys.path.insert(0,str(TASK/"executor/b3b"))
import run_b3b_native_frozen_v1 as m
case=next(c for c in m.CASES if c["case_id"]==sys.argv[1]);arm=next(a for a in m.GEOM["arms"] if a["name"]==sys.argv[2]);q=int(sys.argv[3]);master=sys.argv[4]
raw,js,s=m.run_exit_increment(case,arm,q,master)
print(json.dumps({"arm":arm["name"],"case_id":case["case_id"],"lambda_nm":case["wavelength_nm"],"order":case["order"],"q":q,"raw":raw.relative_to(m.ROOT).as_posix(),"summary":js.relative_to(m.ROOT).as_posix(),"summary_data":s},ensure_ascii=False),flush=True)
