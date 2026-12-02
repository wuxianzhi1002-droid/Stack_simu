# Virtual patch ROI growth p601: f5/m56/391.5 nm

## Purpose and status
This is a nested ROI-growth diagnostic following p401 for the same branch/wavelength and same frozen physical propagation. It does not validate the full optical system or resolve the full-band target. p401 parent outputs and node-level integrity audit are retained.

## Bound parameters and inputs
- Producer `branch_stream_virtual_patch_response_producer_v1.py`, SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`.
- Context `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_map_extension_v1/f5_m56_row0001_mapped.json`, SHA256 `C24864378530B5DD935DAF131661F3C9468FA925909B9C5989820B269DFABE07`.
- Operator schedule manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json`, SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`; candidate schedule SHA256 `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`.
- Parameters: f5/m56/391.5nm, handoff 681 left calibration, NR64×Nphi128, patch601×601, GL3×3, 9µm pixels, 37 source nodes, float64/complex128. The entire virtual grid is integrated before splitting active indices [0,8191] and off-detector power.
- p401 parent: response SHA256 `E333A179F1AF83F32F216D804BFA60824A0661BF678898CF71926B746145363B`; checkpoint SHA256 `6F47FB5DCB6F5798FE75CE960F28ECE63D66EB8D39FE3FD30266E1DCB8C70CE8`; map SHA256 `44CCA587FD79CAFEF45A5589799FCEDE1C6357663EE873741A81567AF1062C09`; independent audit SHA256 `554050DC4C5DE39605CD4D54AA566A296D113E85C5FD78C73BC48A626FC3E896`.

## Remote run
Host `cvm-para-ubuntu-20261020195904`, RTX4090, `/dev/vdb` 50GiB mounted at `/mnt/stack_simu_data`. Fresh output `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_v1/full37_gpu/`; log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_v1/logs/full37_gpu.log`; manifest is colocated as `run_manifest.json`.

Command from remote project root:
```sh
V57_STREAM_OUT_DIR=<new p601 full37 output> \
V57_OPERATOR_CONTEXT_JSON=<bound f5_m56_row0001_mapped.json> \
V57_RESPONSE_ROLE=nominal_calibration_pilot V57_KEEP_RESPONSE_MAP=1 \
PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs \
/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python -u \
work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py \
64 128 601 3 gpu all 391.5 56 5
```
Wrapper PID 407447, Python PID 407449. At UTC 05:55 checkpoint was 4/37, SHA256 `10267D9488433ACCF80B98DBC64B6FAEAD81457E7A6231D3EEDA63B473376766`; node4 map SHA256 `2D98C55A40C5E091223A828DA50F5EDC8D16A214703EE02A50F75CBD93BE007D`; accumulator SHA256 `72939CE5C0549E1CE7508F4F73A24CB629890CF9755A39C5C4277CDDC90BFC74`; elapsed 166.0s. GPU 100%/950MiB, disk 50GiB total/~24GiB free. Projected remaining ~23 minutes, update with observed throughput.

## Acceptance boundary
The p401 profile result was truncated: 119 active x columns and active-profile FWHM 1071.77µm, nearly the available detector extent 1071µm; only 26.535% of the cross-strip profile was captured on the active detector, while off-array integrated power was 70.515%. p601 tests the sensitivity to a larger virtual ROI and preserves the same active/off global-index split. Compare p401→p601 shared crop, perimeter flux, W90 and profile, then grow to p801 if still changing. Do not freeze W from this single row. The official handoff plan marks 391.5nm as an m56 left calibration endpoint (`inside_active_array=false`, edge margin -0.707975mm); it does not designate m57/m58 as substitutes.

## Progress checkpoint UTC 05:58
The nested p601 full37 GPU run is active under wrapper/worker PIDs 407447/407449, checkpoint 7/37. Checkpoint SHA256 `1FDF22962CA7D08FE6EA3E1E8C5A74A317FA8D8917419E020493D6BD38CC0D85`; node7 map SHA256 `1FDD4643F1127F614BC3F1685FB7DA3C7CF05961B7D84E05BF344508CE50F517`; accumulator SHA256 `A753ABCDEA554AF22BB9F290CDF1B66A1AAA68AB626A548224E256630B39AE2F`. Elapsed 289.5 s; GPU 100%/1088MiB; disk 50GiB/24GiB free; estimated ~21 min remain.

