# Independent review reproduction
Run from repository root: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/review/audit_geometry_v1.py`.
Inputs: original run_manifest and88 central/88five raw rays, decisive original direct rays/17node rays and detector geometry. Outputs: independent_geometry_audit_v1.json. No original files changed. Deterministic, no RNG, max4numericalthreads. Original metadata problems are recorded rather than silently substituted. Exact signed SAT-gap convergence is not inferred from shared-pixel zero distance.

Actual native replay command: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_adaptation_20261109_v1/review/audit_native_subset_v1.py`. PASS18rays; source and detector coordinates compare to immutable original data. No original files written; no RNG.

Additional actually executed commands with the same runtime and -B -X utf8:
- audit_native_collision_v1.py: two new native rays prove shared physical pixel(892,1878), PASS. NumPy1.26 emits a harmless array-to-float deprecation warning; execution succeeded and numerical values are retained.
- audit_metadata_v3.py: source mapping passed but flagged three authorized append-only wiki changes; failed report retained.
- audit_metadata_v3_r2.py: checks immutable original scientific files and exact preserved wiki prefixes; all90 source sidecars PASS.
- audit_metadata_v3_final.py: also binds15 supplemental artifacts and final source manifest; PASS.
- finalize_stage1_review.py: checks successful evidence before writing final root review/state, then separately freezes root review artifacts. No original science file writes or new optical phase.
