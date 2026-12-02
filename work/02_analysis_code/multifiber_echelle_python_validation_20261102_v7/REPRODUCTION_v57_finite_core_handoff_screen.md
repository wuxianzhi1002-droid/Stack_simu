# Reproduction: v57 finite-source handoff screening

## Goal and scope

Screen finite 400 µm fiber-core source positions across full-band detector-edge handoffs and low-margin cases. The fixed model is v57. The method traces center/chief directions only; it is a coarse geometric screen and is not a full NA, diffraction, throughput, or LSF qualification.

## Environment and command

Existing Python 3.12.4, NumPy 1.26.4, SciPy 1.13.1; no packages installed. From the repository root:

```powershell
python -X utf8 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v2_absolute_nodes.py
```

Completed v2 runner SHA-256: `D349821008F61CD45CC01F77882A7459C4993E8B4A5627EE68B2E487804B0EB4`. It completed 6,606 fiber/order/wavelength cases and 37,830 direct traces in 30.94 s. Result JSON SHA-256 `8B0736FF8B58C2ABC88629E8A3ACC5C217D346B9C50AAFD3FE0AF93D73388FC7`; path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_finite_core_handoff_screen_v2_absolute_nodes.json`.

## Inputs

- Frozen v57 ZMX: `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB`.
- v53 surface table: `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5`.
- v60 source-node table SHA-256 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`, with 37 equal-area-weight nodes per fiber (each 1/37). Coordinates `field_x_mm, field_y_mm` are absolute object-space node positions and must be used directly. Centers from median `(field_x_mm-offset_x_mm, field_y_mm-offset_y_mm)` are `(0,−1.6)…(0,+1.6)` mm. Node radii are 0.0232495–0.1986441 mm from center, within the nominal 0.2 mm source radius.
- Candidate schedule SHA-256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238` (739 brackets/722 coalesced windows; built from v57 centerline results).

## Sampling and result

For handoff windows, trace the changing order and its two neighbors at left/mid/right wavelength probes with five source sentinels drawn from the saved 37-node stencil. At the 50 lowest centerline-margin cases, trace those orders across all 37 source nodes. Chief direction is `[0,0,1]`. The 739 in-array handoff-side probes have minimum sentinel acceptance 0.432. At the 50 low-margin target-order checks, single-order acceptance is 0.432–0.730; e.g. f5/m60/365.5 nm accepts 17/37 (0.459), f2/m61/373 nm 18/37 (0.486), and f1/m102/215.5 nm 16/37 (0.432). The recorded target order ±1 union reaches all 37 nodes at all 50 sampled wavelength cases. This is an ideal geometric union only; no wavelength-to-order assignment, efficiency, throughput, NA cone, PSF/LSF, extraction crosstalk, or opaque mechanical bodies is included. The 5/37/3-point finite grids do not bound continuous-source or continuous-wavelength errors.

## Retained failed prototype

`v57_finite_core_handoff_screen_v1.py` and result `v57_finite_core_handoff_screen_v1.json` are retained. v1 incorrectly subtracted source offsets from already absolute source coordinates, collapsing all nodes to the center. v1 output hash is `56F89965A9E52E7C243A62545442826EE5B8FB2A5938C9151EBC1B07F24BFD7C`; it is invalid and must not be used.


## Detector active-pixel boundary follow-up

`v57_pupil_fft_fullwindow.window_map` can map a local patch whose global pixel indices extend outside the actual array. Such pixels must be removed for physical detector throughput/LSF. The f5/365.5nm/m60 edge anchor was reprocessed using `v57_detector_active_mask_postprocess_v3.py`: the global valid rule is `0 <= ix < 8192` and `0 <= iy < 8192`; the boundary control `[-1,0,8191,8192]` maps to `[false,true,true,false]`. No clipped flux was renormalized. Fiber-center chief maps to global pixel (8194, approximately 2597); only 23 columns of a 51² patch and 48 columns of a 101² patch lie on the detector.

The full 101² masked result reuses 28 saved raw per-source maps from the interrupted v7 run (file hashes in `checkpoint_invalid_unmasked_pixel_pipeline.json`) and computes nodes 29–37 with `v57_fullcore_active_masked_continuation_v2.py`. Output hashes and cache references are embedded in its JSON. At 51/61/81/101 windows, active-array Parseval capture is 42.7409/43.9850/44.6867/44.8994%; FWHM is 0.0179780/0.0179889/0.0179999/0.0180065 nm. Window tail capture is small (81→101 adds 0.213% total power; edge ring at 101 is 0.0310% of captured power), but total received power is only about 44.9% for this order and center-core quadrature. This is a local geometry/diffraction result, not instrument throughput certification.

Do not reuse unmasked v5/v7 full-core aggregates as detector results. Their raw per-node maps may be clipped with the active mask when the same global pixel origin is used; all v7 partial node maps and process status are preserved as a failed-pipeline checkpoint.
