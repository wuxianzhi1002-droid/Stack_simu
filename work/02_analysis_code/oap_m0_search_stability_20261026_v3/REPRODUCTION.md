# M0 search strategy sensitivity v2

## Scope and controls

Independent continuation of `TASK_M0_SEARCH_REPAIR_20261026_01`. Stage A is the v1 local post-hoc audit. This v2 runs no more than eight new M0 inversions on one rented RTX 4090 and reuses only the already saved GH5/GH7/GH9 observations. It does not generate spectra, change M0, change thresholds, use truth/recovered parameters as starts, or claim FW/FG fullband tests.

- B1: GH9 seed 2026102503, add profile-scan minima to local starts (`S_init`); keep the fresh DE population unchanged.
- B2: same GH9 observation and seed, exact full-vector candidate dedup (`S_dedup`), no profile scan.
- C1–C6: `S_both` (profile local starts plus exact full-vector dedup) on GH5/GH7/GH9 × seeds 2026102503/2504.
- Each run independently creates a fresh seeded bounds-uniform 56×7 DE population and four fresh bounds-uniform local starts; DE limit 40 generations, unchanged loss/bounds, at most 12 selected local candidates. Profile scan is three fixed film-fraction templates × 501 samples over L=95–105 μm and contributes only after DE to local starts.
- Historical S0 controls exist for GH9 seeds 2503 and 2504. GH5/GH7 seeds 2503/2504 have no same-seed S0 controls; do not report them as paired strategy effects.

## Inputs and exact code

Support arrays and three observations are explicit byte copies from the original v1/v4 sources. Source paths, expected input SHA256, and copied file hashes are in `package_manifest.json`. Frozen backend modules are copied unchanged. No large field data or environment is copied. All scripts used to execute, launch, collect and analyze are kept in `code/`.

## Cloud identity and commands

SSH alias `GPU-cloud4090`; expected machine-id `0e62539d025cd1a765069ab2265665d0`; persistent disk UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`; current preflight GPU UUID is embedded in `code/launch_remote.sh` and verified again at launch. Environment: existing `/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment` (Python/CuPy/SciPy recorded in remote manifest). Remote code root: `/mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3`; result run: `runs/run_20261026_02`.

From repository root, transfer explicit package paths (no mirror/delete flags):

```powershell
ssh -F C:\Users\wuxianzhi\paratera_config -o BatchMode=yes -o ConnectTimeout=20 GPU-cloud4090 'test ! -e /mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3 && mkdir -p /mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3/runs/run_20261026_02'
scp -F C:\Users\wuxianzhi\paratera_config -r work/02_analysis_code/oap_m0_search_stability_20261026_v3/code work/02_analysis_code/oap_m0_search_stability_20261026_v3/frozen work/02_analysis_code/oap_m0_search_stability_20261026_v3/data GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3/
scp -F C:\Users\wuxianzhi\paratera_config work/02_analysis_code/oap_m0_search_stability_20261026_v3/package_manifest.json work/02_analysis_code/oap_m0_search_stability_20261026_v3/package.sha256 work/02_analysis_code/oap_m0_search_stability_20261026_v3/case_plan.json work/02_analysis_code/oap_m0_search_stability_20261026_v3/REPRODUCTION.md GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3/
```

Verify package using `ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 'cd /mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3 && sha256sum -c package.sha256'`. Launch exactly once after confirming no process/lock and expected machine/GPU/disk identities:

```powershell
ssh -F C:\Users\wuxianzhi\paratera_config GPU-cloud4090 'nohup bash /mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3/code/launch_remote.sh run_20261026_02 > /mnt/stack_simu_data/STACK_simu/oap_m0_search_stability_20261026_v3/runs/run_20261026_02/launcher.log 2>&1 < /dev/null & echo $!'
```

The launcher checks identity and hashes, sets `LD_LIBRARY_PATH` from existing CUDA runtime/NVRTC/cuFFT/cuBLAS libraries in the frozen environment (no package installation), limits visibility to one GPU, and takes the shared `flock`; it runs sequentially with 3300 s soft and 3500 s hard limits. v2 was preserved after its first case failed before qualification/optimizer because NVRTC was not on the dynamic loader path; v3 is the independent launcher fix. It does not auto-retry an interrupted/failed attempt. Monitor only that run's `batch_progress.json` and case outputs. Once terminal and the process/lock are gone, collect the exact run directory to the matching local results path with `scp -r`.

Analyze returned files only after collection:

```powershell
D:/Users/wuxianzhi/anaconda3/python.exe work/02_analysis_code/oap_m0_search_stability_20261026_v3/code/analyze_strategy_results.py --project-root D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu --run-dir D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/run_20261026_02 --output-dir D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu/work/04_results_and_datasets/oap_m0_search_stability_20261026_v3/analysis_01
```

Qualification is the required strict callback/CPU-GPU/Jacobian closure; passing it does not prove global uniqueness, physical source validity, or experimental accuracy. FW/FG still lack matching native fullband input; no three-point interpolation is used.