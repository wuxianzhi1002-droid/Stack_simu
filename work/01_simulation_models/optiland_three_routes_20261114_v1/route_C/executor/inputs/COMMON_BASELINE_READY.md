# COMMON_BASELINE_READY — TASK_OPTILAND_THREE_ROUTES_20261114_01

Status: **READY FOR THREE ROUTE FORKS / stage 0 complete.** This is a finite, native Optiland geometric baseline using the new physical entrance OAP (f=75 mm, clear D=25 mm, off-axis=25 mm) and the frozen downstream optics. No element was enlarged or moved. Old M1 ideal-collimator task results were not used as this baseline.

## Frozen physical configuration

- Five simultaneous fibers; complete physical core diameter 200 µm (radius 0.100000 mm), 400 µm outer diameter, NA=0.22; centers du=[−1.6,−0.8,0,+0.8,+1.6] mm; pitch 0.8 mm; M=1; the −15° source-coordinate transform is applied once.
- Entrance: native finite Optiland off-axis paraboloid, f_parent=75 mm, R=150 mm, projected clear aperture Ø25 mm centered at off=25 mm; source-to-grating reference distance 100 mm. No relay or microlens.
- Frozen echelle: 54.49 lines/mm, blaze 46°, gamma 7.5°, orders 44–131; selected order per half-open FSR over 200–600 nm.
- One fixed 60° CaF2 prism, both faces 50×40 mm, frozen pose and 80 mm entry / 45 mm internal reference path. The 45 mm value is internal glass reference path, not physical body thickness.
- Fixed camera OAP f=450 mm, R=−900 mm, k=−1, off=50 mm, clear Ø68 mm; CCD remains 1792×3584, 13.5 µm pixels, 24.192×48.384 mm.
- Legacy `f_col=300 mm`, 55° prism/paper camera values are metadata from upstream files, not active entrance or downstream geometry. The actual model inserts the frozen 60° faces and f450 OAP/CCD explicitly.

## Actual execution and saved population

- Native formal sweep: **88 orders × 17 wavelengths/order × 7,680 source/core/pupil rays = 11,489,280 ray-condition histories**. Wavelength nodes include each FSR low edge, midpoint, and half-open high edge. The 32 core ×48 pupil interior source population and full source denominator are retained.
- All 1,496 formal raw files and checkpoints were independently checked for hash, ray IDs/source weights, non-growing nonnegative surface weights, unit directions, and CCD pixel-mask reconstruction. No rays were deleted and re-normalized after loss.
- Zero-weight just-inside edge guards: 88×3 nodes×7,680 = **2,027,520** histories. The final guard uses exact 0.100000 mm core-edge samples and a 12.499999 mm pupil ring (ε=10⁻⁷ mm inside the unchanged physical 12.5 mm aperture). All 7,680 NA-legal candidates passed native entrance OAP; global-design-to-parent hit-radius error ≤4.3×10⁻¹⁴ mm. Statistical weights are exactly zero; separate unit trace indicators only preserve geometry.
- ε=10⁻⁶ mm comparison at UV/mid/red changed the CCD locations by at most 4.34×10⁻⁵ µm (3.22×10⁻⁶ of a 13.5 µm pixel); no eligible ray IDs changed. This is a local sensitivity check, not continuous-domain convergence.
- Selected local sampling: 32×48, 32×1,024 pupil, 32×4,096 pupil, and 96×96 core/pupil scenes, each on six UV/mid/red/worst-CCD/FSR-edge conditions; total **5,237,760** histories. Largest 32×4,096 versus 96×96 selected CCD full-source fraction spread was 0.00559. Because the source/pupil grids differ and the spread is nonzero, treat this as finite sampling sensitivity, not convergence.
- Four pilot conditions: 30,720 histories. Including preserved v1/v2 edge-guard attempts and their ε probes, the actual count is **22,932,480** histories across all execution tiers; the required formal baseline remains 11,489,280.

## Baseline findings (finite sample)

- The 88 assigned FSR intervals are exactly contiguous from 200 to 600 nm (zero adjacent-interval boundary mismatch). Yet **493 of 7,480 fiber×wavelength CCD conditions have zero CCD weight**: F1 181, F2 14, F3 5, F4 66, F5 227. Thus continuous order allocation does not equal actual detector receipt.
- Band-integrated fixed-CCD geometric fractions of complete uniform-NA source per fiber are F1 40.7647%, F2 51.8164%, F3 53.2385%, F4 51.1910%, F5 41.5453%. The entrance OAP geometric acceptance is 53.432–53.765%. These are geometric weights only; no Fresnel, grating efficiency, coating, or QE is included.
- Independent pixel audit: 2,034,641 detector pixels receive positive-weight samples from different orders; same-order cross-fiber shared-pixel count summed over orders is 81,085. Witnesses include same-order F1/F2 sample points 8.764 µm apart in one pixel, and different-order F2/F1 points 3.962 µm apart in one pixel. These are finite-sample overlap witnesses, not continuous envelope minima or crosstalk percentages.
- A1/A2/A3 fail on observed overlap and zero-receipt cells. A4 cannot be validated without wavefront/PSF, pixel-area integration, and line extraction; A5 physical bodies/mounts are not dimensioned; A6 physical throughput is missing; A7 manufacturing qualification is missing. The explicit gate table and evidence are in `results/baseline_A1_A7_v1.csv`.

## Deliverables

- Full report: `COMMON_BASELINE_READY.md` (this file).
- Parameters: `parameters_common_baseline_v1.csv`; active/rebuild config and native model JSON files are under `models/`.
- Raw/checkpoints/logs: `raw/`, `checkpoints/`, `logs/`; per-surface table `results_per_surface_power_17wl_v1.csv`.
- Coverage/power/A1–A7/refinement/guard evidence: `results/`; corrected guard audit: `results/edge_guard_v3_coordinate_qa_v1.json` and `checkpoints/edge_guard_manifest_v5.json`.
- Figures: `figures/fixed_CCD_five_fiber_fullband_sparse_v1.png` and interactive 3D `figures/native_fixed_baseline_3D_interactive_v1.html`.
- Run steps/environment/input hashes: `REPRODUCE.md`, `environment_versions_v1.json`, `input_manifest_mother_v1.json`; complete archive SHA-256 manifest `manifest_common_baseline_v1.json`.

## Validation level and limits

L1 native trace and archival checks passed; finite L2 population, edge guards, selected-grid sensitivity and detector-overlap review completed. This is not L3 qualification. No continuous ray-space proof, converged spot envelopes, PSF/resolution result, scientifically extracted CCD spectrum, total optical efficiency, physical CAD/mount envelope, or manufacturing assessment is claimed. Baseline negative results are preserved as the fair common reference. No A/B/C route computation was started in this mother stage.
