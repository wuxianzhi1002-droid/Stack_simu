# C1a native run reproduction and status

Task: `TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / C1a`

## Frozen inputs and scope

Runner `run_c1a_batch_v3.py` checks the SHA-256 of `dispatch/stage_C1A_all_orders_coarse_v1.json` and every `frozen_inputs` entry before it runs. It consumes only the frozen 255 coarse targets (nodes 0/8/16), with 28 verified native reuse cases and 227 new-native targets. This is a coarse 3-node native stage, not the 17-node full-band or C1b stage.

## Environment and command

Windows PowerShell, repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`. Python: `work/06_environment/open_optics_validation_20261001/Scripts/python.exe`; `-B -X utf8`; one serial process, no GPU or remote host. Command:

```powershell
& 'work/06_environment/open_optics_validation_20261001/Scripts/python.exe' -B -X utf8 'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/c1a/run_c1a_batch_v3.py'
```

The continuation resumed only missing targets, registering and hashing four previously completed smoke cases and restoring five missing reuse records. It executed 42 genuinely missing new-native targets; no already-completed target was re-traced in this continuation. Two blue smoke cases had also been executed by batch v1 before interruption; both timing records are retained and the raw SHA-256 hashes match.

## Result and evidence

`results/C1a_case_index_v2.json`: 255 unique target IDs; 227 new-native cases and 28 reused cases. Each new native source retains 23,445 records (15,360 science and 8,085 zero-weight geometry controls); native audit is PASS for all new cases. Reused B3 native and mapped raw hashes match frozen source indices. All eight frozen input hashes match.

`checkpoints/C1a_progress_v2.json` records `NATIVE_255_COMPLETE_PENDING_PARENT_REVIEW`. `C1a_progress_v1.json` is preserved with its historical `RUNNING` state. Runner source SHA-256: `18fe dE5b91d688357eb711b1ac1866a11371a702f9e99e0e8c91b5383fe78066` (remove the display space: `18fede5b91d688357eb711b1ac1866a11371a702f9e99e0e8c91b5383fe78066`).

This delivery covers only native target completeness, source/hash/physics and actual execution records. Newly computed camera mapping, spectral envelope, F2, CCD receipt, resolution, and C1b/full17 remain outside this handoff.
