# Reproduction: v57 1 nm risk-envelope runner v4

## Scope
This is a preserved, corrected copy of v3. It keeps v3 unchanged and writes to a separate result directory. It builds a finite-grid 200–600 nm, 1 nm full-core geometry screen from the frozen order schedule plus noncandidate hits and legacy exception orders found in the completed 2 nm all-order scan, including adjacent-order sensitivity. It does not prove continuous-domain coverage, physical-body obstruction, diffraction efficiency, or the final extracted FWHM.

## Inputs and run gate
The runner binds the frozen schedule, the completed 75,375-row 2 nm all-order JSONL/checkpoint/summary, the v57 model and prescription/material audit, and the V60 37-node source table. It refuses to create a manifest until row count, unique keys, and source hashes agree.

Run from repository root after the 2 nm scan is complete and hash-consistent:

```powershell
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4.py --prepare-only
python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4.py --run
```

`--prepare-only` writes the v4 manifest; `--run` writes only under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4/`. This version has not generated a manifest or run ray tracing because its parent scan is incomplete.

## Normalization correction
V3 divided each area-weighted accepted direction sum by `37*16`, although the V60 `area_weight` values sum to 1 per fiber. This would understate both assigned-order and expanded-order fractions by a factor of 37. V4 instead divides by `sum(area_weight) * n_directions` and checks finite positive total source weight and consistent angular sample counts. With all direction bits set, the area-weighted union fraction is therefore 1, up to floating-point rounding. The raw integer direction counts remain separately reported. V3 is retained unchanged and must not be used for final area-weighted coverage interpretation.

## Other limits and validation
- 1 nm wavelength samples, 37 core nodes, and 16 primary-NA direction samples remain finite grids; adaptive continuous wavelength/angle error bounds are still required.
- Mechanical bodies remain absent from the ray model (`BODIES={}`); diffraction/order efficiencies and extracted PSF/LSF are handled separately.
- Exception retries and nonpropagating grating orders remain separated from detector clipping.
- Source weight binding was inspected from V60 `source_node_table.json`: each fiber has 37 nodes and weight sum `1.0000000000000016`. Code SHA256: `DBDE2420CC5FDE37A6B9714146C1B339749BB44B0BD1CDD4BA534ADD6782614B`. Static source compilation passed without writing bytecode. No real ray trace, manifest generation, or numerical simulation was performed for v4.
