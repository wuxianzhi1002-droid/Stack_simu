# Independent aggregation of v57 full-band candidate-order geometry v2

Reproduce from the repository root:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v2.py
    python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/aggregate_v57_fullband_candidate_union_v2.py

Reads the fixed candidate schedule and completed fullband JSONL. Expected fiber/order samples are regenerated from the 201 wavelengths (200–600 nm, 2 nm spacing) and saved branch intervals; the script verifies expected rows and 37-node records, then ORs 16 accepted-direction masks across only the candidate orders at each source node. It reports each branch acceptance, candidate-order union fraction, and per-branch minimum detector-edge margin metadata. A branch minimum can be negative for an alternative order outside the detector and is not a union margin; the JSONL does not contain per-direction margins needed to reconstruct joint-order margin.

Completed snapshot inputs: schedule SHA256 C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238 (read input hashes in aggregate output); order_samples JSONL SHA256 34C07805F5CD5EB3652EB656657189879FD9CF38EA8620C968728F1ECAB1B527. Output directory: work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullband_candidate_union_audit_v2/.

Result: 2239/2239 expected branch rows and 1005/1005 fiber-wavelength groups complete; minimum finite-sample candidate-order union acceptance is 1.0 with zero sampled geometric union gaps; minimum individual candidate branch acceptance is 0.5. This is only finite 37-core-node × 16 interior-NA-direction × clear-aperture/detector geometry screening. It is not P4 condition A (no frozen physical order assignment), condition B (no all-order efficiency weights), continuous NA boundary proof, diffraction/extraction verification, or mechanical obstruction qualification. The result does not establish PASS.
