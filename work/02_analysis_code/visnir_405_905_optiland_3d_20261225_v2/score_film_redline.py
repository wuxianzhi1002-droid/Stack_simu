"""Score the standalone 0.5 nm membrane gate from completed nonlinear fits."""
from runtime_lock import OUT, write_json
import json
import numpy as np
import pandas as pd


def main():
    parts=sorted(OUT.glob("pmma_thermal_redlines_5a_*_*.json"))
    if parts:
        assert len(parts)==6,len(parts)
        redlines=[]
        sweeps=[]
        for path in parts:
            records=json.loads(path.read_text(encoding="utf-8"))
            assert len(records)==8,path
            redlines.extend(records)
            sweeps.append(pd.read_csv(path.with_name(path.name.replace("redlines","sweep").replace(".json",".csv"))))
        assert len({(r["mode"],r["case"],r["sign"],r["gate"]) for r in redlines})==48
        write_json(OUT/"pmma_thermal_redlines_5a.json",redlines)
        pd.concat(sweeps,ignore_index=True).to_csv(OUT/"pmma_thermal_sweep_5a.csv",index=False)
    for route in ("4b","5a"):
        data=pd.read_csv(OUT/f"pmma_thermal_sweep_{route}.csv")
        data["temperature_sign"]=np.sign(data.dT_K)
        data["temperature_abs"]=abs(data.dT_K)
        rows=[]
        for (mode,case,sign), group in data.groupby(["mode","case","temperature_sign"]):
            ordered=group.sort_values("temperature_abs",kind="stable").drop_duplicates("temperature_abs")
            passed=ordered.accepted & (ordered.film_nm<.5)
            fails=np.flatnonzero(~passed)
            first=int(fails[0]) if len(fails) else None
            low=0. if first==0 else float(ordered.iloc[-1 if first is None else first-1].temperature_abs)
            high=None if first is None else float(ordered.iloc[first].temperature_abs)
            rows.append(dict(route=route,case=case,mode=mode,sign=int(sign),gate="film_0p5_only",
                             lower_pass_abs_K=low,upper_fail_abs_K=high,
                             first_failure_film_nm=None if first is None else float(ordered.iloc[first].film_nm)))
        assert len(rows)==24
        write_json(OUT/f"pmma_film_only_redlines_{route}.json",rows)


if __name__=="__main__":
    main()
