# Reproduction: exact Numba acceleration of v57 direct RS

## Purpose
Test a fused, parallel CPU implementation of the existing scalar direct Rayleigh-Sommerfeld pixel-area integral. The mathematical kernel, source/pupil model, phase, obliquity, sensor coordinates, 3×3 Gauss-Legendre pixel-area integral, and saved p201 node-01 reference are unchanged. This is a throughput/equivalence experiment, not an acceptance run.

## Environment
- Windows PowerShell; project root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`.
- Python `D:\Users\wuxianzhi\anaconda3\python.exe`; NumPy 1.26.4, SciPy 1.13.1, Numba installed. No package was installed.
- Inputs: v57 ZMX, v60 37-node source table, `wavefront_huygens_pilot.py`, and immutable f5/400nm/m56 p201 node-01 NPZ. The executable records SHA256s in output.

## Commands
Small equivalence smoke (12 representative pixels; same nine subpixel samples per pixel):
`python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py --mode smoke --threads 2`

Full node-01 map replay (201×201 pixels; independent output; checkpoint every four detector rows):
`python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py --mode node1 --node 1 --threads 2 --rows-per-chunk 4`

## Outputs
- Smoke: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/smoke_node01.json`.
- Full replay: `.../v57_numba_exact_rs_speed_check_v1/node01_p201/`; `checkpoint.json` and `checkpoint.npz` bind completed row prefix and model/input hashes.
- Launch logs: `.../v57_numba_exact_rs_speed_check_v1/launch_node1_p201/`.

## Validation status
- `py_compile` passed. Smoke matched 12 stored direct-RS pixels with maximum relative absolute difference `6.420262448908216e-15` (Numba 2-thread run, 1.0747 s). This verifies only a representative pixel subset.
- A full 201² map/Profile/FWHM comparison is running separately; do not infer its outcome before the result and hashes are checked.
- Numba is an exact-kernel implementation route, not the requested FFT/CZT/NUFFT approximation. A simple Fresnel FFT is not substituted because the v57 pupil-to-sensor chief-ray incidence is about 32° from the sensor normal and the curved pupil has appreciable axial sag; a planar paraxial FFT would change the geometry/model.
- No full-band extraction or FWHM acceptance follows from this benchmark.
