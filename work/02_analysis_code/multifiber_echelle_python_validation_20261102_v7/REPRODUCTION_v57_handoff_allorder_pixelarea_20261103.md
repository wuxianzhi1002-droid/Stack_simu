# Reproduction: v57 handoff, all-order coverage, and pixel-area diagnostics (2026-11-03)

## Task binding

`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`; fixed v57 candidate only.

## Environment

Windows PowerShell; existing Anaconda Python at `D:\Users\wuxianzhi\anaconda3\python.exe`; NumPy/SciPy already present; no packages installed. No OpticStudio process was started or manipulated by these Python tasks.

## Runners

- `v57_handoff_midpoint_and_top50_fine_recheck_v1.py`: all 739 saved handoff midpoints, endpoint rechecks, 9 bisections; top50 saved minima locally scanned at up to 0.025nm.
- `v57_all_order_handoff_coverage_recheck_v1.py`: all candidate orders m=37…111 at every saved handoff left/mid/right, dense 200–220nm 0.125nm grid, plus top50 minima. Output checkpointed every 10 fiber-λ points.
- `v57_candidate_schedule_coverage_postprocess_v1.py`: filters the direct all-order geometry to saved branch-segment candidate orders.
- `v57_pixel_area_patch_v1.py`: failed NameError (`cx` not defined); preserved as invalid.
- `v57_pixel_area_patch_v2.py`: direct tilted-plane RS over fixed global 9µm sensor pixel area for a 3×3 pixel local patch; midpoint subpixel levels 3 and 5; command `python v57_pixel_area_patch_v2.py 512 4096 1 19`. Current run writes per-node checkpoints.

## Key outputs

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_midpoint_top50_fine_recheck_v1/`
- `.../v57_all_order_handoff_coverage_recheck_v1/`
- `.../v57_candidate_schedule_coverage_postprocess_v1/`
- `.../v57_pixel_area_patch_v1/` (failed log retained)
- `.../v57_pixel_area_patch_v2/` (node1 checkpoint complete; node19 pending at checkpoint time)
- high-resolution RS anchors: `.../v57_fullcore_direct_RS_line_v3_fullwindow/nr512_nphi4096/` and `nr1024_nphi8192/`.

## Verification scope

Python bytecode compilation passed for new runners. Handoff/all-order geometric scans completed and hashes are in the paired checkpoint markdown. Pixel-area work is a local diagnostic only. Candidate branch-segment schedule is a geometry-derived candidate list; no diffraction efficiency/order assignment is available. 37-node complete core, NA continuum, physical obstruction bodies, 9µm full fixed extraction and 200–600nm worst-FWHM convergence remain incomplete. Do not claim PASS/FAIL from these local diagnostics.
