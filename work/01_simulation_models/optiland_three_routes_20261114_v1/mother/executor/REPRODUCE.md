# Reproduction — TASK_OPTILAND_THREE_ROUTES_20261114_01

Run from the repository root with the frozen local environment:

```powershell
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'; $env:NUMEXPR_NUM_THREADS='1'
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/run_fullband_baseline_v2.py' --all-orders
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/baseline_refinement_native_v2.py'
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/baseline_edge_guard_v3.py'
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' 'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/finalize_common_baseline_v1.py'
```

The shipped output already contains completed runs. To reproduce without overwriting it, copy the executor scripts/configuration to an empty sibling executor folder at the same directory depth. The fullband runner resumes only checkpoint+raw pairs whose hashes and wavelength match. Preserve existing raw, failed logs, and edge guard versions. Use one process and BLAS/OMP=1.

Frozen inputs are listed in `input_manifest_mother_v1.json`; source snapshot bindings are in task `dispatch/input_manifest_v1.json`. Runtime input hashes were checked before trace and rechecked for this handoff. Python/package versions are in `environment_versions_v1.json`. There was no remote run or dependency installation.

The baseline consists of two serial native Optiland segments joined at the real entrance OAP reflected hit/direction: source facets→native f75 OAP, then native echelle→frozen CaF2 faces→native f450 camera OAP→fixed CCD. It does not use the old ideal f300 entrance. The main ray-node population uses full 200 µm cores, five physical fiber centers, and 32×48 equal-area core/pupil quadrature. Edge guard rays have exactly zero statistical weight; unit indicator values only allow geometry to be traced. They must never be added to power tables.

Validation achieved: L1 native execution; finite L2 population/hash checks, edge-radius audit, selected local sampling comparisons, and detector overlap witness audit. A4 PSF/LSF resolution, continuous envelope convergence, full optical throughput and manufacturing gates remain unvalidated/failed as recorded in `COMMON_BASELINE_READY.md`.
