# 2026-11-18 冻结清单与完整性复核

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。冻结主报告：[FROZEN_METHOD_REPORT_20261118.md](FROZEN_METHOD_REPORT_20261118.md)。

## 实际核验范围

- 重新读取最终数值清单的21项文件并逐项核对SHA256：21/21一致。
- 读取原生和CCD目录：规则17点目标1445，覆盖m41–123共83个不同级次；蓝918、红527个case-arm。
- 静态布局导出的登记输入、5项图像输出均按既有清单重新哈希一致。
- 三维交互delivery_checks登记的10项文件按既有哈希重新核对一致；其复现说明单独纳入本次快照。
- 下面关键处方、实际入口、目录、审查与展示产物逐项计算当前SHA256。未重跑仿真，未重新核算全部科学统计，未重新遍历全部原生NPZ哈希。原始光线的既有审查范围见原清单及数值总审查，不能把本次文件核验称为全量原始数据再审。
- 没有对文件系统设置只读位或另存整份数据副本；这是保留原路径的逻辑冻结。work文件本次零修改。

## 冻结结论标签

`reference_resolution_requirement_met=false`；`instrument_qualified=false`；`fullband_high_source_sampling_separation_qualified=false`。C1b有限L2与C2单红端局部L2分别保留。未解决项不自动转为新运行。

## 关键文件SHA256快照

共 61 项；路径均相对仓库根。大文件未复制到wiki。

