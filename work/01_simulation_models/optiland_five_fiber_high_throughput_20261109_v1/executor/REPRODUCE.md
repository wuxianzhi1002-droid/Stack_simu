# Stage 3A throughput geometry reproduction

Task: `TASK_OPTILAND_FIVE_FIBER_HIGH_THROUGHPUT_20261109_03A`. This executor package contains projected-etendue/beam-size calculations and a bounded native echelle interaction screen. It is not a full-instrument throughput or resolution qualification.

## Run

From repository root in PowerShell:

```powershell
$py = "work/06_environment/open_optics_validation_20261001/Scripts/python.exe"
& $py -B "work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/executor/calculate_throughput_geometry_v2.py" *> "work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/executor/throughput_v2_stdout.log"
```

Environment used: Python 3.12 / NumPy and installed Optiland 0.6.2 distribution (module 0.6.1); no installation or remote run. The script explicitly maps `f_col_mm` to source angle and applies the existing -15 degree coordinate transform once. It does not call the old `make_rays`, which hardcodes 300 mm.

## Inputs and calculation

Frozen source conditions: five 200 um circular cores, 400 um OD, NA=0.22, 0.8 mm physical center pitch (centers -1.6, -0.8, 0, +0.8, +1.6 mm); echelle 54.49 lines/mm, blaze 46 degrees, gamma 7.5 degrees, orders 44-131 over 200-600 nm. Input radiance is uniform across core area and the full NA disk. Angular fractions use `eta=(NAacc/0.22)^2`; `G=A*pi*NA^2` in air. Beam sizing reports sine-condition `D=2*f*NA` and thin-lens-cone `D=2*f*tan(asin(NA))`.

The native Optiland screen uses 3 representative wavelength/order cases (200.1 nm/m131, 400 nm/m65, 599.9 nm/m44), 3 explicit focal lengths (300/1800/2400 mm), 5 fibers, 32 equal-area core samples/fiber, and a fixed 25 mm pupil represented by 32 area samples: 46,080 rays total. Each saved ray includes source ID, source/core and pupil positions, incident/outgoing directions, order, wavelength, focal length, alive flag, and absolute input weight. The 25 mm pupil's physical angular fraction is used as ray weight; it is not renormalized to 60 percent. The native trial traces only the echelle interaction and does not model its physical aperture or the downstream prism/camera.

## Outputs and evidence boundaries

- `throughput_geometry_v2.json`: parameters, etendue, 60/80 percent aperture estimates, linewidth estimates, input hashes, and parent-thread evidence hashes.
- `throughput_native_grating_rays_v2.npz`: per-ray source/pupil positions, directions, IDs, weights and native interaction states.
- `calculate_throughput_geometry_v2.py`: actual code used.
- `throughput_v2_stdout.log`: execution log.
- `manifest_stage3a_v2.json`: output hashes.

The parent thread's independent exact-3D etendue/resolution tradeoff and physical entrance/OAP/grating checks are cited in the JSON by path and SHA256. Those results establish bounded entrance/front-end geometry only. They do not include the cross-dispersing prism, camera, CCD, diffraction PSF, or full-band extraction. Native full-NA point sampling was not converged (reported separately); projected-surface integration converged numerically for the stated entrance geometry.

`calculate_throughput_geometry_v1.py` and its JSON/NPZ are retained as exploratory artifacts but are superseded: v1 used an incorrect uniform-solid-angle measure for uniform radiance and reported inherited 0.4 mm preview pitch metadata although the ray centers were 0.8 mm apart. Use v2 for the corrected executor result.

Historical note: during the first correction cycle, the initial v1 script/output was edited in place before the v2 version was forked. The current v1 files are retained but are not a byte-for-byte archive of the very first exploratory run; use v2 as authoritative.
