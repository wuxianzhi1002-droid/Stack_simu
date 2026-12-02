# v57 full-core direct tilted-RS extraction v5

This run widens only the fixed detector ROI relative to v4. Inputs, fiber-center PCHIP calibration, global sensor origin, 37 source nodes, 32×64 pupil quadrature, 9 µm pixel integration and fixed projection-bin extraction are identical. No node recentering is permitted.

Command from repository root:

    python -m py_compile work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v5.py
    python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v5.py 32 64 51 3

The 51×51 ROI has ±225 µm half-width along detector axes. This is still a crop, not the full ±450 µm candidate cross-strip. The operator and calibration are candidate engineering definitions, not taskbook-prescribed extraction. Report edge fraction, peak coordinate, half-height brackets and total unnormalized integrated pixel power. If edge energy remains high, widen in another new version.