| 路径 | 字节 | SHA256 |
|---|---:|---|
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/frozen_contract_v1.json` | 3002 | `1e0b4d0ceb25dc31562377a4ac08bc562fc7e91731a01eb9de1caec550231feb` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/source_manifest_v1.json` | 675 | `a65cabb438aa1abc7ce92e4f3b9d9f55045c81c43ab524d9ed79ddc67b65daf7` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_B3_fixed_routing_candidate_v1.json` | 3604 | `3fa874f838f49ca747c71efd70a8f164b8e970dfb07bf8e1304456ad413cb1b2` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_B_frozen_candidate_v1.json` | 4453 | `00b54bf4bbd0e572e7b682c5fe6aca8b3200554e3726432f0786d4720563692a` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C1B_full17_native_v1.json` | 732011 | `d7fe438e0337b7275b47d1a1b3b9ca16904c51996122384a024ce6885ac7751b` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C1B_post_only_v2.json` | 1979 | `c8d1fb1cb14a62f4a4444b5cfd049f67e1e9108902dda0ff9370be984025b16d` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2B_red_refinements_v1.json` | 3745 | `593a57bb4b69d5c02b9fa5100a28c11bf808e6c87f09b96cca3fc68f897268a0` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/stage_C2C_red_angle1536_v1.json` | 3273 | `5614f4b80db5317ca76d3b46242f03073455860a0e0587147698d97294ca0f1a` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/run_b2_upstream_pilot_v5.py` | 17292 | `05fa03066a47230c798e3b637a1109a762daa8f306c7b8c8905db5b90d752e18` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b2/stageB_b2_parameters_v1.json` | 4207 | `da947fd683ae2929d1c28cf67690eb18db5658d580d38a61d946ff786392ae97` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b3b/run_b3b_native_frozen_v1.py` | 20642 | `d278870a1f62bb332b61fd340c2cf1eecb353519bbaf69365d574a95c4542853` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json` | 39063 | `2d36a1a0b1a4bceacd17f0438a88849c10f443a9d48d8a40c79795b7055b01ea` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/b4c/results/B4c_final_pose_v3.json` | 1426 | `f5ee39d5c6b7b2f4411cd45aff97c7dd18be0fe12cb8de36a6a4123ae28c341d` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/c1b_full17/results/C1b_case_index_v1.json` | 3480237 | `7105084b355b4a0fc72a333b7beb6c082c24c470c3897e5f63857ae0e7a856c0` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/c1b_post/results/C1b_post_case_index_v1.json` | 7496119 | `37780f029c18dbf0035c2fcba2c1c3f83489aa7dad40bfa147db192919cb0853` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/caf2_source_reference.json` | 1182 | `82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/analyze_C2_native_reference_v1.py` | 5748 | `846593ec1ed312d9877665e87a2e0ee3cdfa240194e15c5ba9802648ef149a72` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/audit_C2c_red_sampling_v1.py` | 4477 | `47ab8324ecb9ce24eec153a868458581e67694ffdb67f2445a527753f4f8706a` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_final_closure_v1.json` | 2034 | `3d012effa5049997cd3b6f8eea0af24babd9279b9721b158e3d99ebc5f048e5c` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_envelope_levels_v1.json` | 7239 | `33a53d06cf2a7ea3d04aa72015f0931a73c813d4cf271c2fb366f65866fe8f39` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_spectral_layout_v1.png` | 1698171 | `6659cca845f65d331f2d94e9c354f047b5d52b0ae24605e2712112f7b7ac0bdb` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_local_widths_and_convergence_v1.csv` | 8875 | `ca4edb60e057fcf96e24f7a431132b3684b55a82e5665d62292c73bbe66ba59e` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_red_reference_width_convergence_v1.png` | 234508 | `c667cb6b1e49f29a79dafc3174418719c141512b3d0f87d8304dedb5519702e5` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_red_reference_width_convergence_v1.svg` | 135003 | `c1e5e339b6f5d35d1cb534c1c80f97036d5c8afa646618aff2adec09a1be7d8b` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2_REFERENCE_PROFILE_METHOD_v1.md` | 1964 | `6f670db1f98c087070c778172f9babb45aec33fdebc09c6b2147f6df28d66c38` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C2c_red_local_sampling_review_v1.json` | 125072 | `5b32b3ed012ca4f35d65da8237f3e6eeec4149797d95038b4b80f735fb9a515a` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/CURRENT_REFERENCE_REVIEW_20261117_v1.md` | 5174 | `16189c9d491fcf680f70b5eb60535f5c7f8ec9cc0fe1b65aeda427de0698e1a8` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/final_reference_audit_manifest_v1.json` | 4756 | `a6888a12f080dc01af70ac10f4d94a630e157132d684b99195427fe7786fc7c8` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/geometric_reference_profile_v1.py` | 4188 | `327ffe960539c3592b6333897e77e57f4179882bf19990fdc3db577ea29c2ddb` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/independent_pixel_bin_profile_v1.py` | 1194 | `7df39ec2b6bb17aed3528dedd91ef4444d06d3779fd5d6d70da6cfee43f5b722` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/build_interactive_viewer_v1.py` | 15033 | `8a0c73dad769b0e665d17a821a0d6c3fedbbad5f725c1931f232399c99152517` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/compact_geometry_and_saved_rays.json` | 319578 | `b2eb6cf3183f8d1bd24a6a679ddf16a4aefde3c9bef6b5c93468c7b919b0087d` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/compact_interactive_data_v1.py` | 1435 | `10e012c9f56e2d9e17c3c8e249cc1c9134a628a0906b575bb85bf488892e0873` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/delivery_checks.json` | 1413 | `0953e244b09753ea646684b050483b00ce6800634a42af956a99068b915902f3` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/echelle-interactive-layout.html` | 334069 | `7d8ed281a91f91638fc7ae7786613d91181fd20af8490d62502b269ebb6f83a0` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/export_manifest.json` | 6461 | `8861a603c1244ab9449a8878b2c2fc815676f2af071d3148088577ee6ce5521b` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/extract_interactive_geometry_v1.py` | 3131 | `41160122c40a449faec78d16a6bfcf9b817d8a16270d018ee94e28ba20fd25aa` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/geometry_and_saved_rays.json` | 2867471 | `68a2c8a3166808b4edac7b781749a9b108e5667fe12115eb75c63de73e420767` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/interaction_checks.json` | 599 | `e6358d7314dde6b2967f58d5bc1f054dc2904904d92cc57732b72a15b3c7961e` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/REPRODUCE.md` | 3756 | `03937405afb89cb9986068f0c053ad68012e59fee86547c5c585d0f29d47b17f` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/verify_viewer_runtime_v1.js` | 4268 | `ee4199cbe240dd58537a856b0735d25cd789c385d76f29e715d6028db4a1d63e` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/interactive_layout_20261118_v1/viewer_runtime.js` | 11454 | `d6ce06f0d77ecc53f30fab9125ae55b2fdedc77fcc7f4c200f31bb60174b2405` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/export_layout_no_trace_v1.py` | 19444 | `15076184355d8c555158ed90f13ee4b61f8e0631c14e59391b1cb2c577d8af78` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/export_manifest.json` | 11530 | `c1d88cfb20223642694726370f9d43a73e57ce80e1fdf49aa9af122c1981b471` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/optical_layout_orthographic.png` | 786919 | `26b17c55a520d7a2f4757ce6364f60abf773440d7ebdf289c197ca5ce7e8963b` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/optical_layout_orthographic.svg` | 537108 | `ead9f9fa3fe2aed90a294b87f7447a7d8d3b92bada31eb72f17fbe0151f45cd3` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/optical_layout_overview.png` | 1028498 | `b29180281c1765f738a101ab8e4f485141166dcf0d762d8dd610a947e486ed8d` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/optical_layout_overview.svg` | 5779473 | `7d79452999e1c17ae7d303917a4f6993a7406daf9527cbc94cc732e151cc28d3` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/optiland_native_3d.png` | 164735 | `d3c465bff6701bb08d7fd2e5e89e35e08337026f84ec3f87185ab3c09b71254f` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/REPRODUCE.md` | 4167 | `5c34af0ce768e666e9de6d920e33ed14eadfa74576f01bee2ce1e48ae39db2c5` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/refined_native_case_audit_v1.py` | 4579 | `609ac4ed36192987a9a581cb27f912953dbdf0cbbc8c92568866328a9cd4bc57` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/refined_source_equations_v1.py` | 2435 | `b9840b437798477595d3d007e19746ea5b8bb761dbd7fea0732b4e1b80be4a33` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/refined_source_quadrature_v1.py` | 3327 | `e93de8006890844fa7038369cb8702ee37545af9cee7c931cb6ee5fab5c65145` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/REPRODUCE.md` | 20844 | `7d0771c7cf0487fa6732c7c6afe3032fda46862873ab957800ef81dcc6fbcfc9` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_b2_c2a_v2.py` | 13425 | `85f5171e72dc29acf0a700f7f5770b0a4b16400f5e670009b7892a448c885e14` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_b3b_c2a_v2.py` | 20594 | `ab6f35d019c60e09385c980886c866df4537273e1a036b358470849c4fe03b08` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_full17_native_v2.py` | 7312 | `e146c5c13014d457050ad679cacfb617d4c6b5d17fdb9b6c4fec2c0293c5efe2` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C1b_post_shared_v2.py` | 8519 | `cdb662163bb6453c35d9d1b7ea280786d16351973267df408240f63cb90cfec5` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2a_red_native_v2.py` | 8921 | `69914ca40bb789b49f3e962997513bf20d172f9d788e31e690178c8b90c325df` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2b_red_native_v1.py` | 9010 | `b5758f51bc416efcca583ce09385f80f055661ea396af483473d828a0942d018` |
| `work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/run_C2c_red_native_v1.py` | 9008 | `639e3770386e5d9fa37da17b920509f314629bc23d297a6f9a69cecc6b32c95b` |

## 归档维护说明

本次实际wiki写入脚本与使用边界保存在[ARCHIVE_MAINTENANCE_20261118.md](ARCHIVE_MAINTENANCE_20261118.md)。关键哈希表是冻结时点快照；后续获授权另建版本，不覆盖本表来追认变更。
