# Camera-stage parameter handoff

Task: TASK_OPTILAND_PAPER_CAMERA_20261106_01.
User explicitly asks this source chat to design imaging parameters, send them to the existing Optiland thread to simulate, then independently audit its results. This is the next stage after the completed prism model; old no-camera restrictions do not cancel this new authorization. Read the latest source human message if scope is unclear.

## Binding and writer isolation

Source thread01a1a780-3304-7523-92d7-697e2a9909bb. Target local/01a1a760-57c7-7fd3-9af7-a5c64904f62b, read live and idle before dispatch.
Target sole model writer: work/01_simulation_models/optiland_paper_camera_20261106_v1/ (preserve old models). Target own wiki: wiki/01_Projects/Optiland_Paper_Camera_Model_20261106/. Source review writer only this Optiland_Paper_Camera_20261106/ directory. No dual writes or site-packages edits. No remote/heavy jobs.
Frozen input prism project: work/01_simulation_models/optiland_paper_crossdisperser_20261106_v1/, accepted sourcecode007c9874c1e172b38f4fb9c4e05a92de151eb8359d8e6f343964bdb3e094c3f6; nativeCSVfd38ece616f8bf91845dcb49ac642a9f9922ff05bdca1fcb97af5f8dbc4fb36b. V3 paper/system/material and Step1 local grating extension remain frozen.

## Concrete camera prescription

Use an actual decentered paraboloidal reflective surface, Optiland standard conic, not a paraxial plane passed off as physical imaging.
- Input parent axis equals frozen V3 camera_axis, the band-centered direction; its numerical direction and basis are in the JSON below. This is deliberately different from the prism's 400nm reference output axis.
- Mirror illuminated-patch center C=c2+350*camera_axis, where c2 is the frozen prism exit reference center.
- Offset35mm along the original camera_cross (JSON ex); ey=cross(camera_axis,ex). Parent conic k=-1, radius R=-597.9513383087916mm, parent focal length298.9756691543958mm. Patch-center-to-parent-focus distance is300mm. Sag z=-(x²+y²)/(4f_parent) in parent coordinates.
- Parent vertex V=C-35*ex-z_sag(35)*axis. Physical circular clear aperture radius34mm, offset_x35mm,offset_y0 in parent coordinates (diameter68mm); the parent vertex is outside the clear patch.
- Baseline camera spacing350mm makes the nominal300mm return focus downstream of the prism. Explicitly audit detector interception of the incoming beam and return-beam prism interception; sequential ray ordering alone does not establish clearance.
- Use the one fixed flat focal plane center/normal/basis below; it was optimized geometrically once for the whole point-source field, not per wavelength. Native baseline should reproduce it before any camera refinement.
- Square2048x2048 sensor,13.5um pixels, active27.648x27.648mm. Physical sensor center below includes centering of the whole spectral format. Pixel0..2047 centers=(index-1023.5)*0.0135mm, edges±13.824mm.
- Primary design slit20x30um, rotation−15deg, ideal input collimator f300mm. This is an explicitly selected narrower slit, permitted by the user's earlier free selection. Also compare the old30x50um slit as a baseline. Do not hide the source-size change or treat throughput as measured.
- For finite slit, model its angular field at the grating input through an ideal f300 collimator; recompute native grating/prism/camera propagation for those field directions. The collimator remains an ideal field-to-angle boundary, not a fully prescribed native collimating mirror. Source V3 trace()/setup() defines incident field basis and slit rotation.

## Source screening status

CAMERA_SCREENING.md/v2.md contain the actual independent quadric/reflection design-screening code and outputs. The selected case predicts point-source geometric inter-order edge gap≈0.06576mm at matched q and sampled maximum main/cross spot extent≈0.08718/0.08398mm. No sampled incoming ray intersects the full sensor. Required sampled mirror radius31.6834mm, leaving≈2.32mm clear radius. These are design predictions only; NOT accepted native results, not finite-slit results, not actual PSF/FWHM or Δλ qualification. Do not copy those values as Optiland acceptance.

## Native simulation and acceptance

