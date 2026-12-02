# Virtual patch f5/m56/391.5 nm p401: closure and full37 execution (v3)

## Status
The node19 semantic gate passed on 2026-11-04. A fresh full37 GPU run is active; it is an edge/coverage diagnostic for one calibration row, not an acceptance result. The full-band task remains in progress.

## Frozen inputs and implementation
- Producer: `branch_stream_virtual_patch_response_producer_v1.py`, SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`.
- Comparison: `compare_virtual_patch_node_closure_v2.py`, SHA256 `D98F112F8FD8EAC123F06D883EB38C7A5939EA2EC9C3B477BE0A5A3F805C9627`.
- Operator context: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_branchctx_f5m56_map_extension_v1/f5_m56_row0001_mapped.json`, SHA256 `C24864378530B5DD935DAF131661F3C9468FA925909B9C5989820B269DFABE07`.
- Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`.
- Parameters: f5, m56, 391.5 nm, handoff 681; NR64×Nphi128, virtual patch 401×401, GL3×3, pixel pitch 9µm, 37 equal-area source nodes, float64/complex128. The full requested global-index grid is integrated before partitioning detector indices [0,8191] into active and off-detector regions. Physical propagation and integration are unchanged.

## Node19 three-way semantic closure
Remote comparison JSON `.../virtual_patch_f5m56_391p5_p401_v1/node19_comparison_v2.json`, SHA256 `AE7D179C12F4D38FF5B741411F5B5C55A8C6C4E622572A12D7885998A4CD2659`; locally copied to `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/node19_artifacts/node19_comparison_v2.json` with the same SHA.

- Legacy clipped CPU active crop vs virtual CPU crop: same shape, pixelwise max absolute/RMS/relative error 0; canonical node digests match exactly.
- Virtual CPU vs GPU full map: shape and finite checks pass; normalized max absolute difference `5.164634350531149e-16`, normalized RMS `6.331171455773623e-17`, raw max absolute `1.4210854715202004e-13`, RMS `1.7420663618863927e-14`. Raw SHA digests differ due to floating summation order; numeric comparison passes.
- Power partition: virtual `10,305,086.229375925`; active `3,041,140.4179858` (29.5111%); off-detector `7,263,945.811390124` (70.4889%); energy closure absolute error 0. CPU/GPU active-power delta `4.66e-10`; off-power delta 0.
- This is an implementation gate for node19 only. It is not an optical acceptance result or a converged full-core response.

## Locally collected compact artifacts
`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/node19_artifacts/` preserves the comparison JSON and, in subfolders `legacy_cpu/`, `virtual_cpu/`, `virtual_gpu/`, each stage's checkpoint and accumulator. SHA256 values:
- Comparison JSON: `AE7D179C12F4D38FF5B741411F5B5C55A8C6C4E622572A12D7885998A4CD2659`.
- Legacy CPU checkpoint / accumulator: `744897CB7C52CA973A626D13939511233F38A76BA58A4E9E96675EFB448454FE` / `ABB70E35E62E1AA1F575B1ACCEE6B8B8536BDD9E17C297A0FB8E1CB98025DFCC`.
- Virtual CPU checkpoint / accumulator: `40ACE790C3A5041EE91EBECD0C20F6668B673ED885C19820085CF042CE4DC040` / `9FAB14C0E65B21DD73B224EFE505C86C2D6CC3DEE435C5079214F1A9ADFABC8A`.
- Virtual GPU checkpoint / accumulator: `D893C4B0ED8CDAA21472B305F4DCFB8641DA19F0825BE832F8A8ECB3B0CA3C3D` / `F074CF7AFB1537C6F3E76070218150A79F4A3A12521638B187358AC5ED7223D8`.

## Full37 GPU run
- Remote host verified: `cvm-para-ubuntu-20261020195904`, RTX4090, driver 525.105.17. `/dev/vdb` is mounted at `/mnt/stack_simu_data`, 50 GiB total, ~24 GiB available.
- Output is a new, previously absent path: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu/`.
- Log: `.../virtual_patch_f5m56_391p5_p401_v1/logs/full37_gpu.log`.
- Command (from remote project root): set `V57_STREAM_OUT_DIR` to the output above, `V57_OPERATOR_CONTEXT_JSON` to the bound context above, `V57_RESPONSE_ROLE=nominal_calibration_pilot`, `V57_KEEP_RESPONSE_MAP=1`, `PYTHONPATH=/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/python_pkgs`; run `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/venv/bin/python -u work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_virtual_patch_response_producer_v1.py 64 128 401 3 gpu all 391.5 56 5`.
- PID at launch: wrapper 401043, Python worker 401045. First three nodes completed in ~20.6/40.1/59.5 s; checkpoint status 3/37 at first progress audit; checkpoint SHA256 `D5B5B8BB6F504961B10AB631ED655CFBC644A26B08CEEC093BDA02E353356F29`. GPU 100%/964 MiB, ~24 GiB disk free. Initial ETA ~13 minutes from measured node19 throughput; update from actual progress before reporting completion.
- Preserve/check each checkpoint and output hash. Do not rerun completed nodes or reuse this output path for a separate run.

