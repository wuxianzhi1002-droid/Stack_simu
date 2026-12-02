# v7 ellipse propagation control checkpoint

Date: 2026-11-02 23:55 Asia/Shanghai (local estimate from process start/status; see live process below).

## Identity and input hashes
The analytical control geometry is matched to the v57 anchor `400 nm / order 56 / fiber 1 / source node 21` and the same detector coordinate convention. The input anchors resolved by the v7 pilot are:

| Input | SHA-256 |
|---|---|
| `work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx` | `DDCBBED83EFC1656B5EDC7170BDBBAA61C306C23F2A4B44AC659D04E98F9AEEB` |
| `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53/surface_table.json` | `66A10D25B4E2BFB9087C9F9C5E86A0F0724CD7A2DD57FB1413787C96CC8ED6E5` |
| `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v60/source_node_table.json` | `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B` |
| `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json` | `E7BA7E7EB3113A5590D02BFBD2DA05E7920F69A9B99A554CAB1674EA3CE90BDD` |

The last item supplies the previously selected material/configuration metadata only; the ellipse analytical pupil itself is not a replacement for v57.

## Reproduction environment
Python 3.12.4 (Anaconda), NumPy 1.26.4, SciPy 1.13.1; matplotlib/Pillow are present but not used by the numerical scripts. No packages installed. Commands and fixed-case definition are in `REPRODUCTION_ellipse_RS_controls.md`.

## 4096 and 16384 results
Scripts and output JSONs have same-stem names `direct_rs_vs_ellipse_airy_control_4096` and `_16384`. The JSONs store full raw direct-RS and analytic 21x21 detector pixel maps. At 16384, dispersion/cross-dispersion pixel-integrated FWHM are 9.41880/13.68205 um; analytic Airy values are 9.39746/13.63254 um. Normalized-map maximum/RMS differences are 0.0629%/0.0204%. Edge-pixel energy is 1.1221% for direct RS versus 0.0667% for Airy, so the energy-window criterion is still not met. This validates only an ideal-ellipse numerical control, not instrument performance.

## Current run
`direct_rs_vs_ellipse_airy_control_32768.py` is executing as Python PID 18932, priority BelowNormal; latest checked CPU time 150.8 s and working set 380 MB. It uses the same detector patch and 0.5 um subpixel integration with 32768 deterministic ellipse cells. It has not written a partial JSON; output is written on successful completion. Do not start a parallel Python propagation run before it exits. No OpticStudio/v71 process or directory was touched.
