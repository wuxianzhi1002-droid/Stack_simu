"""Read the contract and test the numerical envelopes used by the handoff."""
from runtime_lock import OUT, bootstrap, write_json
bootstrap()
from layer2_contract_adapter import load_contract
import json
import numpy as np
import pandas as pd


def read(name):
    return json.loads((OUT/name).read_text(encoding="utf-8"))


def main():
    c=load_contract()
    gates={}
    for r in ("4b","5a"):
        gates[r]=read(f"layer2_gate_{r}.json")
    spec=read("m2_spectrometer_summary.json")
    orders=pd.read_csv(OUT/"m2_spectrometer_second_order.csv")
    align=read("laser_oap2_alignment.json")
    for name,array in c.items():
        if array.dtype.kind in "fc":
            assert np.isfinite(array).all(),name
    for arm in ("A","B"):
        assert np.array_equal(c["arm_power_"+arm+"_pW_per_nm"],abs(c["H_"+arm])**2)
    np.testing.assert_allclose(c["lsf_density_5x10x401"],
                               np.load(OUT/"spectrometer_response.npz",allow_pickle=False)["lsf"][1])
    area_x=abs(np.trapz(c["lsf_density_per_mm_5x10x401"],c["lsf_absolute_x_mm_5x10x401"],axis=-1))
    np.testing.assert_allclose(area_x,np.ones((5,10)),rtol=0,atol=1.e-11)
    assert np.all(c["m4_nominal_and_p95"].sum(axis=-1)<=1.0001)
    assert np.all(c["m4_joint"].sum(axis=-1)<=1.0001)
    assert (orders["same_window_m1"]==orders["same_window_m2"]).all()
    assert (orders["filter_coverage"]==1).all()
    assert abs(spec["dispersion_898_center"]-.1447)<.0005
    assert spec["max_diff_fd"]<1.e-7
    assert max(r["span_um"] for r in align["routes"].values())<1.
    assert np.all(c["order_lp550"]<=c["order_raw"])
    assert [len(read(f"pmma_thermal_redlines_{r}.json")) for r in ("4b","5a")]==[48,48]
    assert all(item["degeneration_pass"] and item["closure_pass"] for item in gates.values())
    assert set(c["ghost_lookup"][c["ghost_exclude_from_adapter"],0])=={"RF_front","RF_rear"}
    write_json(OUT/"contract_selfcheck.json",{
        "key_count":len(c),"lsf_density_max_area_error":float(np.max(abs(np.trapz(c["lsf_density_5x10x401"],c["offsets_nm"],axis=-1)-1))),
        "max_raw_sum":float(np.max(c["order_raw"].sum(axis=-1))),
        "max_filtered_sum":float(np.max(c["order_lp550"].sum(axis=-1))),
        "spectrometer_same_window_and_alignment":True,"route_closure_passed":True,
        "pmma_redline_records_per_route":48,
    })


if __name__=="__main__":
    main()