1. Build full actual sequence object→echelle→prism face1→face2→camera conic mirror→one detector plane. Reuse disclosed grating extension; all camera intersections/normals/reflection/focal plane hits must be native Optiland. Save per-face native positions/directions or compact arrays with exact indexing.
2. Mandatory standalone control: a collimated wave along the parent camera axis must focus at its known parent focus to numerical tolerance; verify physical reflection root and positive propagation. Never postflip output arrays. Compare native conic intersections/reflection to an independent quadric benchmark.
3. Test all88 orders and their assigned band edges/center plus dense in-band tracing (start9 per band), and all87 adjacent same-mλ matched samples (5 each); distinct main/cross physical axes and pixel mapping. Do not use equal-wavelength different orders as the only sorting test.
4. First point-source full-pupil spots, then finite20x30um slit. Slit corners+center can bound geometric field but must NOT be called uniformly illuminated FWHM. For actual finite profiles at worst/representative pairs use area-weighted slit and pupil quadrature, pixel integration, documented normalization and subpixel phase. Keep old30x50um comparison.
5. On the single fixed detector plane, compare adjacent complete trace envelopes at common main-dispersion image coordinates (interpolate across wavelength where necessary), also pairwise 2D closest approaches. Report centroid spacing, spot/finite-slit edge gaps, worst orders/wavelengths, whether any pixels outside active area, aperture clipping and actual physical clearance. Proposed geometric design gate is positive finite-slit cross-envelope gap; report pixel-scale margins. If estimating crosstalk, state an explicit extraction aperture/decision boundary and energy denominator, not a visual label.
6. Refine pupil sampling (e.g.25→73/145) and wavelength sampling9→17 for worst cases; additionally densely sample the pupil rim for mirror aperture/spot extrema. A curved camera is NOT an affine pupil map, so do not reuse planar-prism affine bounds as exact spot envelopes.
7. If evaluating line width, retain the actual line profiles and d(position)/dλ. Label geometric+slit+pixel line width separately from diffractive PSF. No RMS diameter=FWHM shortcut; do not certify Δλ≤0.04nm without adequate optical/wave/pixel evidence. The current central objective is native focal-plane order separation, with the original0.04nm target recorded as pending unless actually substantiated.
8. Keep global fixed focus; allow bounded practical refinement of camera spacing300–450mm, offset30–45mm, mirror aperture65–90mm, one global focal plane±2mm and small tilts, if the baseline misses. Preserve each baseline, reasons and actual selected prescription. Do not alter upstream prism/grating/material to force a pass. If one conic's aberration prevents the finite-slit criterion, report evidence and propose the necessary correction; do not declare success from ideal f*tan projection.
9. Provide physical native3D and actual2D focal spot/trace plots with detector outline, offline HTML, summary, failures/control results, actual code, reproduction/environment, final source/output hashes. Label ideal f300 projection as an independent control only. Do not automatically continue to multifiber or another stage.

## Chosen numerical candidate (all positions in frozen design coordinates)

```json
{
  "sampled_detector_obstruction_count": 0,
  "sensor_center_design_mm": [
    132.1175633745497,
    31.132110579119583,
    127.46524220686092
  ],
  "sensor_center_shift_main_cross_mm": [
    0.0857569013935735,
    -0.04992209195973274
  ],
  "orientation": "cross",
  "offset_mm": 35.0,
  "parent_f_mm": 298.9756691543958,
  "radius_mm": -597.9513383087916,
  "conic": -1.0,
  "vertex_design_mm": [
    302.4485988804465,
    213.7645047299387,
    292.0712168949746
  ],
  "axis_in_design": [
    0.5696208207788382,
    0.6106947182664545,
    0.5500764325225164
  ],
  "ex_design": [
    -0.43929701670566024,
    0.7918661257317778,
    -0.4242241978388917
  ],
  "ey_design": [
    -0.6946583704589974,
    -1.1102230246251565e-16,
    0.7193398003386511
  ],
  "patch_center_design_mm": [
    286.4897231187263,
    240.854265693383,
    276.6599097133407
  ],
  "focus_design_mm": [
    132.1458328238172,
    31.18164268717024,
    127.61174739549244
  ],
  "camera_entry_distance_from_nominal_exit_mm": 350.0,
  "required_sampled_clear_radius_mm": 31.683386726266257,
  "candidate_clear_diameter_mm": 68.0,
  "best_flat_plane_parameters_mm_slope": [
    0.12335074609303237,
    0.013224599788468686,
    -0.005339070570371203
  ],
  "plane_center_design_mm": [
    132.0823713770746,
    31.095431772226576,
    127.5504633887401
  ],
  "plane_normal_design": [
    -0.5079256361388073,
    -0.695019503721045,
    -0.5088805730231215
  ],
  "plane_main_design": [
    0.701436128011282,
    0.009191223781807582,
    -0.7126730524763324
  ],
  "plane_cross_design": [
    0.4999989064723328,
    -0.7189321322995275,
    0.4828433313961438
  ],
  "min_positive_focus_path_mm": 298.2484817246363,
  "max_spot_width_main_cross_mm": [
    0.08718070375449738,
    0.0839760931299427
  ],
  "95percentile_spot_width_main_cross_mm": [
    0.07142012247159302,
    0.063704883668479
  ],
  "format_center_width_main_cross_mm": [
    13.881029557208354,
    23.45637877242323
  ],
  "minimum_sampled_geometric_cross_edge_gap_mm": 0.06576187116625754,
  "worst_gap_case": [
    0.06576187116625754,
    44,
    600.0
  ],
  "rms_spot_residual_mm": 0.011947695178295177,
  "status": "INDEPENDENT_SCREEN_ONLY_NOT_NATIVE_ACCEPTANCE",
  "detector_pixels": [
    2048,
    2048
  ],
  "pixel_um": 13.5,
  "primary_slit_um": [
    20.0,
    30.0
  ],
  "baseline_slit_um": [
    30.0,
    50.0
  ],
  "f_col_mm": 300.0,
  "slit_rotation_deg": -15.0
}
```

Primary support: https://optiland.readthedocs.io/en/stable/gallery/reflective/laser_system.html (native off-axis conic via OffsetRadialAperture); https://optiland.readthedocs.io/en/latest/gallery/reflective/parabola.html . These describe API capability, not this camera performance.
