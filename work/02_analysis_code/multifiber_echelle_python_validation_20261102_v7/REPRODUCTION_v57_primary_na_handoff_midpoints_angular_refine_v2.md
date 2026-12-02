# v57 primary-NA handoff midpoint/nested angular refinement v2

## Scope
Direct clear-aperture geometry scan at the taskbook primary NA=0.00625, independent from v1 output. For each saved 0.25 nm handoff bracket, directly traces the midpoint wavelength (0.125 nm between the two v1 bracket sides), with candidate order assignments and adjacent m±1 orders, for source nodes 1,19,21,22,37 in the matching fiber. Uses an independent finer equal-area radial stratification of 8 direction-cosine annuli ×32 azimuths (256 interior rays), plus a separately reported rho=1 ring ×64 azimuths. The 32-azimuth set contains the v1 azimuths at each radius and the 64-point ring contains v1 ring angles; the radial midpoints do not coincide with the v1 radial midpoints. Thus v2 is a finer independent radial sample, not a fully nested radial grid.

## Reproduction
- From repository root: `python.exe -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2.py`
- Existing Python environment only (NumPy plus project ray model); no install.
- Input source/schedule/model SHA values are written into checkpoint metadata.
- Output is isolated to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2/` with append-only `groups.jsonl`, `checkpoint.json`, summary and logs.

## Limits
This midpoint layer gives a 0.125 nm finite wavelength sample and a denser finite angular comparison. Only the azimuth/boundary angular coordinates are nested; radial annulus midpoints are independently stratified. It is not a continuous wavelength/NA bound; it omits physical solids (`BODIES={}`), diffraction and order efficiency, and cannot establish P4 condition A/B or final acceptance. Any transition or low-margin zones require local quarter-point/bisection and angular refinement. Do not launch a duplicate process against this output directory.


## Margin-unit erratum (2026-11-03)

The initial runner's `edge_margin_px` was computed as `(margin_mm*1000)/0.009mm`, mixing µm and mm and inflating the value by 1000. Do not use raw `edge_margin_px` or `minimum_margin_px` fields from this runner. The saved `detector_xy_mm` and `state` fields are retained and state classification is correct. Recompute with `margin_mm=36.864-max(abs(x_mm),abs(y_mm))` and `margin_px=margin_mm/0.009mm`. Independent audit: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_margin_units_audit_v1/summary.json`; audit snapshot includes per-input byte count/SHA. No active runner or JSONL was edited.
