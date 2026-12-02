# Aggregate stress-NA loss audit v1

## Purpose
Re-aggregate the 105 gap records from each of two saved stress-NA finite-grid screens. This is an audit summary only; it does not rerun ray traces and does not concern the taskbook primary NA=0.00625.

## Reproduction
- From repository root: `python.exe -B work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_stress_na_loss_v1.py`
- Inputs: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_core_na_union_gap_audit_v2/gap_details.json` SHA-256 `B392796E58A0EDD97E22E5DB17E399C126FBC5B7C4932F8BD46F4A2A15B895D2`.
- Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_stress_na_loss_summary_v1/summary.json`.

## Result and limits
The two gap screens share exactly 105 gap keys, all at stress NA=0.02/0.10/0.22; the taskbook primary NA=0.00625 had no finite-grid candidate-union gaps in those screens. On the 16-direction interior grid, the 35 NA=0.02 gap contexts average 13.084% union acceptance (range 0–18.75%); NA=0.10 and 0.22 average 0%. First-loss ray-state counts at NA=0.02 are chiefly C spectrometer OAP (11,899) and R1 relay OAP (11,618), followed by R2 relay OAP (2,738), detector edge (496) and P2 entry (192). At NA=0.10/0.22 all recorded first losses are at R1 relay OAP (30,784 each). On the exact rho=1 ring, all three stress-NA scenarios show only 1/9 candidate-union acceptance, with the eight angular-edge directions clipped at R1. These are sampled high-NA stress failures upstream of the grating, not main-NA acceptance findings.

The screens remain finite source/direction and candidate-order geometry only; `BODIES={}`, no mechanical bodies, diffraction or order efficiencies. Output SHA-256: `2A2104AE67CFC306FF0EEF5C5D7807D5F9CF979551C9465AE975B28CDD875B14`.
