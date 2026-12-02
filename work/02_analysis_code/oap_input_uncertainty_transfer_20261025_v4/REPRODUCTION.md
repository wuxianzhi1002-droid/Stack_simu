# GH9 M0 inversion continuation (v4)

This isolated version reuses the completed GH9 observation produced by v3 and performs only the unchanged M0 inverse with two fresh seeds. It carries the exact observation file plus F0 known/instrument/reference-calibration inputs, all SHA-verified. Both failed earlier attempts stopped before optimization; seed IDs 2026102503/2504 therefore remain unused by any completed search. No older candidate initializes either search.

Before launch, verify all five inputs with `sha256sum -c data/input_files.sha256`, and confirm the copied known.json matches the F0 known configuration. The GH9 observation itself is copied from the completed v3 output, hash 8bb3275d18c5a729c635feacb0817b0bffe9da6705546bfde9316cfbee7f93d0. Then use the command below on authenticated GPU-cloud4090:
- bash code/launch_inverse_gh9.sh gh9_inverse_03

Each invocation uses a 3300 second soft budget and 3500 second hard timeout. Continuation does not automatically extend total budget. Launchers check persistent disk UUID, recorded machine/GPU IDs, GPU model and shared lock. Any identity change requires verification first.

Outputs are engineering numerical-sensitivity results, not measured source statistics or certified apparatus results. Existing qualification gates remain unchanged.
