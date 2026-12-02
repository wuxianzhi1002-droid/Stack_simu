"""Adapter regression checks; output remains in the isolated web result folder."""
from pathlib import Path
import json
import numpy as np
from simulator import DEFAULT, ROOT, simulate, validate, direct_gram, central_factors
from spatial import central_amplitudes, Cavity
from paired import Platform


def main():
    rows = []
    p = dict(DEFAULT,mode="plane")
    result = simulate(p)
    old = Platform()
    expected = old.predict(np.array([100000.,30.,10.,40.,40.]))
    error = float(np.max(abs(expected-np.array(result["spectrum"]))))
    assert error < 1e-12
    rows.append(dict(test="plane_adapter_vs_original_strict_platform",max_abs_R=error))
    changed = simulate(dict(p,hsq_nm=35.))
    delta = float(np.max(abs(np.array(changed["spectrum"])-np.array(result["spectrum"]))))
    assert delta > 1e-3
    rows.append(dict(test="changed_film_changes_full_spectrum",max_abs_R=delta))
    wave = np.array([200.,400.,600.])
    amplitudes = central_amplitudes(wave)
    error = float(np.max(abs(central_factors(wave,DEFAULT)-
                                amplitudes[:,:,None]*amplitudes[:,None,:].conj())))
    assert error < 1e-14
    rows.append(dict(test="nominal_path_factor_closure",max_complex_error=error))
    _, adapted = direct_gram(400.,DEFAULT)
    original = Cavity(400.,n=256,beta_deg=(.0008,.0006),beam_profile="supergaussian8")
    direct = original.intensity(original.paths())
    error = abs(adapted-direct)
    assert error < 1e-12
    rows.append(dict(test="nominal_spatial_adapter_vs_original_core",max_abs_R=error))
    for field,value in [("theta_deg",.15),("hsq_nm",35.),("gap_um",100.5),
                        ("beta_x_deg",.002),("roi_um",100.),("beam_mm",.8)]:
        _, observed = direct_gram(400.,dict(DEFAULT,**{field:value}))
        difference = abs(observed-adapted)
        assert difference > 1e-12, (field,difference)
        rows.append(dict(test="fresh_spatial_parameter_"+field,abs_R_change=difference))
    for payload in [dict(DEFAULT,gap_um=110),dict(DEFAULT,grid=128),
                    dict(DEFAULT,start_nm=400,stop_nm=400),dict(DEFAULT,gap_um=float("nan"))]:
        try:
            validate(payload)
            raise AssertionError("Invalid input accepted")
        except ValueError:
            pass
    rows.append(dict(test="invalid_parameters_rejected",cases=4))
    from app import app
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/api/reference").json["checks"]["status"] == "archived"
    assert client.post("/api/jobs",json=dict(DEFAULT,gap_um=110)).status_code == 400
    assert client.get("/api/jobs/nonexistent/result").status_code == 404
    rows.append(dict(test="api_routes_and_validation",passed=True))
    out = ROOT/"work/04_results_and_datasets/optical_spectrum_web_20261008"
    out.mkdir(parents=True,exist_ok=True)
    report = dict(passed=True,checks=rows,
                  scope="Regression and parameter sensitivity checks; fullband UI job audited separately. Not arbitrary-parameter scientific certification.")
    (out/"adapter_verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    # This sibling version must run the new receiver's regression suite.
    from verify_multi_roi import main
    main()
