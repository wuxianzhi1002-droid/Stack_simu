# v57 full-core direct tilted-RS extraction v3

Purpose: one F5/365.5 nm/m61 candidate anchor, all 37 original equal-area core nodes, noncoherent node-intensity sum, direct scalar RS on the actual tilted detector, 9 µm square-pixel area quadrature, fixed projection-bin extraction. This remains one branch/wavelength and is not a full-band pass/fail.

Reproduction from repo root (existing Python, NumPy, SciPy; no installs):

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v3.py
    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v3.py 16 32 15 3

Arguments: radial GL pupil order, azimuth samples, odd square detector ROI width, subpixel GL order per axis. Checkpoint is written per core node; outputs use a parameter-specific directory under work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v3/.

Calibration: centerline PCHIP from 0.125 nm direct-ray grid 359.5–371.5 nm, with 365.5 nm excluded; target direct trace is a holdout. Pixel centers use global 8192² active array coordinates and nearest pixel-center indices. For every 9 µm pixel, tensor Gauss-Legendre intensity samples are area-averaged and multiplied by 81 µm². Pixel power is binned at 9 µm intervals in the calibrated dispersion projection and summed over the fixed 15×15 ROI. This is a declared candidate engineering extractor; taskbook has not prescribed this ROI/operator.

Inputs: v57 fixed model work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx; 37 source nodes work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json; wavefront/ray model work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/wavefront_huygens_pilot.py. Smooth degree-8 OPD and pupil mapping fit is held out on 20% ray indices. The current layer is a low/intermediate convergence point, not final.

Limitations: no neighboring order merge/efficiencies, no coatings/polarization, no actual mechanical solids (BODIES={}), finite 15×15 ROI may truncate the signal. Must report half-height crossings and edge power; if no crossing or material edge power, no FWHM conclusion. Required next layers are larger ROI, higher pupil quadrature, pixel subquadrature, 37/91/181 core quadrature, independent wavelength holdouts, and physically grounded fixed extraction.
