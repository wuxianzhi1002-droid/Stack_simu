# v57 full-core direct tilted-RS extraction v4

Goal: expand the same F5/365.5 nm/m61 anchor to 37 equal-area core nodes with higher pupil sampling and a 31×31 fixed detector ROI. This follows the v3 center calibration and fixed global sensor origin; no node-specific recentering is allowed.

Run command from repository root:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4.py
    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4.py 32 64 31 3

Parameters: radial Gauss-Legendre pupil order 32; 64 azimuth samples; 31×31 fixed active-array pixels; tensor 3×3 Gauss-Legendre pixel-area samples. Outputs/checkpoint/stdout/stderr are isolated under work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4/f5_365.5nm_m61_nr32_np64_p31_s3/.

Calibration uses the 0.125 nm centerline ray grid (359.5–371.5 nm), excluding the 365.5 nm test wavelength; the directly traced 365.5 nm center is an independent holdout. Operator: area-average RS intensity across every 9×9 µm pixel, multiply by 81 µm² to get pixel power, bin by the fixed local dispersion projection into 9 µm intervals, sum the fixed square ROI. This is an engineering candidate extractor; taskbook does not prescribe this ROI/algorithm.

Inputs: fixed v57 ZMX; v60 original 37 source nodes; v7 wavefront_huygens_pilot ray/pupil model. Results are not acceptance until coverage, full-core/pupil/pixel/window convergence, order assignment, physical efficiency and mechanical occlusion are addressed. Report ROI edge fraction; if crop loss is material or half-height brackets are absent, do not report FWHM.
