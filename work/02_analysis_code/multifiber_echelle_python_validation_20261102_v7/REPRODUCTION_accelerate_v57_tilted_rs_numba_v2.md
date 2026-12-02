# Reproduction: parameterized exact Numba direct-RS replay

- Code: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v2.py`.
- Purpose: version 1 exact direct-RS Numba replay with an explicit `--patch` size for a future independent p401 output. It does not modify the v1 runner or active p401 direct-RS process.
- Dependencies: existing Python/NumPy/SciPy/Numba environment; no installation.
- Static checks run: `python -m py_compile .../accelerate_v57_tilted_rs_numba_v2.py`; `python .../accelerate_v57_tilted_rs_numba_v2.py --help`. Both passed. No numerical p401 calculation has been launched from v2 yet.
- Future command after resource/model equivalence gate: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v2.py --mode node1 --node 1 --patch 401 --threads 2 --rows-per-chunk 4`. Output is a new `node01_p401` directory under `v57_numba_exact_rs_speed_check_v1/`. This command is intentionally not claimed as executed.
- Inputs are the same task-bound v57 ZMX, v60 source-node table, `wavefront_huygens_pilot.py` and direct-RS pupil model. For p401, numerical direct-RS full-map comparison remains pending until PID14836 writes its node output.
