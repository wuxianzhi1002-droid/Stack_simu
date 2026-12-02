# Reproduction: v57 1 nm risk-enriched full-core order envelope (v2)

## Run gate and commands
This version requires a complete, unique, hash-consistent v57 all-order 2 nm scan. It refuses to freeze its manifest while that scan is running. After the all-order checkpoint reports `stage=complete`, execute from repository root:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py --prepare-only
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py --run
```

No v2 ray tracing has been started. The code was syntax-compiled only; run gate is intentionally unmet until the 2 nm scan finishes.

## Sampling and inclusion rules
- Uses the frozen candidate schedule at 401 wavelengths, 200–600 nm, every 1 nm; all assigned orders are retained.
- From every 2 nm fiber/wavelength cell, adds every non-scheduled order with at least one in-array mask bit; odd 1 nm points inherit the union of adjacent even-grid risk orders. It also includes orders with legacy exception rays so they are directly retraced at the finer grid. Adds m±1 neighbors to assigned/risk orders and keeps the role tags separate. The even-grid carry-forward is a risk search rule, not evidence that the order remains valid at the odd wavelength.
- Full 37 equal-area source nodes ×16 finite primary-NA directions per order. It records per-ray detector XY; array edge margin in mm and px; clear-aperture margin in mm; first loss; exception class. A `ValueError: nonpropagating grating order` is retraced once and reported separately from detector/aperture clipping; other exceptions remain unresolved.
- Candidate assigned-order union and expanded risk/neighbor union are reported separately. Continuous λ/NA, order efficiencies, diffraction PSF, fixed extraction W90/FWHM, and mechanical occlusion are outside this screen.

## Input binding and code status
- Inputs include frozen schedule, completed all-order 2 nm JSONL/checkpoint/summary hashes, v60 37-node table, v57 ZMX, V53 table, v57 prescription/input binding, and material audit.
- Code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py`; hash is maintained with task state/code index at preparation. Output is isolated under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2/`.

# Reproduction: all-order exception classification sidecar

The separate audit script is `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py`. `--preflight` is read-only and reports the current partial JSONL exception groups without ray tracing. After the all-order scan completes and hashes/counts match, run:

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py --classify
```

It re-traces every 37-node×16-direction group that legacy output marked as exceptional, counts `nonpropagating grating order` separately, records state/type examples, and leaves any mixed/nonmatching/unclassified group unresolved. It never edits or normalizes the original all-order JSONL.

The partial `--preflight` run saw 4,016 JSONL rows, 151 exception groups, all 151 with 592/592 directions marked exception, and no duplicate/malformed keys. It did not re-trace and is not a final classification.
