# C1a UV121 local refinement reproduction

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1a_UV121`.

Command from repository root (Windows PowerShell):

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1a_UV121_local_v1.py'
```

Environment: repository Python runtime at `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`, serial CPU. Runner SHA-256: `22e78aecd72b526c0e58874cbf28df7c260f77f7579744214f2ab35117e024a5`. Frozen target config `dispatch/stage_C1A_UV121_refine_v1.json` SHA-256: `6b8da20634bc4701c3db9e8e6c5f6f0a83b576a104ef93dfcd905915eff59db1`.

Execution completed 17 m121 nodes: 14 native cases computed and audited, 3 exact existing cases reused. Each native input retained its frozen 23,445 source/control records. All 17 case IDs, node indices, wavelengths, B2/B3 hashes, and reused mapped hashes were verified against the config.

Outputs: `results/C1a_uv121_case_index_v1.json`, `results/C1a_uv121_summary_v1.json`, and per-case native raw under `raw/`. The result is local finite data for parent review only; mixed-spectrum clearance and downstream body audit remain for parent review. This does not complete 17-node sampling across all orders or establish PSF/resolution qualification.
