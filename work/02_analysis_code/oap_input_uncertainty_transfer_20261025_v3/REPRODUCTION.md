# GH9 finite-source continuation (v3)

This isolated version adds only deterministic 9x9 Gauss-Hermite source quadrature (81 source positions) to the prior FQ GH7 run. It preserves F0 native fields, config, materials, sample, receiver, ILS, normalization and fixed-reference calibration, plus the same M0 bounds/loss/optimizer budget. It reads the same 93 hashed native fields listed in the F0 manifest. GH3/GH5 caches are read-only from F0 and GH7 caches from the prior FQ run. New M0 searches use two new independent seeds; no old candidate is an initialization.

Before launch, run code/audit_cache_sources.py against the F0 and prior GH7 roots to verify all 93 source files and exact reusable GH3/GH5/GH7 cache identities. Save its JSON under output/preflight_cache_audit.json. For M0 inversion, the version root must also contain data/instrument.json, data/instrument.npz and data/reference_calibration.npz copied from the same F0 input and verified with data/input_files.sha256. Then use the commands below on authenticated GPU-cloud4090:
- bash code/launch_gh9.sh gh9_fq_01
- If it exits 75 with needs_continuation, the process is gone and the GPU lock is free, continue with a new ID such as gh9_fq_02.
- After output/continuation.json is complete and fullband NPZ/report hashes validate, run bash code/launch_inverse_gh9.sh gh9_inverse_01.

Each invocation uses a 3300 second soft budget and 3500 second hard timeout. Continuation does not automatically extend total budget. Launchers check persistent disk UUID, recorded machine/GPU IDs, GPU model and shared lock. Any identity change requires verification first.

Outputs are engineering numerical-sensitivity results, not measured source statistics or certified apparatus results. Existing qualification gates remain unchanged.
