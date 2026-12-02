# v6 101×101 ROI checkpoint

Reproduction script (unchanged v6): `v57_fullcore_direct_tilted_RS_extract_v6.py` (SHA256 `0A42837A4FE82740685D4C63A7A4951CDF3D9CC5B539358C78B2F3D152095440`). Executed as `python -u ...v6.py 32 64 101 3`; full 37-node run completed, no stderr.

Output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/`. Result SHA256 `FBA046AB2208D72C8EEA57374182F01E8ADF6084392C6DD9E80444E8ACC2CAA4`; checkpoint SHA256 `1BC04CA2A1FA7144A2EA85016D74E65A99F329BAF34E6172D4270281FEC25823`.

Observed weighted ROI-edge fraction 3.8968%; fixed-map peak −198.754 µm; half crossings −454.172/+446.930 µm; apparent width 901.102 µm. Crossings are near the ROI boundaries (±454.5 µm), so this width is censored by truncation and is not a valid LSF/FWHM estimate. Do not use as pass/fail. Center, calibration, pupil grid, pixel grid and extraction bins were held fixed relative to v5.

Next stage is same-center 201×201 ROI with the same 32×64 pupil, subpixel order 3, separate output directory; only after edge power/crossings qualify should pupil-grid convergence be compared at fixed ROI.