## Next scientific work
After full37, independently audit all 37 node hashes and calculate virtual/active/off-detector energy, ROI perimeter flux, W90/profile/FWHM indicators. The virtual window is not presumed closed; grow to p601/p801 or larger if edge/power indicators fail. Then prioritize 391.75/406.25 high-width candidates, 391.5/406.5 array-edge cases, and adjacent assigned orders at handoff. Full calibration schedule has 1,519 calibration responses across 375 branches and 794 holdouts; holdouts must use frozen per-branch W and never tune it. Full-band coverage and worst-FWHM convergence remain incomplete.

## Progress checkpoint (UTC 05:40)
Wrapper PID 401043, Python PID 401045; 10/37 nodes complete. Checkpoint SHA256 `81EC6E6A6BFDE1C7E18CBA7633EDDF47C2C3EA5E4B3E1D5E4FEDDFC7C5B89031DA`; node10 map SHA256 `5DCC738FFE692680CE4815062F593A2653F93F281A17BFD915650F0D108F0A47`; accumulator SHA256 `AEB5490C07494664680B1C2E39A5CB8DAAF1F83B625E35A1EA0CD73F8BF17D24`. Elapsed 195.4 s; RTX4090 100%/964MiB; data disk 50GiB total/24GiB free.

## Progress checkpoint (UTC 05:43)
Full37 GPU response remains active under wrapper/worker PIDs 401043/401045; 16/37 nodes completed. Node16 map SHA256 `F750555A0C4A9DC4E63F5821C3D0CDAFEA1D90D401BDF8543B749D6295DA7598`, accumulator SHA256 `C1A5345A2C2068C62D0E5614A8065EBC87621E2CEF6CA3E8F6942A78D5D3F61E`; checkpoint SHA256 `35B050FF0952CF11BFBAC94E8E26699EC09AACBFC59319110AFA5F4D37100BBA`. Elapsed 312.1 s; RTX4090 100%/964MiB; disk 50GiB total/24GiB free.

## Progress checkpoint (UTC 05:45)
Full37 response active under PIDs 401043/401045; 22/37 nodes complete. Node22 map SHA256 `703921773FAC6E304AAA2B8949447ED3B32F5AA3B9D30E5F21A6E0238C57B89A`, accumulator SHA256 `B3347CE7AC6516450614019B6D2015F4E8DA33771A83BB68805866541F4EFF5F`; checkpoint SHA256 `B6D0B7A21D620C09D2416FB308D2C5C8D1E5D314BDCA564CB5A9A06D60D837B6`. Elapsed 428.7 s; GPU 100%/964MiB; disk 50GiB/24GiB free.

