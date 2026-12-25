"""Quantify the local RF fringe spacing from exact dispersive phase roots."""
from itertools import product
from pmma_baseline import OUT, base, glass_ii, group_index
from scipy.optimize import brentq
from designs import csv_table
from freeze import save

def main():
    rows=[]
    for material, wave in product(("I","II"),(250.,400.,600.,700.,900.,1000.,1050.,1200.,1400.,1530.,1650.,1700.)):
        fn=glass_ii if material=="II" else base.c79_refractive_index
        cycles=lambda w:6e6*fn(w)/w
        expected=wave**2/(6e6*group_index(wave,material))
        greater=brentq(lambda w:cycles(w)-cycles(wave)+.5,wave,wave+expected)
        smaller=brentq(lambda w:cycles(w)-cycles(wave)-.5,wave-expected,wave)
        observed=greater-smaller
        rows.append({"material":material,"wavelength_nm":wave,"exact_phase_fsr_nm":observed,
                     "group_formula_nm":float(expected),"relative_difference":float(observed/expected-1.),
                     "exact_fsr_divided_by_lambda_squared_nm_inverse":observed/wave**2})
    max_delta=max(abs(r["relative_difference"]) for r in rows)
    assert max_delta<1e-6
    csv_table(OUT/"b_rf_spacing.csv",rows)
    save(OUT/"b_rf_spacing_summary.json",{"max_relative_difference":max_delta,"n":len(rows),
        "model_II_250_nm_fsr":next(r["exact_phase_fsr_nm"] for r in rows if r["material"]=="II" and r["wavelength_nm"]==250),
        "model_II_1700_nm_fsr":rows[-1]["exact_phase_fsr_nm"]})
    print("Dispersive phase-fringe spacing checked:",len(rows),max_delta,flush=True)

if __name__=="__main__":
    main()