P601 progress UTC 06:19: checkpoint 9/37 under PIDs 407447/407449; checkpoint SHA256 `BB2C51075E8DBE8967C4188CA76869619DEF31A545ED61420DB120784066FC62`; node9 map `8D7822FB448EC43A8F73AB6CB56C230AFD961C079515315E2398998571D5461D`; accumulator `E511433AE4DEFC875B29FB146F92F7C3918211F338FACC8B03C4C7EBF4D482EE`; elapsed 371.9s. GPU 100%/1088MiB, 50GiB disk/~24GiB free.

P601 progress UTC 06:22: full37 at 12/37 under PIDs 407447/407449. Checkpoint SHA256 `91B0A439DE6AABC0079746175DB89B6CDF1FCE699BFB9C5BD944B688F2994BFB`; node12 map `79A7FA1BB1A40E901A49A44FF7EB370111AB0F014E8693E11959E76DE73A726E`; accumulator `9FDFD6FBE719B2EA7EF7C38322CB8B57BAD12CACD2EF523A08EE3EC700D8EEB8`; elapsed 495.4s. GPU 100%/1088MiB; disk 50GiB/24GiB free; ETA ~17min.

P601 progress UTC 06:25: full37 at 15/37 under PIDs 407447/407449. Checkpoint SHA256 `2252E441924B0C59BF0A78F1942D8FA2F4786699CFB1AB1FB94597F0C9137985`; node15 map `5167B9173C0149D0AC1506468097809A38068DD7A105F5190A8BD87724F019CE`; accumulator `DF31978B70AED5488AFAD3109D8FDE5CD0496A51AE3A0442D36B4365B96AC800`; elapsed 618.9s. GPU 100%/1088MiB; disk 50GiB/~24GiB free.

P601 progress UTC 06:28: full37 at 18/37 under PIDs 407447/407449. Checkpoint SHA256 `C2A4C6E3C69A14C068E0A85FE9BE31E84C9DDA102A247132CBBAF60634C2E7EC`; node18 map `7AA7E58BFC6BDA078D635D06BB1069E6CDF5F08BCB9B9EACB6FB6AC324C31DDD`; accumulator `F839BA54B6333AF2ED803A4B57B6CB130DE385E7FBDD46D80DDCDB7A37395BCF`; elapsed 742.5s. CPU ~103%; GPU sample 0%/1088MiB, disk 50GiB/~24GiB free.

Progress checkpoint UTC 06:33: p601 full37 active under PIDs 407447/407449, 22/37. Checkpoint SHA256 `7E77D993D089693F308D015DE9724E14E0377AD4DD2A12D8D48A6604942593DD`; node22 map `6FD983D134263DD40349670A3664C98E7C311AA63BE01EE43E199E16D6B66226`; accumulator `B6F64FF00482831F0D0A3D43D9040DC880CA5673B4EAF1B9226058031B1DFBB6`; elapsed 907.3s. GPU 88%/1088MiB; disk 50GiB/24GiB free; ETA ~11min.

Progress checkpoint UTC 06:36: p601 full37 active under PIDs 407447/407449, 25/37. Checkpoint SHA256 `2D283909906E9FC91DF16F462892D4E583EFE62FED748B9FA1A98D814D31907A`; node25 map `9216F7A977A9FE3DAE953B1FD0287D0037417BAA4BFBCBA25F70B0A7AB1493BB`; accumulator `01B11BA40432DE6F30D27430A90217508FD904EAC1544460C1E8133ED335D430`; elapsed 1031.0s. GPU 100%/1088MiB; disk 50GiB/~24GiB free; ETA ~8min.

Progress checkpoint UTC 06:40: p601 full37 active under PIDs 407447/407449, 27/37. Checkpoint SHA256 `7D2C3BD68D8A3E45323964D51602A5CE34BD2FCE0DCC177BF4FF2727D3EFEBB0`; node27 map `D58F6068616BB2478AFAC65328AADC5D47B86579CD2370266F6B0F82DA6F1D4E`; accumulator `C9B65EDDD52703AC3CC7398B252CF09BC5C8C6FA46BBD40E116F501B97B8D9E6`; elapsed 1113.4s. GPU 100%/1088MiB; disk 50GiB/~24GiB free; ETA ~7min.