## Progress checkpoint (UTC 05:49)
Full37 response active under PIDs 401043/401045; 27/37 nodes complete. Node27 map SHA256 `6F209A51A838B41139AA46C79E571B6BE8AAA620775FBDD89042611A414EBDA1`, accumulator SHA256 `698CB0AD5FCF49B97E95ACAD040B6B408B11BE0BF1884C4A7F59232D73B2E32D`; checkpoint SHA256 `B8276E6944D5885B670C849C83FAE341A5C31ACAF6FCEB1CFEF2A5347B6D0ADC`. Elapsed 525.9 s; GPU 100%/964MiB; disk 50GiB/24GiB free.

## Progress checkpoint (UTC 05:51)
Full37 active under PIDs 401043/401045; 32/37 complete. Node32 map SHA256 `227A02FC02F614FFCF50ECBF42DF88678BDF4DF19E41FB487394A50D64640DD7`, accumulator SHA256 `7A69B28F9246FA063B19351E5732BB4BAA6FD4AC05F3F5C6300511860E5323CB`; checkpoint SHA256 `C6417A98795CB68EEEF0211722B41A46277A2647187716CE4BDD38B781D56E03`. Elapsed 623.0 s; GPU 100%/964MiB; disk 50GiB/24GiB free.

## p601 progress checkpoint UTC 05:58
Nested p601 full37 remains active at 7/37 under PIDs 407447/407449; checkpoint SHA256 `1FDF22962CA7D08FE6EA3E1E8C5A74A317FA8D8917419E020493D6BD38CC0D85`; node7 map SHA256 `1FDD4643F1127F614BC3F1685FB7DA3C7CF05961B7D84E05BF344508CE50F517`; accumulator SHA256 `A753ABCDEA554AF22BB9F290CDF1B66A1AAA68AB626A548224E256630B39AE2F`. Elapsed 289.5 s; GPU 100%/1088MiB; data disk 50GiB/24GiB free; ETA about 21 minutes.

P601 progress UTC 06:19: checkpoint 9/37 under PIDs 407447/407449; checkpoint SHA256 `BB2C51075E8DBE8967C4188CA76869619DEF31A545ED61420DB120784066FC62`; node9 map `8D7822FB448EC43A8F73AB6CB56C230AFD961C079515315E2398998571D5461D`; accumulator `E511433AE4DEFC875B29FB146F92F7C3918211F338FACC8B03C4C7EBF4D482EE`; elapsed 371.9s. GPU 100%/1088MiB, 50GiB disk/~24GiB free.

P601 progress UTC 06:22: full37 at 12/37 under PIDs 407447/407449. Checkpoint SHA256 `91B0A439DE6AABC0079746175DB89B6CDF1FCE699BFB9C5BD944B688F2994BFB`; node12 map `79A7FA1BB1A40E901A49A44FF7EB370111AB0F014E8693E11959E76DE73A726E`; accumulator `9FDFD6FBE719B2EA7EF7C38322CB8B57BAD12CACD2EF523A08EE3EC700D8EEB8`; elapsed 495.4s. GPU 100%/1088MiB; disk 50GiB/24GiB free; ETA ~17min.

P601 progress UTC 06:25: full37 at 15/37 under PIDs 407447/407449. Checkpoint SHA256 `2252E441924B0C59BF0A78F1942D8FA2F4786699CFB1AB1FB94597F0C9137985`; node15 map `5167B9173C0149D0AC1506468097809A38068DD7A105F5190A8BD87724F019CE`; accumulator `DF31978B70AED5488AFAD3109D8FDE5CD0496A51AE3A0442D36B4365B96AC800`; elapsed 618.9s. GPU 100%/1088MiB; disk 50GiB/~24GiB free.

P601 progress UTC 06:28: full37 at 18/37 under PIDs 407447/407449. Checkpoint SHA256 `C2A4C6E3C69A14C068E0A85FE9BE31E84C9DDA102A247132CBBAF60634C2E7EC`; node18 map `7AA7E58BFC6BDA078D635D06BB1069E6CDF5F08BCB9B9EACB6FB6AC324C31DDD`; accumulator `F839BA54B6333AF2ED803A4B57B6CB130DE385E7FBDD46D80DDCDB7A37395BCF`; elapsed 742.5s. CPU ~103%; GPU sample 0%/1088MiB, disk 50GiB/~24GiB free.
