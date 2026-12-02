# Multifiber Echelle Python Validation — Log


## 2026-11-03 16:47 — checkpoint and interpolation audit
- Read-only process verification: PIDs 21112, 9424, 26816, 11580, 26872, and 15696 remained active. v4 reached 32/78; all-order scan reached 55,725/75,375; calibration response reached 28/37. No process was restarted or stopped.
- Verified the latest checkpoint-bound scan prefix provided at 16:41:47: 54,875 rows, 724 complete fiber/wavelength pairs (f1–f3 complete; f4 through 440 nm; f5 absent), finite-grid union no sampled gaps. It is not continuous or optical acceptance evidence.
- Recomputed p101/p201 fixed-response profiles with corrected right half-height interpolation. The old formula can make the right crossing lie outside its bracket and produced invalid or underestimated stored widths. Raw profiles and old code are preserved; no historical result was overwritten.
- Verified operator manifest hash and the single p101 W90 pilot. The manifest is still pending numeric freeze; the pilot has 3.7655% edge power and only one of five f5/m56 calibration keys.
- Next: continue active v4/full-band jobs; separately audit and correct saved profiles from scripts containing the old formula; expand calibrated W90 responses and ROI levels before freezing any extraction width. Final full-band coverage and FWHM remain open.


## 2026-11-03 16:47 — adaptive group update
- v4 shard05 reached 34/78. Latest f3/274.1875nm/m80 group shows 44.01% child-interior and 46.33% rho=1 accepted rays (full 37 nodes); holdout interior 42.86%, holdout rho=1 46.41%; minimum valid detector edge margin −854.94 px.
- This is one tracked order and finite directions. Adjacent orders must be unioned ray-by-ray before interpreting a wavelength-level gap. No wavelength-level coverage conclusion is drawn from this row.
- Fixed-aperture calibration remains 28/37; all-order scan 56,475/75,375; nested v3 250 groups. Active processes were left running.


## 2026-11-03 f3 274.1875 nm neighboring-order mask union
- v4 has same-lambda full-core rows for m79/m80 only; m79 accepted no sampled rays, so sampled m79∪m80 equals m80. m81 is absent at this wavelength; no wavelength-level handoff conclusion is made.


## 2026-11-03 16:48 — corrected common-node aggregate audit
- Saved and ran `audit_v57_fixed_aperture_crossing_aggregate_v2.py` on the unchanged p101/p201 raw profiles. Common nodes 1–28; old formula right crossing failed bracket validation, corrected weighted projected width is p101 35.539 µm and p201 47.075 µm. Output SHA `01E1EF3B909400830996B5E9348613374B330E0E1A328B070FFB47FA42958745`. This remains a square-ROI projection diagnostic, not fixed W90 acceptance.


## 2026-11-03 16:53 — all-order bound prefix
- Independently checked snapshot attempt_02: 57,052 source rows, 57,050 checkpoint-bound; excluded two tail rows. Bound JSONL has 57,050 unique keys, zero malformed/duplicate; 753 complete pairs (f1–f3 full, f4 through 498 nm, f5 absent). Finite sampled geometry union has no sampled gap; no continuous or optical acceptance claim.
- Live progress at check: all-order 57,375/75,375; v4 36/78; calibration 28/37; nested v3 255 groups.


## 2026-11-03 17:12 — adaptive v4 shard06 resumed
- Shard05 ended normally at 43/78 groups (last f3@274.3125nm/m80, stderr empty). Resumed from the existing hash-bound checkpoint with the unchanged v4 runner, `--run --max-groups 12`; PID 9932, isolated logs `run_shard06.stdout.log` / `run_shard06.stderr.log`.
- First new group persisted: 44/78, f1@215.625nm/m101, elapsed 73.1 s, corrected minimum detector margin −4654.44 px. Checkpoint SHA256 `5C13C5E072A477FE817422147704FA529FF3E224BFA3369E9964D8B38AC2DEEF`; groups JSONL SHA256 `A811A46E09A7B41D35C93E3108AE1FE1219CA29796FB58A54C08A2BF14F1221D`; runner SHA256 `7D58A8F665E307356A181EF632AA8ADDD9E5AF386FF95E8733DF6EEA4FC26D4C`. This remains finite-grid geometry refinement only, not receiver acceptance or FWHM.


## 2026-11-03 五纤自适应准备
- 新增 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/prepare_v57_fivefiber_promoted_adaptive_manifest_v1.py` 和复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_prepare_v57_fivefiber_promoted_adaptive_manifest_v1.md`，成功生成 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_promoted_adaptive_manifest_prep_v1/selection_manifest_prep.json`。从v5 35个选择键出发，五纤每纤7键（3个原full37、4个sentinel5）；所有20个sentinel明确标记待promote full37。assigned orders及相邻级次扩展后105个唯一任务。该产物只用于后续调度，不是新仿真结果。
- 检查时all-order主扫64,650/75,375，f5@308nm/m60；adaptive v4为60/78，shard07由PID1000运行；p201为32/37，PID21112运行。没有启动重复runner。

- 新增完整扫描后的五纤自适应选点器 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.py`，SHA256 `206B703F279BA8E767C2BB836E1FC5445E21E3B9C57D7B809F291BDC36720534`；复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.md`。`py_compile`和`--help`通过；当前全阶扫描未完成，故未运行生成选点或追迹。工具在输入完整checkpoint-bound prefix后会合并handoff左右/中点、corrected margin和mask变化，并加入实际all-order命中阶及邻阶。


## 2026-11-03 — direct tilted-RS p401 node19 audit
Found the persisted nr128×256 result after an earlier empty-directory snapshot. The selected node completed, but there is no dedicated process log/exit code. Corrected extraction from saved profiles shows the apparent ~3.59 mm half-height width is clipped by the ±1.8045 mm ROI; the two pupil-grid levels also differ in peak position by 1.269 mm and map sum by 74.93%. Preserved originals and added an independent post-processing audit; no rerun was launched. This is a method/window diagnostic only.


## 2026-11-03 fixed-extraction definition and live recovery checkpoint
- Formal source review: `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md` P3 requires an independent calibration to produce and freeze extraction window and wavelength solution before test spectra; it provides no numeric cross-dispersion width, fractional-pixel rule, W90 criterion, or handoff blend. The candidate rule in `wiki/01_Projects/MULTIFIBER_ECHELLE_FIXED_EXTRACTION_RULE_V1.md` is therefore reproducible but conditional, not a taskbook-prescribed operator.
- Operator manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json` SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`: branch key fiber/order; independent chief-ray centerline and monotone PCHIP; smallest symmetric cross-dispersion strip capturing ≥90% of each calibration response; freeze `W_branch=max_i(W90_i)` across calibration rows only; holdout 794 rows cannot tune W; retain edge/outside-ROI losses; no response renormalization. Schedule: 41 nominal-expanded + 1,478 handoff-side = 1,519 calibration rows, 794 holdout, 375 branches. Numeric freeze remains pending (`frozen_W_um=null`, ROI progression p201/p401/p601+, W90 convergence tolerance null); 90% and max-over-calibrations are explicit engineering choices, not pre-existing project acceptance thresholds.
- Live p201 run `.../v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/` is at 34/37; checkpoint SHA256 `644E2B1F8B57D0FA9D865A9FD1BECAF1637BFC859C839C460E6EE7AFA53C6E5`, 34 node NPZ files, PID 21112 active. Most recent two node durations imply roughly 27 minutes for the final three nodes, highly approximate. No p201 final result yet; do not restart. After 37/37, verify hashes/input identity against p101, run the canonical nested ROI audit, then decide whether p401 is needed based on W90/capture change.
- Live all-order scan checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/checkpoint.json` SHA256 `5A8F0672C231E1CF6E84A87DDA93DC175EE7F8FDF80C83B2D60CE907653096`; 67,500/75,375, current fiber5/386nm/m80, PID 26816 active. Nested handoff v3 remains 310/722 (checkpoint SHA256 `4946DA2BA594584CF2EBAA0D7AD8F9E261DDD7B9C4ADB756ED0D253E9A9523C16`, PID9424 active). These remain finite-grid geometry evidence, not optical acceptance. Do not build final selector against live JSONL; wait for completion and exact-bound immutable snapshot.


## 2026-11-03 live update after formal extraction-rule review
- No acceptance operator is numerically frozen. Taskbook P3 mandates independent calibration/freeze but no numeric aperture. Candidate manifest SHA `4107687B...AEB95B4` defines W90 and branch maximum over calibration responses; status remains pending, W fields null.
- Live checks: all-order 2nm 68,400/75,375 at f5/410nm/m105, PID26816, checkpoint SHA `BE8EA6AB...40D914`; p201 f5/400nm/m56 remains 34/37, PID21112, checkpoint SHA `644E2B1F...53C6E5`; nested finite-grid handoff is 320/722 at f3/232.375nm, PID9424; f1 1nm envelope pilot v4 is 20,025/20,819 at f1/590nm/m67, PID11580. All are active; no task was restarted. The p201 run has CPU growth but no new node since 34, so node35 remains in progress; there is no p201 result.json yet.
- Prepared next actions only: after p201 completes, verify all 37 NPZs/checkpoint/input hashes and run `audit_nested_roi_pixel_maps_v1.py` into a new output path; decide p401 only from full-response W90/ROI residual. After all-order scan completes, make an immutable checkpoint-bound snapshot and run the prepared five-fiber selector; never use live JSONL or the f1 pilot as final full-band coverage.


### Hash clarification for 17:55 live update
The abbreviated hashes in the live update above are only shorthand. Exact checkpoint SHA256 values at the same read were: all-order `be8ea6abb69ac5f7b10fab5215bd071277a41aab27ac1cb1fdde904beb40d914`; p201 `644e2b1f8b57d0fa9d865a9fd1becaf1637bfc859c839c460e6ee7afaa53c6e5`; nested v3 `4400f3e4d5c4d5cd9c8616600229c6dbbac837b4e8d4ccc6c6300169463300ff`; f1 1nm v4 `9479c20e3db07f703f801e2f7dcc393df900f474b03c6cadd72822cbf649ed36`.


## 2026-11-03 f5 checkpoint-bound all-order increment 11
- Verified existing output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_11.json`, SHA256 `0E659FAD8DC590A9D495C8E7EACBFC1E43DDFE82D807F4AE307EE7390C14D4D2`. This audit binds exactly 69,450 rows using prefix SHA256 `07F428578A61C6DF719871B43D34624EF634C943848CA932C4E05D106B515F62`; the live checkpoint advanced during the audit (start/end checkpoint SHAs are in the result).
- It contains 120 complete f5 wavelength pairs from 200 to 438 nm, each with all 75 orders and the finite 37-core × 16-direction sample. Sampled any-order union fraction is numerically `1.0000000000000016` (roundoff above 1), with zero sampled direction gaps; do not report >1 physically. The remaining 81 wavelength groups in this prefix are incomplete because scanning had not reached them. This is finite-grid geometric any-order union only; no assigned-branch, continuous λ/NA, physical-body obstruction, efficiency, extraction, or FWHM qualification.
- Existing live scan is preserved and continues.


## 2026-11-03 f5 all-order incremental_12
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_12.json`, SHA256 `E9DF35BF1125AA739BF0866D4CB5B18B8668283B271CD2FC6461F65497167FDD`. It binds exactly 70,000 rows with prefix SHA256 `CF3833F46887DEED9795843386A6EA3AB239BC67AF88C536DC269999A9AAF283`. There are 127 complete f5 pairs, 200–452 nm; 74 subsequent wavelength groups remain partial in this checkpoint. Duplicate and malformed row counts are zero.
- For complete pairs, finite 37-core × 16-direction any-order geometric union minimum is `1.0000000000000016` from floating-point roundoff, with zero sampled direction gaps. Clip display at 1.0; this is not branch-assigned coverage, continuous λ/NA, physical obstruction, throughput, or FWHM evidence. Checkpoint advanced during audit.


## 2026-11-03 f5 all-order incremental_13
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_13.json` SHA256 `D43850F7EFAE703F71D94E7D98E3261AD21162F690636249F59BD568B30B6F02`. It binds exactly 70,300 rows with prefix SHA256 `E2D432F2A4B283B5D98189964607B07AC37A20486A00740CA8A9E10F51382E64`; 131 complete f5 pairs cover 200–460 nm, with 70 subsequent wavelength groups partial at snapshot time. Duplicate/malformed counts are zero.
- The sampled 37-core × 16-direction finite any-order union minimum is `1.0000000000000016` (roundoff; cap displayed value at 1.0), maximum sampled direction gaps 0. This remains geometric finite-grid any-order evidence only; no continuous λ/NA, assigned-branch, physical obscuration, efficiency, or fixed-extraction/FWHM conclusion.


## 2026-11-03 f5 all-order incremental_14
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_14.json` SHA256 `47AF0AD225CC1E70EC014B77965BAACC82B77E828778BA5B13118090554598A0`; exactly 70,750 checkpoint-bound rows, prefix SHA256 `95EC679FB22D32AAB2E2EE36103D8CB14F2575E031EB158379A1F401FD222DCF`. It covers 138 complete f5 pairs, 200–474nm; 63 later wavelength groups are partial at that prefix. Duplicate/malformed counts are zero.
- Finite 37-core × 16-direction any-order union minimum remains `1.0000000000000016` (floating-point roundoff), with zero sampled direction gaps; this is only a finite-grid geometry result.


## 2026-11-03 f5 all-order incremental_15
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_15.json` SHA256 `0F47155D0532A22CF5E0A25740D5E9A9D8F87F0BCC9BDA8D0FC0E6E1001F0426`; it binds 71,250 rows with prefix SHA256 `A32AE160EA84505C0ABB46BCB580CDB98D9109FF882A5229F5691B7101CAB63E`. The bound prefix has 144 complete f5 pairs (200–486nm) and 57 later partial wavelength groups; duplicate/malformed rows are zero.
- Finite 37-core × 16-direction any-order union minimum is `1.0000000000000016` (floating-point roundoff) and sampled direction gaps are zero. This remains finite-grid geometric screening only, not continuous band/NA or taskbook A/B acceptance.


## 2026-11-03 f5 all-order incremental_16
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_16.json` SHA256 `A56D46D1BD89AD2FE660D842E5F76BF4907CCA22929AE3C632E958E46E04B18B`; it binds 71,525 rows with prefix SHA256 `54066957E0A01777FDDC07769EDF02D3800C405CE32F5C9A6E2B8ACD41D30E65`. There are 148 complete f5 pairs (200–494nm) and 53 subsequent partial wavelength groups; duplicates/malformed rows are zero.
- Finite 37-core × 16-direction any-order union minimum is `1.0000000000000016` (roundoff) with zero sampled direction gaps; this is geometry screening only.


## 2026-11-03 f1 pilot closeout, adaptive handoff selection, p201 closeout
- Verified f1 1nm pilot completion and all input/checkpoint/summary/raw/coverage hashes using the independent audit. It has 401 wavelength cells and 100% assigned/expanded finite-grid geometry union; unresolved exceptions=0, nonpropagating classified rays=11,086,976. Scope remains f1, 37 core nodes ×16 NA directions only.
- Created f1 adaptive refinement manifest for 24 smallest-margin handoff brackets, top 15 corrected-margin cases, and both spectral endpoints, using 0.0625nm direct spacing and m−1/m/m+1, 37×16 samples. Runner has started with unique output/checkpoint; at last checkpoint 90/520 tasks, elapsed 57.9s. It does not replace five-fiber adaptive verification.
- p201 completed 37/37. Full p101/p201 canonical nested ROI audit yields identical inner pixel maps (max difference 0 across 377,437 common pixels), but 74.6751% of p201 energy is outside p101's inner ROI and p201 itself has 1.99693% border energy. Thus p201 is not ROI-converged and W90 is not frozen; prepare p401 only after GPU-agent coordination.
- All-order main scan was still active at last direct check: 73,625/75,375, current f5/554nm/m54, checkpoint SHA256 `D0289A604F2DC64371BD057313E622BF4FE7271841C246D6D829AFFB2AD505B5`. Latest immutable incremental f5 prefix audit remains incremental_18 (168 complete f5 2nm points through 534nm, 33 trailing partial groups); scan completion is still pending.


## 2026-11-03 incremental_19
- Added the checkpoint-bound finite-grid audit for f5: 73,600 rows, 176 complete 2nm wavelength points through 550nm, 25 incomplete tail groups; prefix SHA256 `3B45B98D26F037D527422B9AC7CCAC06BE31285ABE14BBBC4D726F1550577A16`, result SHA256 `CD3E2D473B2D11BFF458ECCF797C637D54A0BAED7C85BB17948E9DD6B93E85BC`. It has zero finite sampled gaps/duplicates/malformed rows but is not a full scan or physical reception claim.


## 2026-11-03 incremental_20
- Incremental f5 finite-grid audit: 73,925 bound rows, 181 complete 2nm samples through 560nm, 20 later partial groups; result SHA256 `141ADAE877A55332EDF60142FFFD582A72AA634D1733752679E5049013A579E5`. No sampled any-order gaps/duplicate/bad rows; not a full scan or physical reception proof.


## 2026-11-03 incremental_21
- Added a checkpoint-bound f5 finite geometry audit: 74,450 rows, 188 complete 2nm points through 574nm, 13 partial tail groups; result SHA256 `CC18C00BAE215D4B09B32C76D64FFAD09D572F6FDDDF2A6602D1525CFD8054B7`. No finite sampled any-order gaps, duplicates or malformed rows; scan remains incomplete.


## 2026-11-03 f1 adaptive 0.0625 nm verification and p401 launch
- The f1 adaptive runner completed 520/520 unique tasks. Audit code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_adaptive_refinement_v2.py` SHA256 `9708AA697A05A493F966EDA8A127A761E048A786A62B1D0874BD06E67682B27D`; audit result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_audit_v2/result.json` SHA256 `AA73667CC631555375B748F84360F39EAA502A26C6CD6F5D8CCD7926E37AE545`. Exact 520 keys, 37 core nodes ×16 directions (307,840 rays), state totals valid; unresolved exceptions=0. Selected-order unions were 1.0 in all 174 sampled wavelength groups. Single-order fractions range 0–1; several neighbor orders are wholly outside-array/aperture-clipped near transitions. Integer-wavelength comparison to the f1 1nm pilot is complete only for 8 of 16 overlapping groups with all assigned orders present; those have zero union delta. Eight incomplete order sets were excluded, not counted as gaps. No per-ray XY/margins were retained, so this does not bound refined edge margin. Finite f1 geometry only; no continuous λ/NA bound, bodies, order efficiency, diffraction, W90 or FWHM. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_f1_adaptive_refinement_v2.md`.
- Started the authorized independent CPU p401 response using `v57_fixed_aperture_calibration_response_v2.py 64 128 401 3`, BelowNormal, PID 14836, at 2026-11-03 18:25:58. New output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`; launch stdout/stderr under `.../v57_fixed_aperture_calibration_response_v2_p401_cpu_launch_v1/`. At launch check it was alive, CPU 33s/RSS 145MB, logs empty and no result/checkpoint yet. It is a continuation of the p201 crop-convergence diagnostic; p201 was not ROI-converged (border response ~1.997%), so W90 remains unfrozen.
- Current all-order scan remains live. Latest authoritative message read 75,325/75,375 at f5/600nm/m61, PID26816. Do not freeze a full snapshot until complete 75,375 and the output/checkpoint hashes and task key coverage are independently verified. This scanner is finite-grid geometry only.
- True-nested finite handoff runner remains live at 360/722, PID9424, last key f3/300.375nm/sentinel5; it is a wavelength/NA screening layer, not full-core acceptance.


## 2026-11-03 latest recovery status 18:28
- The all-order trace rows reached 75,375/75,375 at f5/600nm/m111. Checkpoint-bound raw SHA256 is `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`; resume stdout reaches the same final count, and resume stderr is empty. PID26816 remains alive in finalization (RSS about 3.17GB); `coverage_by_fiber_wavelength.jsonl` has just been created but is still 0 bytes, and no final summary/exit was yet observed. Do not treat the scan as fully finalized or snapshot it until writer exits and row count/hash/schema and all 75×201×5 keys are checked. The directory's older `stderr.log` records an earlier attempt's permission error; it is not the current resume stderr.
- PID14836 is active on the separate authorized CPU p401 run (64×128 pupil, 401² ROI, GL3), launched 18:25:58 BelowNormal. The target directory exists but has no node files/checkpoint yet; launch logs are empty at this read. Do not restart. p201 remains the prior nonconverged diagnostic: nested audit showed 74.6751% of p201 energy outside the p101 inner crop and ~1.997% p201 border energy. W90 remains unfrozen.
- PID9424 true-nested handoff screening remains live at 360/722 groups, latest f3@300.375nm/sentinel5, finite screening only.
- f1 adaptive v2 audit is complete and indexed; it does not replace five-fiber full-band work. Overall acceptance remains pending: no continuous λ/NA bound, no physical body model or order efficiency, and no accepted fixed-extraction LSF/FWHM across the band.


## 2026-11-03 completed all-order 2nm scan, independent audit and five-fiber selection
- Full scan exited after writing 75,375/75,375 order rows and 44,622,000 compressed ray traces (5 fibers ×201 wavelengths ×75 orders, 37 core nodes ×16 directions); 1,005 fiber-wavelength cells cover 200–600nm at 2nm. Immutable snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T183120/attempt_01/` binds all rows and checkpoint (no excluded tail); snapshot coverage audit SHA256 `71759545F92B2371246B2859062E46D1FA1043EA0E533DCDB598646DF24F8AF2`. Bound copy `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T183120_75375/`: exact 75,375 rows, prefix SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`, zero tail rows; bound coverage audit SHA256 `8FB5B419501B0A2311BC898B10BC6FB308E6B3921BB3635F0F1DAA237C6F82F3`.
- Independent audit runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_complete_integrity_v1.py` SHA256 to be recorded after final hash; result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_complete_integrity_audit_v1/result.json`, SHA256 `1737A1C2A5C98D6BE319F112E58A6899A171398C8B6C6F3F17E49E1C2AE051D3`. Audit verified exact 75,375 keys, all 37×16 masks/counts, zero malformed/duplicate/unexpected records, 44,622,000 trials, and raw/checkpoint/summary/coverage SHA binding. Mask-based recalculation found finite any-order union=1.0 and candidate-schedule union=1.0 in all 1,005 cells (0 sampled gaps). This is not a continuous λ/NA proof, not physical obscuration/efficiency, and not diffraction/LSF acceptance. It deliberately ignores legacy `min_edge_margin_px` fields because those units are known invalid.
- Five-fiber adaptive selection was generated from the full checkpoint-bound copy: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_selection_from_bound_prefix_v1_20261103T183120/selection_manifest.json`, SHA256 `3743C0487BDE36648B36DBDF2547A2B9FA84333832474135532C49A97B63E0B7`; it selects 19,920 unique full37 fiber/λ/order tasks, covering 722 handoff brackets and 685 2nm mask/transition cells. This is a task manifest, not executed refinement. Manifest marks 27,773,440 legacy exception directions as unclassified; those remain unclassified pending the separate exception retrace/classification runner. Do not report them as proved obstruction or accepted paths.
- p401 is active separately under PID14836 (64×128 pupil, 401² ROI, GL3, f5/400nm/m56), launched BelowNormal at 18:25:58; target directory `.../v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`. It has not emitted the first node checkpoint at latest read (CPU ~402s/RSS ~147MB). p201 was not ROI-converged, therefore W90 is still not frozen.
- Nested handoff v3 remains active at 360/722 groups, PID9424. It is finite wavelength/NA screening only. Fixed-extraction FWHM across full band remains uncomputed; overall result is not a PASS/FAIL determination.


## 2026-11-03 audit hash correction and active follow-up runs
- Exact SHA256 for `audit_v57_allorder_complete_integrity_v1.py` is `2B3AB63F0E93DA5F986E2A0DE07556B7B3F7B4342F6BF88A87A442D17796E2DC` (the earlier log phrase “to be recorded after final hash” is superseded by this line).
- Five-fiber adaptive runner v1 was preserved after a preflight-only failure caused by exact status-string matching; no rays were traced by v1. Corrected v2 runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_fivefiber_adaptive_refinement_v2.py` SHA256 `C45170D105DBACB3C61CB66F6A809953D1CB1364DE2042C5A4687E9B5BCA608D` accepts the documented status prefix and verifies the bound manifest and data hashes before tracing. PID19976, BelowNormal, started 18:35:33; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_refinement_v2_20261103T183120/`. Latest verified checkpoint 75/19,920 tasks, 53.5s; stdout and stderr clean. Rough ETA is several hours at the measured pilot rate.
- Full legacy exception re-trace/classification is active as PID10668, BelowNormal, started 18:36:24 using existing `audit_v57_allorder_exceptions_v1.py --classify`; output is isolated in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_classification_v1/` and logs in `.../v57_allorder_exception_classification_run_20261103T183700/`. At last check it was still streaming the input and had not written its first 10-group checkpoint. The exception count is not interpreted as physical obscuration pending this classification.
- p401 remains active as PID14836, BelowNormal, no result/checkpoint yet; about 10min elapsed, ~149MB working set, consistent with a large first 401² node. Do not restart. Nested v3 PID9424 continues.


## 2026-11-03 follow-up live checkpoint 18:38
- Five-fiber adaptive v2 PID19976 advanced to 200/19,920 selected tasks after 140.7s; JSONL prefix currently SHA256 `92095929029E51139605B1118F45ACD461A86A7B31F07F1FF265DBC02049064D`, no stderr. Measured pace is about 1.4s/task at this early stage; total ETA now estimates about 7.8h, subject to order/state variation. Keep the process and checkpoint; do not duplicate.
- Exception classifier PID10668 completed its initial scan of the static JSONL and found 46,915 exception-bearing groups (27,773,440 direction records); it has re-traced 390/46,915 groups in 76.6s, first-classification log is clean. Rough initial ETA ~2.6h; update after seeing mixed/unclassified groups. These are legacy exception tags, not physical blockage until classified.
- p401 PID14836 remains active, CPU ~683s/RSS ~150MB, no first node file/checkpoint yet. About 11min elapsed; expected first node is much heavier than p201 due to the 401² crop. Leave it running.
- Nested handoff v3 PID9424 remains active. All-order full scan is complete and immutable; no scan rerun is pending.


## 2026-11-03 checkpoint 18:42 — adaptive, exception classification, and calibration path
- Re-read live processes: PID19976 five-fiber adaptive v2, PID10668 all-order exception classifier, PID14836 p401 calibration response, and PID9424 nested-v3 are all alive. No job was restarted.
- Adaptive v2 checkpoint: 625/19,920 tasks, current f1@227.5nm/m99; checkpoint SHA256 `0832942DE5591B61648B1EE5C299364BB9B5A7C6B4A48007113FFFF3403E2AEE`. Its checkpoint-bound 625-row JSONL prefix hashes to `A2797EA84E59611E5AFE5602A01EEBC6655090834FC842E5AEA5A9FF1C03ECB6`, matching checkpoint; six later JSONL rows are not counted.
- Exception classifier checkpoint: 1,870/46,915 groups, current f1@354nm/m78; checkpoint SHA256 `273D4E27E0AD51BC510E2F1FA994565EDFA9F6CA5AB2E4C31414815FD3B12B70`. Bound prefix SHA256 `B7315AC01465743B6C63B8B54A264639D94479FF95AE0DFFE7B5147B8E0DBE7D` matches checkpoint; all 1,870 committed groups classify as `nonpropagating_order`, not detector/aperture clipping. The remaining 45,045 groups are unclassified.
- Nested-v3 checkpoint: 385/722, last f3@361.125nm/sentinel5; SHA256 `F97B22583D8626E34F2AAADD487AF62B7C08E668C301C6E2CF695D5909F83FE4`. This remains finite-source/angle screening, not full-core or continuous-domain evidence.
- p401 PID14836 (f5/400nm/m56, nr64×nphi128, 401² ROI, GL3) is alive at 1,014s elapsed, ~123MB working set; no node file/checkpoint yet, launch stdout/stderr empty. No output is available to audit; preserve process. p201’s ROI was not converged, so W90 remains unfrozen.
- Fixed-extraction schedule exists at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` (SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`): 25 nominal wavelengths expand to 41 branch rows; plus 1,478 handoff-side rows = 1,519 calibration responses across 375 fiber/order branches; 794 independent holdouts. Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4` specifies per-branch W90 from calibration only, max over calibration responses, holdouts never tune W. This remains a conditional engineering rule, not a numerically frozen taskbook operator: ROI convergence, efficiency/branch blending, and subpixel overlap sensitivity are unresolved. The active p401 job is the first expanded-ROI anchor; do not duplicate it.
- Overall state remains incomplete: the all-order 2nm finite-grid scan is complete; adaptive refinement, exception classification, nested screening, and p401 are still running. Geometry finite-grid union is not physical obscuration/efficiency or optical FWHM acceptance.


## 2026-11-03 ROI warning: separate f5/365.5nm/m61 p401 diagnostic
- A prior, distinct f5/365.5nm/m61 selected-node diagnostic (`v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr128_np256_p401_s3_nodes19/`) has half-height crossings near −1802/+1799 µm, essentially the ±1800.5 µm boundary of its 401×401, 9 µm pixel ROI. It is `ROI_TRUNCATED_NOT_CONVERGENCE`; the apparent 64→128 radial-grid width difference ~0.34% does not establish pupil convergence because peak position shifts about 1.269 mm and captured integral changes to about 25% of the comparison map. This is an ROI/truncation alert only, not an instrument FWHM or acceptance failure.
- Keep this 365.5nm/m61 selected-node result strictly separate from the currently active f5/400nm/m56 full37 p401 calibration response (PID14836). Neither can substitute for the other; the latter currently has no first node output. Fixed extraction must detect ROI-edge half crossings/peak drift and refuse to treat an ROI-limited width as physical FWHM.


## 2026-11-03 exact-kernel acceleration pilot
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py` (SHA256 `93846F2D08651EDA2E82698065765030C97FC666EBC2510608D001C95058B0AD`) and reproduction file `.../REPRODUCTION_accelerate_v57_tilted_rs_numba_v1.md` (SHA256 `CA0A67C30DE365483E59274564342DC4894EC77F62E6B4846EC2ED3A3BE4E0AB`). It fuses the existing scalar direct-RS integral in Numba while preserving the same phase, curved pupil points/normals, obliquity, detector XYZ, and 3×3 pixel-area quadrature. Installed environment already has Numba; no dependency was installed.
- Syntax check passed. Twelve representative pixels from saved p201 f5/400nm/m56 node01 were recomputed using the same detector samples and input ray/pupil model; maximum relative map difference `6.420262448908216e-15`; smoke output SHA256 `B0946F82B84ABFF4498FF4C8EC770A6BA6AE5601A2BA97FF46710ADC7A08AAD6`. This is only a local equivalence sample.
- A complete 201×201 node01 pixel map replay was launched BelowNormal, PID9432, two Numba threads, checkpoint every four rows. Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py --mode node1 --node 1 --threads 2 --rows-per-chunk 4`; launch log and arguments are under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/launch_node1_p201/`. The result is isolated at `.../v57_numba_exact_rs_speed_check_v1/node01_p201/`; this is a replay of p201 ROI, same central pixels as the active p401 ROI but not a full p401 map. At first status read it was in Numba compilation/initial block, with no checkpoint yet.
- This is not an FFT/CZT approximation. The detector is about 32 degrees oblique to the chief ray and the pupil is curved; a simple paraxial parallel-plane Fresnel transform would change the geometry. A nonuniform/tilted-plane FFT route still needs a same-anchor map/profile error bound. Full pixel-map, profile and corrected-crossing FWHM error plus measured throughput are pending.
- Failed launch attempt 01 used unsupported `Start-Process -Priority` and spawned no process; attempt 02 successfully started PID9432 and then set BelowNormal priority. The failed attempt metadata is retained in its isolated launch directory.


## 2026-11-03 Numba direct-RS exact-kernel evidence
- Completed Numba p201 node-01 replay for f5/400nm/m56, pupil 64×128, 201² ROI, 3×3 pixel-area quadrature. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p201/result.json` SHA256 `95A3D8E7759B3E76774F4D3CCCEC8C4500E100CBBA11A9C2BBE2F16CAD05FAB2`; map NPZ SHA256 `1E304ED538156BB2D4584A8739F35894BF7DDDDD946F6FF0AC9B354BCC5D94AA`. Against the saved direct-RS p201 node map: max relative error 1.6711e−13, p99 2.5021e−14, RMS 7.7033e−15, integrated power ratio 1.0. Offline profile audit `.../profile_audit_v1/result.json` SHA256 `EEF3FA179843E9E09D047D81577FBBDB850BBAF35935EFEA3F4A5090EC00AAF2` gives 203-bin max relative profile error 3.4029e−14 and corrected FWHM delta −7.1054e−15 µm. This is local implementation closure only; p201 itself remains ROI-truncated and cannot freeze W90 or instrument FWHM.
- Measured elapsed time: direct p201 node01 618.12 s versus Numba 73.33 s (about 8.43× faster for this measured run). Treat as a local throughput observation, not a guaranteed full37/whole-band speedup.
- Numba p401 node01 replay is running as PID12376, BelowNormal, two threads, independent output `.../v57_numba_exact_rs_speed_check_v1/node01_p401/`. At the latest checkpoint it had 68/401 rows, elapsed 51.82 s, prefix SHA256 `9F8129860E5A767D95C102F28CC76CD8F3C936EB4468B340E58D8F14A62BCECA`; checkpoint SHA256 `78922D52EAD226F96E638A83C01B02F0740C0D3049D917809718EC0652CF4758`. Checkpoint binds source table, wavefront, ZMX, p201 source node, and Numba runner. The parallel original CPU direct p401 PID14836 remains active and has not yet emitted a node-01 file/checkpoint in its expected directory. Do not compare different ROIs/old wavelength anchors; p401 equivalence audit is gated on both exact same-key maps.
- Prepared audit code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_p401_direct_rs_v1.py`, SHA256 `E3335C19F90135A45AC3DB6AFFAC2B6CAB15E9C0022987350A2CA5E3AE9065EB`, syntax check passed; reproduction `.../REPRODUCTION_audit_v57_numba_p401_direct_rs_v1.md`, SHA256 `4FA3FF183AA3E8018C7EA72F94FE72D49EE4B2601F6291638A9A7B50261241D9`. It will compare full 401² maps, the same fixed detector projection profile and corrected crossings; not run yet because the independent direct p401 node is absent. No active process was restarted.
- The exact-kernel path is fused direct RS in Numba, not an FFT/CZT substitute. It retains the v2 curved pupil, detector geometry, phase and obliquity. Broader p401 replay/full37 use remains gated on same-anchor pixel-map/profile/FWHM agreement plus ROI/pupil convergence; no instrument acceptance or full-band resolution result follows from p201 closure.


## 2026-11-03 p401 exact-kernel replay checkpoint
- Numba p401 node01 replay completed 401/401 rows for the same f5/400nm/m56 source node and 64×128 pupil, 401² ROI, GL3 pixel-area integral. Isolated output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p401/`. Checkpoint SHA256 `FAF0EE1DC207E89A279F074E8C11B29E6396C6522D62717B334A945B17E1F24F`; checkpoint NPZ / completed `pixel_map_numba.npz` SHA256 `B432821CC7BAAD09F297562D87CD753169A39D73D763FC1F7181313CBFD9D1E9`; result SHA256 `2AD30A8A44C4B4B5F73883BD8AE0B936AEA1E25618409CC30C27608C56C7124B`. Result status is `NUMERICAL_MAP_PENDING_REFERENCE_NOT_ACCEPTANCE`; no direct p401 node01 output exists yet for same-ROI comparison.
- Numba runtime was 289.82s with two threads. The original direct p401 CPU process PID14836 was still alive at the latest check (CPU ~1703s, working set ~156MB), with no checkpoint/node NPZ in its expected output directory. The direct runner writes at node completion, so preserve it; do not duplicate, terminate, or replace with another anchor.
- The p201 exact-map/profile closure remains the only completed direct-vs-Numba comparison. p401 replay completion alone is not a cross-check. The prepared auditor `audit_v57_numba_p401_direct_rs_v1.py` should run only after the same-key direct node file and metadata are present. If this closure passes, next gate is a separately versioned full37 Numba p401 runner with per-node/per-row resumable outputs and area-weighted summary; do not launch before the same-ROI comparison is verified.


## 2026-11-03 prepared full37 Numba p401 continuation (gated, not started)
- In response to the same-anchor p401 closure request, prepared a separate resumable 37-node Numba batch runner and fullcore profile auditor; neither was launched. This avoids spending the 37-node cost before the direct-vs-Numba node01 p401 comparison passes.
- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p401_v3.py`, SHA256 `94156C3FBC5220C7CD8C5E3EB1EE125C47E3AE083CF8A3EE93001DA7C96A78AD`; reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_run_v57_numba_fullcore_p401_v3.md`, SHA256 `1D34B90845BF606EC7FAC98C0AE5B624F1DE355FE2E5059D7EE69FB93D33169D`. Static py_compile passed. It binds the 37 v60 source nodes and their area weights, v57 ZMX, wavefront model, p201 reference, and exact Numba kernel. It holds a common calibrated sensor ROI/pixel indices/projection axis, saves each node and per-node row-prefix checkpoint, and refuses inconsistent geometry or checkpoint hashes. Intended output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/`.
- Aggregator/auditor: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_fullcore_p401_v1.py`, SHA256 `33977715350838B3D32C4D57B6E3D90A38E4FD41F3E1ACC626198E9D80A640BE`; reproduction SHA256 `1FD739E931A3BEBEF91A53A1DC122922721BB3F0418F8FE01DF8BBAE8EEDC07F`. Static py_compile passed. It requires all 37 complete/hash-matched maps, checks source weights and shared pixel/projection coordinates, recomputes the noncoherent weighted map/profile and profile-power closure, then reports corrected-crossing FWHM and ROI-edge fraction as diagnostics only.
- The active direct CPU p401 PID14836 (f5/400nm/m56, 64×128, ROI401², GL3) remains alive and has not emitted node01/checkpoint in the expected output as of the latest read. The Numba same-key node01 replay is complete at `.../v57_numba_exact_rs_speed_check_v1/node01_p401/` but its result is `NUMERICAL_MAP_PENDING_REFERENCE_NOT_ACCEPTANCE`; do not launch the full37 runner until a matching direct node01 NPZ/metadata permits a same-map/profile comparison.
- Full task status remains incomplete. The p201 Numba exact replay passed implementation closure at its single node, but p201 ROI energy was not converged. No full-core p401 or fullband fixed-extraction FWHM acceptance has been established.


## 2026-11-03 live follow-up after Numba p401 replay
- Direct f5/400nm/m56 p401 runner PID14836 is still active; latest inspection found no node01 NPZ/JSON or checkpoint in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`. CPU time ~2032s, working set ~154MB. The direct runner writes only after a complete source node, so preserve it. The completed Numba p401 node map remains reference-pending, and no p401 AB audit/full37 Numba run has been started.
- Other active jobs, latest disk checkpoints: adaptive PID19976 2,375/19,920, checkpoint SHA256 `ADB9631B5CE3D957B292C487AA9113B278412ABFE268319BC55E00EFDACF6D00`; exception classification PID10668 7,630/46,915, SHA256 `DBF4A159510C844B7FA3701578280B7723447F48923EE77578F38317ED2CA45F`; nested-v3 PID9424 425/722, SHA256 `25A371A8BA70B91416B15741635C6EDCE647416B47A7517F7C21D9435B7393CE`. They remain finite-geometry/classification screening and do not establish continuous coverage, physical obscuration/efficiency, or fixed-extraction FWHM.


## 2026-11-03 same-anchor p401 closure and full37 Numba start
- Direct CPU p401 node01 appeared at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/node_01.npz` (SHA256 `ABC81DAFB120FF8DEFBE4F5027768ABD520B1983A9F4C82417B0DCB670081EA5`); its checkpoint at comparison was SHA256 `86609BA5D1C26891633240079BC5E3C14890EC0B3029FB5288A69BA5E41C2EE8` and bound metadata includes f5/400nm/m56, node1, 64×128, 401², GL3, dispersion 4575.055345 µm/nm.
- Ran prepared p401 map/profile auditor. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/result.json`, SHA256 `EFD9A049468734F05EB5820A1BFB88267FD4F168A8F5A368E10747E3C52576FE`; profile NPZ SHA256 `686083A49C4B7F90986A24CF0F927DD1011E1B3BE4E2BDE9C2233B417D6C9354`. Same 401² map: maximum relative difference `1.6711249e−13`, p99 `4.7441394e−14`, RMS `1.4485801e−14`, integrated-power ratio 1.0; 405-bin profile max relative difference `3.3473264e−12`, integrated ratio 1.0000000000000004. Corrected profile FWHM was 27.954487271559547 µm (direct) and 27.9544872715583 µm (Numba), difference `−1.2470e−12 µm`. This establishes numerical implementation equivalence for this one fixed source node, pupil, and ROI; it is not ROI/pupil convergence or full-core optical acceptance.
- After this closure, launched the prepared 37-node Numba p401 replay as PID2760 at BelowNormal, one thread, checkpoint every four image rows, to avoid adding high priority under saturated CPU load. Launch record/logs: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_run_20261103T190000/`; intended results: `.../v57_numba_fullcore_p401_v3_f5_400nm_m56/`. Manifest SHA256 `FC54A16E54919E056368F646F1A60065C195985AB903AFB70BD3D217A13B3658`; initial checkpoint SHA256 `62461A249CB718A18AD8289031E4F6D6DF97E7A9A6229D51A259253BD7219525`. At launch verification the process was alive, stderr empty, no completed node yet (initialization/first node). It preserves fixed detector pixels/projection and source area weights per v60 table.
- Direct CPU p401 remains an independent full37 run; do not stop or overwrite it. This single-node closure only validates the accelerated implementation. Full-core output still needs weighted map/profile closure, ROI-edge/W90 convergence, pupil/source convergence, and ultimately calibration/holdout across the full band.


## 2026-11-03 fullcore Numba p401 first row checkpoint
- PID2760 remains alive at BelowNormal/one thread. First source node is f5/400nm/m56/node01, 401×401 float64 pixel map, source area weight 0.027027027027027067, 20/401 rows committed. Checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/node_01.checkpoint.json` SHA256 `B6062D3BF13A38B4E71E3346258FA77453DB65EBC3B31E711B37BF1B7CAE0BB3`; `node_01.checkpoint.npz` prefix independently recomputed and matches `C62A428E70FBCFA72F2DDA9A1FE2C33F09817518BCD6FCE65D9884AB7FDC5B8D`. stdout shows committed rows 4,8,12,16 and the checkpoint advanced to 20; stderr is empty. Runtime is under saturated 8-core shared CPU, so early single-node estimate is about 8 minutes and whole37 may take several hours; update from measured completed nodes.
- The active original direct p401 runner PID14836 remains separate and has node01 in its checkpoint; it continues through its own source-node batch. Do not merge its checkpoint into the Numba run.
- Concurrent status at this read: five-fiber adaptive finite-geometry refinement 2,375/19,920; exception classification 7,630/46,915; nested-v3 screening 425/722. These are not optical acceptance outputs.


## 2026-11-03 live fullcore p401 / global finite-screen checkpoint
- Numba full37 p401 PID2760, BelowNormal/1 thread: node01 at 68/401 image rows. Checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/node_01.checkpoint.json` SHA256 `EA23D700F8733185737A4769826ADAEBF430559209D71B79821A1ECBE6C5FE1B`; its 401×401 float64 NPZ prefix hash independently matched the checkpoint. Stdout advanced through 68 rows; stderr empty. Under current shared CPU saturation, observed pace implies roughly 9–10min for this node and ~6h for one p401 full37 anchor; actual rate varies by scheduling.
- Same-anchor exact-kernel closure is complete at one source node/p401: audit result `.../v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/result.json` SHA256 `EFD9A049468734F05EB5820A1BFB88267FD4F168A8F5A368E10747E3C52576FE`. Map maximum relative difference 1.6711e−13, profile maximum relative difference 3.3473e−12, corrected-FWHM difference −1.2470e−12 µm. This validates implementation equivalence only, not pupil/ROI/source convergence. Original direct p401 PID14836 remains alive and separate.
- Current finite full-core adaptive runner PID19976 is 2,850/19,920; exception classification PID10668 is 9,030/46,915; nested midpoint screen PID9424 is 435/722. These jobs remain active. Full 2nm finite 37-core×16-direction all-order scan is complete; none provides continuous λ/NA error bounds or physical obscuration/efficiency.
- Full fixed-extraction plan remains 1,519 calibration responses plus 794 independent holdouts over 375 branches. Scaling every response to p401×37 would be several thousand core-hours at current observed throughput; the current batch is a numerical anchor. A stratified response acceleration/screening method still needs validation, and no full-band fixed-extraction W90/FWHM worst-case result is yet established.


## 2026-11-03 calibrated fixed-strip/profile pilot
- Added a calibrated-center EE90 pilot on the existing complete f5/400nm/m56 p201 full-core response. Result W90=`1629.987959 µm`, EE=`0.899999999999968`, ROI perimeter power=`1.996919%`; input response hash is bound in output. The p201 map is 201² and remains truncated; do not freeze this width.
- Implemented versioned polygon-clipped fixed-strip extraction. Synthetic pixel-area controls exactly returned 81 µm² for a full pixel, 40.5 µm² for a half-width strip, and 81 µm² after rotated-bin partition. The first v1 extraction had reversed strip inequalities and returned zero power; it is retained and marked invalid. v2 corrected the inequalities and got strip/ROI energy `0.8999964`, consistent with W90 to `3.6e-6` absolute.
- p201 extracted profile has 7 connected above-half intervals and 21 local peaks; global-peak connected width `60.2264 µm`; conservative all-component envelope `1792.7105 µm`. This large difference reveals that a single connected FWHM hides multi-lobed response structure. Candidate conservative envelope rule is not taskbook-defined; calibration/holdout still required.
- Applied same p201-derived W90 and fixed operator to same-key f5/400nm/m56/node01 p401 direct/Numba maps. Profiles agree across 407 bins (peak-normalized maximum difference `8.23e-16`, integrated-power ratio 1.0); both connected widths `25.0506593 µm = 0.00547549 nm`. This validates extraction implementation agreement only for one source node. The node's strip/ROI power is 45.157%, not full-core flux.
- Numba full37 p401 runner PID2760 now completed node01 401/401 rows; fullcore checkpoint lists node01 map SHA `B16252028E3E761DA0A959EA88B9880286256BBF42A95B5F3D6594BEE831080D`; the node map exactly matches the earlier Numba p401 map and differs from direct by max absolute pixel intensity `2.27e-11` (total-power ratio 1). The remaining 36 nodes are not yet complete, so there is no p401 full-core aggregate. The active direct p401 process PID14836 has one node in its checkpoint.
- Current concurrent finite-geometry jobs at this snapshot: adaptive PID19976 3,500/19,920; exception classification PID10668 10,940/46,915; nested-v3 PID9424 445/722. These remain finite-sample screens only.
- Artifacts and exact commands are documented in `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fixed_extraction_p201_and_p401_node01_pilots.md`. No full-band fixed-extraction W90/FWHM or acceptance conclusion has been reached.


## 2026-11-03 19:25 p601 f5/365.5nm/m61 launch and checkpoint
- Prepared v3 after two preserved initialization failures. v1 referenced nonexistent p201; v2 lacked P201 variable. Both failed before tracing. The launched v3 binds the actual same-key p201 reference `f5_365.5nm_m61_nr32_np64_p201_s3/node_01.npz`, SHA `6B9DF2AD7179F16667391B390423BC3049A6DBF8FBD87AB098F33963A8C07A37`; uses it only as a nested diagnostic hash, not as p601 input response.
- PID23632 started BelowNormal with one thread, row chunks of 4. f5/365.5nm/m61, NR64×NPHI128, full37 area nodes, 601² fixed active-array ROI, 9µm pixels, GL3. Script SHA `5AE837865B9401CB0AEEE7BCF67ACE20B0E8B47A5EF2D1EBCB921F0485A7D4FF`; repro SHA `81F0FEB60B54392C038081CA0434ABFAF9CB35E8B5D371A3CE97DFF8D69A8141`.
- Result folder `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61`; logs `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v3_run_20261103T192510`. At checkpoint, node01 `40/601` rows, prefix `17E403D258A6697DBB65273B76FB44BC701B8FF85C3BA8E2CD99A9220853B030`, node checkpoint SHA `21E8B6FED71012E6CDCDB601C42FF5EEBD505358DFF70B7A2C87E1EEAC74DF5D`; top status RUNNING, SHA `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`; stderr empty. Active `manifest.json` has a static PREPARED_NOT_STARTED status field, while checkpoint.json is authoritative RUNNING.
- At same read, Numba p401 PID2760 has 2 completed nodes; direct p401 PID14836 still active; adaptive PID19976 4,100/19,920; exception classifier PID10668 12,540/46,915; nested-v3 PID9424 450/722. Keep finite geometry, exception classification, and optical FWHM evidence separate.


## 2026-11-03 19:28 p601 checkpoint refresh
- PID23632 p601 node01 reached 92/601 rows, prefix SHA `8F9358C987827A0E4A2D8C37F565615239680F719B75D52EBD48A29373140397`, node checkpoint SHA `EE4830BF9CDF2EC141A99976B518FE486D2A3E8B6CD0F0942174EB421ED94F04`, top checkpoint SHA `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2` with status `RUNNING`; stderr empty. Snapshot JSON SHA `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`.
- PID2760 p401 top checkpoint has two completed nodes. PID19976 adaptive 4,200/19,920; PID10668 classifier 12,950/46,915; PID9424 nested screen 450/722, latest JSONL output extends past checkpoint aggregate. Continue running without restart.


### Path correction and latest p601 progress (19:30)
- Path erratum: the earlier 19:28 run-snapshot citation accidentally duplicated the repository-relative `work/04_results_and_datasets/...` prefix. Preserve the old line as an erratum record; the actual file path is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` (SHA256 `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`). The incorrectly doubled path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` does not exist.
- PID23632 is still active at BelowNormal, one thread. p601 node01 has advanced to 164/601 rows; prefix SHA256 `B07107D0BB7842E495D6FF824D8F105CAAD8D7EE226CA6F11AC557527BD67620`, node checkpoint SHA256 `D329204A669AE566EE0AFFCB42D0F1058CA96712D76769B883BC54E9FA49B911`; top checkpoint `RUNNING` SHA256 `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`; stderr bytes `0`. No complete p601 source-node map or profile exists yet.

### 2026-11-03 19:35 — start one-factor p201 pupil run
- Preflight: Python compile/help passed; p201 NR32×64 exact-key reference exists and its SHA was recorded; output directory was absent, so a unique output location was used.
- PID2668 launched BelowNormal with one thread and row checkpoints every four rows. Checkpoint `RUNNING` and manifest were created; no first node-row checkpoint yet at log time.
- The design holds ROI, detector pixel coordinates, source nodes, and extraction projection fixed while refining only pupil sampling. It is diagnostic and cannot alone establish final W90/FWHM acceptance. The parallel p601 ROI run remains separate and unchanged.

### 2026-11-03 19:36 — p201 pupil-refinement first checkpoint
- PID2668 node01 reached 56/201 rows; row-prefix SHA256 `6268641576CB0FF5E460F0B529204DA01E540AF0395ED13DF04871B064A23B1A`; checkpoint JSON SHA256 `B9813C0B39A1AA275616CCC8A6016E6D99CDA825D5050E5B6E3BA7FFAEC90994`; stderr empty. Run is active; this partial image is not a result.
- Acceptance-grid reminder from taskbook review: add five-fiber 1nm all-relevant-order baseline after current screening layer; adaptive selected tasks do not replace it. Numerical acceptance limits: FWHM change ≤0.0005nm and ≤3%, received power change ≤1%.

### 2026-11-03 19:38 — p201 NR64×128 node01 result
- Node01 pixel map completed (201×201, finite); NPZ SHA256 `939009231FF80BDD8364EA663E8E8EDD8F9F7D72D82E968E1EAE7ABB40CBB726`, metadata SHA256 `7367C95E66021FA464B070C05836ADA73D6AF826786DEEE85A91D27DAFB82C29`; metadata hash binding and recorded NPZ SHA agree. ROI perimeter power fraction=1.96568788%.
- Same-pixel-grid comparison to direct-RS NR32×64 has 0.252216 in-ROI power ratio and 0.139943 max normalized-profile difference, but also changes backend; retain as a warning, not a pupil convergence result. Half-height crossings remain near ROI limits. Continue full37 and use matching Numba p601 to isolate ROI.

### 2026-11-03 19:40 — source quadrature audit and pixel-kernel closure
- Verified v60/v68/v71 fiber5 node sets all share exact center (0,1.6mm), equal weights 1/N and reach nearly 200µm; nodes are non-nested. They are valid candidate area-density levels for empirical 37→91→181 sensitivity after active 37-node runs, not a strict nested error bound.
- Ran a 16-pixel direct complex NumPy RS vs Numba comparison on node01 at the exact p201 key. Max relative difference 5.48e-15; against saved NR64×128 map max difference 8.47e-15. Script/result hashes are recorded in TASK_STATE and sources. High-vs-low pupil grid difference remains; this check only rules out sampled kernel arithmetic mismatch.

### 2026-11-03 19:39 — prepared next pupil level
- Prepared and statically checked a separate p201 NR128×256 full37 runner/reproduction; unique target output remains absent. It is queued behind the active p201 NR64×128 and p601 NR64×128 work to avoid overloading the host.
- Scope correction: sampled direct-vs-Numba arithmetic closure does not strictly assign the entire profile change to pupil sampling. Full-map paired evidence is still needed.

### 2026-11-03 19:45 — p201 node03 complete
- Full node03 map finished; p201 NR64×128 cumulative 3/37. Node checkpoint SHA256 `D9980DB09DEDEA420F84BEE366009A30649AB1C2C43F7146FC0A4F830D832739`; row prefix SHA256 `36B7F0229FDFBDD87767B515D07C327E4B953E9851758E76D1FD07915DD71527`; ROI perimeter power 1.9715%.
- NR128×256 remains unstarted pending one available CPU core; other scientific jobs still active.

### 2026-11-03 — p201/p601 nested ROI audit固化
- 将既有内联核验固化为版本化脚本，并复现成功。node01同像素索引图逐像素完全一致；p201仅覆盖p601图总能量的11.1997%，其外有88.8003%；周边像素比例p201 1.9657%、p601 0.6714%。
- 该证据说明小ROI裁切严重、较大ROI单节点边界项降低；它不证明全芯ROI收敛或固定提取FWHM。p201和p601整芯作业继续运行，未中断/重启。脚本、结果、输入哈希见TASK_STATE和sources。

### Checkpoint hash correction
- 修正前条目中 p201 node04 checkpoint SHA 的排版空格：正确SHA `755196EABBC2595D7AB7747088A51B667CE5206470C051036244C648A8A3BBA3`。复核时 p201仍4/37；p601 node02已到68/601，SHA `F1AB8EB0A62707B63F7B9FF88C44C1CAB7DFA7313CE47788EB0333F1B5DCC564`。

### 2026-11-03 19:52 — p201/p601 continue
- p201 advanced to 5/37, node05 map written with all 201 rows; p601 node02 advanced to 132/601 rows. Both PIDs remained active and CPU time increased. No repeated job was launched.
- NR128×256 pupil refinement remains queued until system capacity check shows an idle core.

### 2026-11-03 19:54 — running-state/load check
- CPU counters: 100% busy, 0% idle. Seven target processes remained active with recent CPU growth; no duplicate or additional job started.
- p201 5/37; p601 192/601 rows in node02; Numba p401 360/401 rows in node05; nested 470/722; exception reclassification 18,070/46,915; adaptive geometry 5,825/19,920. Direct p401 only has node01.
- No five-fiber fullband acceptance conclusion yet; the 2nm all-order and f1-only 1nm outputs remain finite-geometry screens.

### 2026-11-03 19:56 — new checkpoint progress
- Numba p401 node05 image reached 401/401 rows; p601 node02 reached 228/601. p201 stayed at 5/37 top-level; process CPU was increasing and no new node06 file existed yet.
- Adaptive geometry 5,900/19,920; exception classification 18,300/46,915; nested angular refinement 470/722. Host remained fully busy, so no additional compute was launched.


### 2026-11-03 — candidate schedule vs 2nm all-order finite-grid audit
- Kept v1 audit output unchanged; it exposed two reporting defects: odd 1nm pairs were compared against an even-only 2nm table, producing 1,000 false mismatches (5 fibers × 200 odd λ), and a repeated JSON `sha256` key overwrote one sidecar digest.
- Added v2 audit in a new code/result path. Preflight and full scan succeeded; 75,375 raw rows and SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4` match the frozen all-order checkpoint/summary. Corrected comparison gives zero assigned-order mismatches on even λ; 1,000 odd λ pairs are explicitly untested. Of 2,367 detected sampled-hit order keys, candidate±adjacent omitted zero, nonadjacent nonassigned hits=0; v4-emulated even-grid hit closure missing=0.
- v2 result SHA256 `DA075C9BB6DAD6D32470D98BAC76AA39C746346D8D4A1A0E5A012FC8F4DE1EB5`; sidecar hashes are separately recorded (empty hit omissions; legacy exception keys SHA `7B59C19E999DDB7E6B7211890B265A8F565B79FBCD0F0B9A96F5D49012DE805C`).
- Exception classifier remains active, with 20,380/46,915 checkpoint-bound groups classified to date: 20,377 nonpropagating, 3 unclassified/mixed, 26,535 pending; prefix hash `22A0C4844FC9CB748987AA04699E57FE44EFC48554580AB36B19558CA12E58B7`.
- Limits: finite 37-core-node × 16-direction geometry at even λ only; no continuous 1nm validation from this audit, no solid-body obstruction/efficiency, and no optical LSF/FWHM acceptance.

### 2026-11-03 — two-node p201/p601 nested ROI audit
- Added read-only node01/node02 nested ROI audit v2 and reproduction. Both same-key maps match p601 at identical global pixel indices bitwise; node files matched metadata and top-level checkpoints.
- p201/p601 total-map energy ratios: 0.111997 and 0.111892. p201 edge fractions 1.9657% / 1.9481%; p601 0.6714% / 0.6618%. Main-peak nearest half crossings from saved projected profiles give p201 widths 1800.99/1796.23µm and p601 5396.50/5394.87µm; p201 crossings lie ~4 bins from profile bounds, p601 ~12 bins, while both widths occupy ~96% of the domain. This indicates the apparent width is still ROI-dependent.
- Result SHA256 `FD85E042E005EE9DEC8B3E8D85B8DC2F882BBE7D301DCB7519596244D0342618`; not a full-core or fixed-extraction acceptance result.

### 2026-11-03 — active simulation checkpoint after nested ROI audit
- Existing processes continued without restart. CPU load was 100%; no new heavy run launched. p201=8/37, p601=2/37, Numba p401=6 completed nodes, direct p401 active, nested NA=485/722, five-fiber adaptive=7,000/19,920.
- Exception classification=21,500/46,915 with checkpoint-bound prefix SHA `78C5AB4D13BB37C953001A42FD820CCA12C85CFAC49643B631007AC10706A6B8`: 21,497 nonpropagating, 3 mixed/unclassified, 25,415 pending.
- The new node01/02 p201-p601 ROI audit is limited to two source nodes and does not establish full-core convergence or FWHM.


### 2026-11-03 — live run audit and 1 nm runner start
- CPU load read 100%; all seven prior PIDs 2668/23632/2760/14836/9424/19976/10668 still active with increasing CPU time. No natural completion released capacity. Parent-started 1 nm five-fiber runner PID14588 is also active; latest stdout 50/8,421, current f1@210nm/m107, elapsed 64.7s; stderr empty, no checkpoint/result file yet. No duplicate run started.
- Checkpoints: p201=9/37; p601=2/37 complete and node03=144/601 rows; Numba p401=6 nodes complete and node07=224/401 rows; direct p401 active with one top-level node; nested=490/722; adaptive=7,250/19,920; exception classification=22,120/46,915 (21,787 nonpropagating, 3 mixed/unclassified, 24,795 pending). All-order 2 nm scan complete 75,375/75,375. Hashes and exact paths are recorded in the current TASK_STATE snapshot.
- Current computation remains finite-geometry screening; physical obscuration/efficiency and converged fixed-extraction FWHM remain unverified.


### 2026-11-03 — 1 nm run progress check
- PID14588 remains active; stdout progressed 50→100/8,421, latest key f1@219nm/m103; stderr empty, no checkpoint/result file yet. CPU LoadPercentage 100%; other runs remain active and untouched.


### 2026-11-03 — first checkpoint-bound 1 nm prefix audit
- Runner PID14588: 175/8,421 samples, elapsed 249.5s; approximately 0.70 s/sample. Checkpoint SHA256 `1D8B612515CD4ACAFE286E344741C4060AFF572A78DEC56BC46462C5E05BD317`; bound 175-row prefix SHA256 `3B6298D136BA3439CD3548392F780CDC7675C90A3AD224DC0EE99B9045B1F3C6` matches checkpoint. Six additional JSONL rows at read time were beyond the checkpoint and excluded.
- Prefix contains 103,600 rays: in-array 67,253; outside active-array edge 36,043; P3-exit aperture clips 304; malformed rows 0. Fiber1 only at this stage. CPU still 100%, all other jobs remain active.
- Screening evidence only; no continuous-domain or optical/FWHM acceptance claim.


### 2026-11-03 — 1 nm runner checkpoint 200
- PID14588, 200/8,421 tasks, 286.1s elapsed, f1@237nm/m96. Checkpoint SHA256 `9410D6BE6D96454B19B6A83AADC924C52842B20C6C9E40F7CDFCAD1DD8D39078`; 200-row bound prefix SHA256 `BDC5F8EACABF0A0801FA6FBD8454F668CA78B7D1EB2959E3EF7B8968E96A68A8` matches; 17 trailing rows beyond checkpoint excluded. 118,400 rays: 77,465 in-array, 40,631 outside active-array edge, 304 P3-exit clips; malformed=0. CPU remains 100%, no previous job released capacity.


### 2026-11-03 — 1 nm prefix integrity at 300 rows
- PID14588 300/8,421, current f1@256nm/m88. Checkpoint SHA256 `2B16CB5F4E237D57E191C65592B4CB9AF8AED533B14B232411D0EDB4CE871828`; bound prefix SHA256 `F528F99A9F6554F44798F51747F97490A7EDDC3A4D4B1634DF0017CFC924F45D` matches; 19 trailing physical rows excluded. No malformed rows; 177,600 rays: in-array 114,210, active-edge outside 62,704, P3-exit aperture clips 686. Fiber1 only.


### 2026-11-03 — 1 nm checkpoint 325 integrity
- PID14588 advanced to 325/8,421, current f1@261nm/m87. Checkpoint-bound rows SHA256 `7E012F2A0F3CCA80E043D0056B8EBA7633B7400F30720876837F3CE2859EAC23` matches; 331 physical JSONL rows were present, six trailing rows excluded. Stderr remains empty and progress logs refresh every 25 tasks.


### 2026-11-03 — 1 nm checkpoint 350
- PID14588 advanced to 350/8,421; current f1@266nm/m85, elapsed494.2s. Checkpoint-bound prefix SHA256 `235C6AC6DB64A2667574F275A96A0778B1ACE2F4209B15FA1BBC1388613E0F98` matches checkpoint SHA256 `E507165F68F8E80EA997F9BA102A92B94A99AA729D246EEA3DB76CFB2BEFA0AA`. Four extra physical JSONL rows were not included.


### 2026-11-03 — 1 nm checkpoint 400; ETA correction
- PID14588 reached 400/8,421, current f1@276nm/m82, elapsed561.6s. Checkpoint SHA256 `253472C21C5D27F076E1D00E065AFB43186DC54084909C122975BAAD2E040841`; bound prefix SHA256 `DBD03481281A4D851347484E006F05F1D96F5EA1BB1C26D08BC27D958716608C` matches. 16 trailing rows were excluded. 236,800 rays: in-array 150,022, outside 85,476, P3-exit clip 1,302; malformed 0.
- Corrected earlier ETA arithmetic: 1.404s/sample implies about 188 minutes remaining for 8,021 tasks (not 96 minutes).


### 2026-11-03 — 1 nm checkpoint 475 integrity
- PID14588: 475/8,421 tasks, current f1@291nm/m79. Bound-prefix SHA256 `E8F3C7BE2D7D88D8FCC6E34F93FBC84AA1D51419263F6671C449FFABB3ED2EDC` matches checkpoint SHA256 `5F95921CA5F38C18DD1983B14BBBFA35F7EFE0D7E481773528F6C3CCD2174056`; 478 physical rows present, three excluded. 281,200 rays: in-array 175,699, outside 103,268, P3-exit clip 2,233; malformed=0.


### 2026-11-03 — 1 nm checkpoint 500
- PID14588 at 500/8,421, f1@297nm/m74, elapsed685.6s. 500-row bound prefix SHA256 `F5F4D122D81E3B9C43E183FBA31BBA6D665C510D44AD2545140886EF7A293F73` matches; checkpoint file SHA256 `EE1C22609D98104C0A3298985BB889F78F0382943F4293F6486910336AEB8FF8`. 506 physical rows, six unbound; 72.2MB. CPU use increased; stderr empty.


### 2026-11-03 — 1 nm checkpoint 550 integrity
- PID14588 at 550/8,421, f1@307nm/m74, elapsed752.7s. Prefix SHA256 `AB06062B15CE6A564CC2CEECC27F0FC95702E9C6C3304E5A85B992B906AB2658` matches checkpoint SHA256 `EBBF5618AA58F39615C8BF98561DFB5884A0EB9D977AB27E38D8B729F1E91EBB`; 15 unbound tail lines excluded. 325,600 rays: in-array201,667, outside120,581, P3 exit3,352; malformed0. Estimated ~180min remain at current rate.


### 2026-11-03 — 1 nm checkpoint 600 integrity
- PID14588 600/8,421, f1@318nm/m70. Bound prefix SHA256 `31173B3A62D8F2154177E030FB9727F08972FADC0B240CEF1FE9654FBE0CE7D6` matches checkpoint SHA256 `CF01076CCC5EF34D8194483A9C4B49CB9FF088A7B2FD7A90DF8BA3DBAF91F8CC`. 620 physical JSONL lines; 20 unbound lines excluded. Ray states: in-array217,688/outside132,942/P3 exit4,570; malformed0.


### 2026-11-03 — 1 nm checkpoint 625 integrity
- PID14588 at 625/8,421, f1@323nm/m71, elapsed854.1s. Bound-prefix SHA256 `48FBBB6803A7143F582E6BBE54D6C44CA5B74BA1F52FAE317FFF15C11542565D` matches checkpoint SHA256 `19AB3FBEB6551DC011BA11FD68571705BA30DEC0168352E8B12A2226AD55F1EF`; 16 trailing JSONL rows excluded. 370,000 rays: in-array225,976/outside138,922/P3 exit5,102; malformed0.


### 2026-11-03 — 1 nm checkpoint 675 integrity
- PID14588 at 675/8,421, f1@334nm/m69. Bound-prefix SHA256 `21399F76CD111EF5AA475AA3CD72E027921C41E3B6402FA040B91DD4A496E727` matches checkpoint SHA256 `01657E6154382A67DD3971618410F52551AB6D988D4E98AB8BD57D31388B90C7`; ten trailing JSONL rows excluded. 399,600 rays: in-array242,602, outside150,524, P3-exit6,474; malformed0.


### 2026-11-03 — 1 nm checkpoint 700 integrity
- PID14588 700/8,421, f1@340nm/m66, elapsed961.8s. Checkpoint SHA256 `2675E3D1080777B648773C3C71F3899398901B8166618E71D3E3CF8665C5FD64`; 700-row prefix SHA256 `C72C04315BABAEA688527EC5638CED3D6114C2F63CA786695276F39EB0EFE35C` matches. 725 physical lines, 25 post-checkpoint rows excluded.


### 2026-11-03 — 1 nm checkpoint 750 integrity
- PID14588 750/8,421, f1@352nm/m62, elapsed1,080.0s. Bound prefix SHA256 `A2061F1876615B21BF1DA76CFB12A44A2AD64B09765A67A074495AEAD191EC00` matches checkpoint SHA256 `086CE75A8C8B87D62413883A4209BF20CAC33A3DEC676D92E724C9BD8EBC9D31`; 23 physical trailing lines excluded. 444,000 rays: in-array266,164/outside169,390/P3 exit8,446; malformed0.


### 2026-11-03 — 1 nm checkpoint 775 integrity
- PID14588 775/8,421, f1@357nm/m64. Bound prefix SHA256 `A851B0DB7F1BB21E7C1237FDB96160077E0DAE574646494A037B06DD39D9923B` matches checkpoint; checkpoint digest `3881B85578D6A0DC8C8AC2B35926B3C8BF49AA9E3B7DF994538A7E1A1EBD704B`. 794 physical lines, 19 trailing excluded.


### 2026-11-03 — 1 nm checkpoint 825 integrity
- PID14588 825/8,421, f1@369nm/m61, elapsed1,182.9s. Bound prefix SHA256 `E4FAD8C6011C055E86707A1EBB5CEABBC8A186245F094C2F54F12D6D70E40D0B` matches checkpoint SHA256 `4D75B69DCD7EE1BF3527C4D7EAADCE1A74423F165182964ABD8D9F1030ADFEA6`; 837 physical rows and 12 excluded tail lines.


### 2026-11-03 — 1 nm checkpoint 850 integrity
- PID14588 850/8,421, f1@375nm/m59. Bound-prefix SHA256 `3EE69CF626365DFA289AD524EBD9A5F6BF54C4E823CB8AC4899E1FC7408DD7A0` matches checkpoint SHA256 `D404EBF68054EE9732D702D2E7C28AA7D54982A4C6B1370C8561E80DC783173D`; 25 tail rows beyond prefix excluded. 503,200 rays: in-array297,719/outside193,025/P3 exit12,456; malformed0.


### 2026-11-03 — 1 nm checkpoint 900 integrity
- PID14588 900/8,421, f1@387nm/m57. Bound-prefix SHA256 `478F6EDEC7897D1E3EBBBB66AA048F7952545E7AFF482624FBC76F63BAEAF7F5` matches checkpoint SHA256 `D09FFA45F5C858F46FD6D9B527284A906791D8CD41D614817D6945C898C51EA9`; 923 physical rows, 23 trailing excluded. 532,800 rays: in-array313,102/outside204,793/P3 exit14,905; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,000 integrity
- PID14588 1,000/8,421, f1@411nm/m56, elapsed1,436.1s. Bound-prefix SHA256 `023EAF3E2B545A222C2E42D7E4B359433A5A793751B93FA3620130B71E73B600` matches checkpoint SHA256 `66A69379736387F6C65C7A4018A4F55B400F8CB9153C73F48D693DD535D3B3E8`; 17 trailing rows excluded.


### 2026-11-03 — 1 nm checkpoint 1,125 integrity
- PID14588 1,125/8,421, f1@443nm/m50. Prefix SHA256 `D6FE5D546BC622378975AE3E83EC2F21FC863DE993561AA0FED121A71EF550C8` matches checkpoint SHA256 `F6165C6A60F5082ADE8E27D17593DE420B39147587A831C47E2CD547711A0598`; 17 trailing lines excluded. 666,000 rays: in-array379,027/outside258,165/P3 exit28,808; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,200 integrity
- PID14588 reached1,200/8,421 during audit, current f1@462nm/m49, elapsed1,671.6s. Prefix SHA256 `0AEAB3B48213305BBB9688EEDCDFA95865B08BAE57FB57B5C8D13A10C595A7A1` matches checkpoint SHA256 `4898A782516F0A9BB541809357CC12534914A3038D8B681E5530EBFA2E3BB8BA`; seven trailing lines excluded. 720,400 rays: in-array400,300/outside274,871/P3 exit35,229; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,350 integrity
- PID14588 1,350/8,421, f1@502nm/m46. Bound-prefix SHA256 `0360EDD0A4C3355D03DEEF917B7BE45B5397A4763E7CF523757024FF2F272E72` matches checkpoint SHA256 `8EE6FA89E53DAF4031A3AC14E0D1E3EE2748A97AC0BE3D0EBACCC02B42D48A12`; 15 trailing rows excluded. 799,200 rays: in-array440,654/outside308,694/P3 exit49,852; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,400 integrity
- PID14588 1,400/8,421, f1@516nm/m43. Bound-prefix SHA256 `2F476194482E66563AFDAC512EE916DC24FC497654E8A56FD796EFACF8812B84` matches checkpoint SHA256 `E612421AA6A9F97FA594C3235313C74D90B2153CE9C5B285489968EB2AE9FBA1`; 22 trailing rows excluded. 828,800 rays: in-array453,974/outside319,278/P3 exit55,548; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,450 integrity
- PID14588 1,450/8,421, f1@530nm/m41. Prefix SHA256 `E3DE563F5679F6494D6B4841F6FD21DB2FCB0587D34BC2C3B66E13C052E143FE` matches checkpoint SHA256 `FED59675AF635A74526C44F8CA5FDDB83F0BB57D42D8AA39894CA8DD4708222F`; 25 tail rows excluded. 858,400 rays: in-array466,846/outside329,800/P3 exit61,754; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,525 integrity
- PID14588 1,525/8,421, f1@551nm/m42. Bound-prefix SHA256 `22877949B63ECD8DB3B005ABE040CBFD516530582369C92A008B7317A8BA6E71` matches checkpoint SHA256 `30B7A69CE0CF27984458CD335D49F6B2485DA81BEC308358A434ECC1AB4FD532`; 13 tail rows excluded. 902,800 rays: in-array485,782/outside347,182/P3 exit69,836; malformed0.


### 2026-11-03 — 1 nm checkpoint 1,650 integrity
- PID14588 reached1,650/8,421 during audit, current f1@588nm/m38. Bound prefix SHA256 `16144E5F6A17B00F2D15A94292F1F491F470B959C843B1545682EB10C4917902` matches checkpoint SHA256 `37C2E7FD9A4BF77C34A29596F47899BA84D4D48B36C95101283ABF5B0892D865`; ten physical trailing lines excluded. 976,800 rays: in-array517,241/outside374,207/P3 exit85,352; malformed0.


### 2026-11-03 — fiber boundary audit at 1,700 rows
- Prefix hash `D25CCA47B10B4D57CCD7D75DFECEAFB165FF34E9981A8872DB2833FBEAD460CD` matched checkpoint SHA `D0CBD56B89A02969C46DDD6C225991C04C2E7A55F8B18FB534E24B075CCBB84D`. Counts: f1=1,685 rows spanning 200–600nm endpoints; f2=15 rows spanning 200–204nm so far. One ordered transition at row1,686; duplicate keys=0, malformed=0. Endpoint presence is task ordering only and does not establish completion or coverage.


### 2026-11-03 — 1 nm checkpoint 1,850 integrity and fiber transition
- PID14588 active at 1,850/8,421, current f2@235nm/m97; checkpoint and bound-prefix SHA256 both `6AEFEE93035FB3988B4D5737B36413C0D38D2A458BBA4D3D493F98BDAFC4E8BE`. 30 tail rows excluded.
- Prefix: f1=1,685 tasks (200–600nm endpoints present), f2=165 tasks (200–235nm); one transition at row1,686; unique keys=1,850; malformed=0. Ray states: in-array 601,121 / outside-array 418,742 / aperture clip 90,137.
- Endpoint presence remains task-order evidence only; full f1/five-fiber coverage is not complete. Finite 37×16 candidate-order geometry screen only; no continuous-domain bound, diffraction/efficiency or physical body obstruction.
- Eight validation PIDs remain active and CPU load is 100%; no duplicate/heavy job launched. Average throughput ~1.318 s/task; rough remaining ~144 min if rate holds.


### 2026-11-03 — 1 nm checkpoint 1,950 integrity
- PID14588 active at1,950/8,421, f2@249nm/m92. First-1,950-row SHA256 `4543EECC22BF34D3E3DDF96D21E6E7CD8DD1D2D2B3E31C2E0210BA9412D4C7FC` matches checkpoint; 25 physical tail rows excluded.
- Unique keys=1,950; malformed=0; f1=1,685, f2=265; one fiber transition at row1,686. Ray states: in_array628,974 / outside_array434,976 / aperture_clip90,450 (1,154,400 total).
- Throughput≈1.315s/task; rough remaining≈142min. Finite geometry only; no continuous-domain bound, physical bodies, efficiency, PSF or FWHM claim.


### 2026-11-03 — 1 nm checkpoint 2,100 integrity
- PID14588 active, f2@279nm/m81. First2,100-row SHA256 `D496670D90E083A9D5585404B6CB3356432EBE75521041079353BE2006EC1036` matches checkpoint; 14 physical trailing rows excluded.
- 2,100 unique keys, malformed=0; f1=1,685/f2=415, sole fiber transition row1,686. Rays: in_array683,310/outside_array468,250/aperture_clip91,640 (1,243,200 total).
- Finite geometry screen only, not continuous coverage or optical/FWHM acceptance. Average throughput≈1.306s/task; rough remaining≈138min.


### 2026-11-03 — 1 nm checkpoint 2,225 integrity
- PID14588 active at2,225/8,421, f2@305nm/m74. Bound-prefix/checkpoint SHA256 `469BF353633A06A2543EDBA18567CD539415AC9E1A8AC422CB9E0671AAA5AACF` matches; 19 trailing lines excluded.
- 2,225 unique keys, malformed0; fiber rows f1=1,685/f2=540; transition row1,686. Rays: in_array726,198/outside_array497,185/aperture_clip93,817.
- Average≈1.299s/task; rough ETA≈134min. Finite geometry screen only, no continuous acceptance/FWHM.


### 2026-11-03 — 1 nm checkpoint 2,350 integrity
- PID14588 active at2,350/8,421, f2@332nm/m69. Bound-prefix SHA256 `0A25919BB7A62475E74BE1D25EC56AD2BFEFB1FA1B7C8A337D0E2849C3E9BA0C` matches checkpoint; 25 tail lines excluded.
- 2,350 unique keys, malformed0; f1=1,685/f2=665, one transition row1,686. Rays: in_array767,121/outside_array527,032/aperture_clip97,047.
- Mean≈1.295s/task; rough remaining≈131min. Finite geometry screen, not optical acceptance/FWHM.


### 2026-11-03 — 1 nm checkpoint 2,475 integrity
- PID14588 active, f2@361nm/m61. First2,475-row SHA256 `E10DAD7138CB92F5DFA29ACDFB3D8A703348563F89C9DB78E23A9E2DF8E4B0A8` matches checkpoint; 23 unbound tail lines excluded.
- 2,475 unique keys, malformed0; f1=1,685/f2=790; one transition row1,686. Rays: in_array807,109/outside_array556,529/aperture_clip101,562.
- Mean≈1.287s/task; ETA≈128min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 2,550 integrity
- PID14588 active at2,550/8,421, f2@379nm/m57. Prefix/checkpoint SHA256 `5149C6FBA159725A17C4A9CAD8EB4FA1EE71336C5CF8A964FB8881C1DCDF9B64` match; 25 trailing lines excluded.
- 2,550 unique keys, malformed0; f1=1,685/f2=865; one transition at row1,686. Rays: in_array830,139/outside_array574,208/aperture_clip105,253.
- Average≈1.283s/task; rough ETA≈126min. Finite geometric screen only.


### 2026-11-03 — 1 nm checkpoint 2,675 integrity
- PID14588 active at2,675/8,421, f2@409nm/m54. Prefix/checkpoint SHA256 `8BC35AD687E52CDD92DF97CB2FBBAD0B3901BD976A5FB3887AEFC2C65C36A2C5` match; 17 tail lines excluded.
- 2,675 unique keys, malformed0; f1=1,685/f2=990, transition row1,686. Rays: in_array868,243/outside_array602,610/aperture_clip112,747.
- Mean≈1.277s/task; ETA≈122min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 2,750 integrity
- PID14588 active at2,750/8,421, f2@428nm/m51. Bound-prefix/checkpoint SHA256 `D05BDF3D6BE3ABF3304367A75EBD442FC7617353039498D95780D314361305A5` match; 20 tail rows excluded.
- 2,750 unique keys, malformed0; f1=1,685/f2=1,065, transition row1,686. Rays: in_array889,729/outside_array620,509/aperture_clip117,762.
- Mean≈1.279s/task; ETA≈121min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 2,850 integrity
- PID14588 active at2,850/8,421, f2@453nm/m50. Bound-prefix/checkpoint SHA256 `96F440A2A8A6A0881FAAFF5CE333CCC78295DFE91D763B5931BA5E081A8E35A8` match; 18 physical tail rows excluded.
- 2,850 unique keys, malformed0; f1=1,685/f2=1,165, transition row1,686. Rays: in_array918,735/outside_array642,567/aperture_clip125,898.
- Mean≈1.273s/task; ETA≈118min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 2,950 integrity
- PID14588 advanced to2,950/8,421 during audit, f2@479nm/m48. Prefix SHA256 `0B03AB9785B3D665502A6A174525CE408800D41FC24B6158C93E7484C222707B` matches checkpoint; ten physical tail lines excluded.
- 2,950 unique keys, malformed0; f1=1,685/f2=1,265, transition row1,686. Rays: in_array945,571/outside_array665,006/aperture_clip135,823.
- Average≈1.268s/task; rough ETA≈116min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 3,075 integrity
- During the requested3,050 audit PID14588 advanced to3,075/8,421, f2@513nm/m45. Bound-prefix/checkpoint SHA256 `C15F11E004E5A079D6F0F6CECDB6B9340D48499DD5762045A538343B970221DB` match; 14 tail lines excluded.
- 3,075 unique keys, malformed0; f1=1,685/f2=1,390; transition row1,686. Rays: in_array979,045/outside_array691,950/aperture_clip149,405.
- Mean≈1.267s/task; ETA≈113min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 3,200 integrity
- Requested3,175 audit found PID14588 at3,200/8,421, f2@549nm/m40. Prefix/checkpoint SHA256 `7AFFCAA342D57A7C8084468FE9904383578D07EF43570325BA77586EEA6C7E67` match; 16 tail rows excluded.
- 3,200 unique keys, malformed0; f1=1,685/f2=1,515, transition row1,686. Rays: in_array1,010,830/outside_array719,268/aperture_clip164,302.
- Mean≈1.264s/task; ETA≈110min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 3,300 integrity
- PID14588 advanced to3,300/8,421 during3,275 audit, current f2@578nm/m39. Prefix/checkpoint SHA256 `A58B754FFCF7AEF05B3B14FACFBFB53CB286845E6C6798B9DC8C182E7DFCC22B` match; 14 tail rows excluded.
- 3,300 unique keys, malformed0; f1=1,685/f2=1,615; transition row1,686. Rays: in_array1,036,342/outside_array740,027/aperture_clip177,231.
- Mean≈1.259s/task; ETA≈107min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 3,375 / fiber-3 transition
- PID14588 active at3,375/8,421, f3@201nm/m111. Bound-prefix/checkpoint SHA256 `EE90FE9E17541DD9F97927D0989CD5D645C6C31BDF50469EF19D498B026F8246` match; 20 tail lines excluded.
- 3,375 unique keys, malformed0; f1=1,685/f2=1,685/f3=5; ordered transitions row1,686 and3,371. Rays: in_array1,057,839/outside_array752,576/aperture_clip187,585.
- Mean≈1.257s/task; ETA≈106min. Finite geometry screen only; fiber endpoint/order appearance does not establish completion.


### 2026-11-03 — 1 nm checkpoint 3,525 integrity
- During3,500 audit PID14588 advanced to3,525/8,421, f3@229nm/m97. Bound-prefix/checkpoint SHA256 `BAFB0FE03D755239CDE8E7B2BEFCC65A1C8DE3DC1C5EB0EA6CBC6FA0B733D185` match; 17 tail rows excluded.
- 3,525 unique keys, malformed0; f1=1,685/f2=1,685/f3=155; transitions rows1,686 and3,371. Rays: in_array1,116,013/outside_array782,906/aperture_clip187,881.
- Mean≈1.251s/task; ETA≈102min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 3,675 integrity
- PID14588 at3,675/8,421, f3@257nm/m88. Prefix/checkpoint SHA256 `E7940647BBB0289C7AFFB2E237999DCFD02E252FAAD7297A7F5B7CF9D8E11EDE` match; 12 tail rows excluded.
- 3,675 unique keys, malformed0; f1=1,685/f2=1,685/f3=305; transitions row1,686 and3,371. Rays: in_array1,172,200/outside_array814,554/aperture_clip188,846.
- Mean≈1.244s/task; ETA≈98min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 3,825 integrity
- PID14588 advanced to3,825/8,421 during 3,800 review, f3@287nm/m80. Prefix/checkpoint SHA256 `08F2A0A7F0A4A2CAC81C053805CD066DE55C93B9A83F8716CC7D2EDEE63DD979` match; 13 tail rows excluded.
- 3,825 unique keys, malformed0; f1=1,685/f2=1,685/f3=455; transitions row1,686/3,371. Rays: in_array1,225,133/outside_array848,739/aperture_clip190,528.
- Mean≈1.239s/task; ETA≈95min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 3,950 integrity
- PID14588 active at3,950/8,421, f3@314nm/m70. Bound-prefix/checkpoint SHA256 `BF4A694B3A47899B3A066B0A03D9536E1D8535BF8A1520EC2E7B7BBF5627B257` match; 37 tail lines excluded.
- 3,950 unique keys, malformed0; f1=1,685/f2=1,685/f3=580; transition rows1,686/3,371. Rays: in_array1,267,265/outside_array877,643/aperture_clip193,492.
- Mean≈1.233s/task; ETA≈92min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 4,200 integrity
- PID14588 advanced to4,200/8,421 during the4,175 review, f3@370nm/m62. Bound-prefix/checkpoint SHA256 `77D310BD52006830CF3060A411D8C03C62C4EFE87A9B515B210EFFD16D6BBAA9` match; 17 tail lines excluded.
- 4,200 unique keys, malformed0; f1=1,685/f2=1,685/f3=830; transitions row1,686/3,371. Rays: in_array1,347,887/outside_array935,392/aperture_clip203,121.
- Mean≈1.219s/task; ETA≈86min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 4,425 integrity
- PID14588 active at4,425/8,421, f3@425nm/m54. Bound-prefix/checkpoint SHA256 `1F6EB9BF39EC41B299D2938B8F47662C4396973B2A161B3F5B8198D9680638EF` match; 40 tail rows excluded.
- 4,425 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,055; transitions row1,686/3,371. Rays: in_array1,415,501/outside_array985,922/aperture_clip218,177.
- Mean≈1.203s/task; ETA≈80min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 4,700 integrity
- PID14588 active at4,700/8,421, f3@497nm/m46. Bound-prefix/checkpoint SHA256 `EA5B3A152B799268EC6C0C139636A8AB4E3B049D586271FCE40C3B20F1CA64FE` match; 27 tail rows excluded.
- 4,700 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,330; transitions row1,686/3,371. Rays: in_array1,491,399/outside_array1,045,419/aperture_clip245,582.
- Mean≈1.186s/task; ETA≈74min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 4,950 integrity
- PID14588 active at4,950/8,421, f3@567nm/m41. Bound-prefix/checkpoint SHA256 `45086C19272A04FA30842E57D70C5A85DBB0A17BB99B2D9EDE76470DE8E47FD6` match; 32 tail rows excluded.
- 4,950 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,580; transitions row1,686/3,371. Rays: in_array1,556,459/outside_array1,094,986/aperture_clip278,955.
- Mean≈1.171s/task; ETA≈68min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 5,050 integrity
- During5,025 review PID14588 advanced to5,050/8,421, f3@598nm/m39. Bound-prefix/checkpoint SHA256 `240F2F6436105FC288568C249A54E5F081FBCD08F8094EE4FD4B3533E493B9FD` match; 26 tail lines excluded.
- 5,050 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,680; transitions row1,686/3,371. Rays: in_array1,582,626/outside_array1,114,236/aperture_clip292,738.
- Mean≈1.171s/task; ETA≈66min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 5,125 / fiber-4 transition
- PID14588 active at5,125/8,421, f4@214nm/m104. Bound-prefix/checkpoint SHA256 `215DAA68DFB34ED452C6CB2DB02D55D75184713933BC183FF553401D2DDE5E3E` match; 38 trailing lines excluded.
- 5,125 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=71; transitions row1,686/3,371/5,055. Rays: in_array1,612,519/outside_array1,128,669/aperture_clip292,812.
- Mean≈1.1715s/task; ETA≈64min. Finite geometry screen only; task transition does not imply coverage.


### 2026-11-03 — 1 nm checkpoint 5,325 integrity
- PID14588 active at5,325/8,421, f4@250nm/m92. Prefix/checkpoint SHA256 `C5E6A961966EA9B867180B272EC44D1BCA6F2CC9F64B103FE35387C59E87082D` match; 29 tail rows excluded.
- 5,325 unique keys, malformed0; fiber counts 1,685/1,685/1,684/271; transitions rows1,686/3,371/5,055. Rays: in_array1,687,696/outside1,170,547/aperture_clip294,157.
- Mean≈1.172s/task; ETA≈61min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 5,425 integrity
- During5,400 review PID14588 advanced to5,425/8,421, f4@270nm/m85. Prefix/checkpoint SHA256 `EBEC1BC7AEEDB6553BE5B70182148E9326F643CA43E41EB00E49A0D05C9D8959` match; 23 tail rows excluded.
- 5,425 unique keys, malformed0; fiber counts 1,685/1,685/1,684/371; transitions row1,686/3,371/5,055. Rays: in_array1,723,977/outside_array1,192,744/aperture_clip294,879.
- Mean≈1.175s/task; ETA≈59min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 5,525 integrity
- PID14588 active at5,525/8,421, f4@291nm/m75. Lightweight first5,525-row SHA256 `D8406DF704634ABAD8240FA46A089CCC5D7F29BE0125887E7217AB1C64511A4A` matches checkpoint; 25 tail lines excluded.
- 5,525 unique keys, malformed/unparsed0; f1=1,685/f2=1,685/f3=1,684/f4=471; transitions row1,686/3,371/5,055.
- Mean≈1.177s/task; ETA≈57min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 5,650 integrity
- PID14588 active at5,650/8,421, f4@317nm/m71. Prefix/checkpoint SHA256 `A069EE0A07C57C64DA1EC10DEBB65D77A96686BB230C3CA0043FEDD0837D92CF` match; 24 tail rows excluded.
- 5,650 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=596; transitions row1,686/3,371/5,055.
- Mean≈1.179s/task; ETA≈55min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 5,825 integrity
- PID14588 active at5,825/8,421, f4@356nm/m64. Bound-prefix/checkpoint SHA256 `C8E8CFEC1DFE24B412B06049B2A90A9BF78353EFCAB9611BABFC030754FF2CA4` match; 25 tail rows excluded.
- 5,825 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=771; transitions row1,686/3,371/5,055.
- Mean≈1.180s/task; ETA≈51min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 6,025 integrity
- PID14588 active at6,025/8,421, f4@404nm/m57. First6,025-row prefix SHA256 `8154527583B0046AE4C3FF4AC115F2D1B39FEF48302320F16CEBA649FB097167` matches checkpoint; 23 tail rows excluded.
- 6,025 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=971; transitions row1,686/3,371/5,055.
- Mean≈1.179s/task; ETA≈47min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 6,225 integrity
- PID14588 active at6,225/8,421, f4@455nm/m49. Prefix/checkpoint SHA256 `BDEFD1F8D44B2C1FF62FE245D74009D1C5962D779A0E84ACE9B3F9B307D942A1` match; 25 tail rows excluded.
- 6,225 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,171; transitions row1,686/3,371/5,055.
- Mean≈1.175s/task; ETA≈43min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 6,450 integrity
- PID14588 active at6,450/8,421, f4@515nm/m45. Prefix/checkpoint SHA256 `FC862B0543BCCF96BC6CFAB603C207888BF04332AB7EB9665777369053ED3B38` match; 13 tail rows excluded.
- 6,450 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,396; transitions row1,686/3,371/5,055.
- Mean≈1.169s/task; ETA≈38min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 6,650 integrity
- PID14588 active at6,650/8,421, f4@573nm/m38. Bound-prefix/checkpoint SHA256 `444850BCD987D51E3350EC60A1F7ABEB0A5B594EE2A5422263E9954FE4977B03` match; 25 tail rows excluded.
- 6,650 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,596; transitions row1,686/3,371/5,055.
- Mean≈1.165s/task; ETA≈34min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 6,750 / fiber-5 transition
- PID14588 active at6,750/8,421, f5@203nm/m110. Bound-prefix/checkpoint SHA256 `E2401C258D3E0F55E9CB7411108CE4FD8BF2113992A23F29730A7C61AEF28120` match; 12 tail rows excluded.
- 6,750 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=13; transitions row1,686/3,371/5,055/6,738.
- Mean≈1.161s/task; ETA≈32min. Finite geometry screen only; fiber5 just began.


### 2026-11-03 — 1 nm checkpoint 6,950 integrity
- PID14588 active at6,950/8,421, f5@239nm/m96. Bound-prefix/checkpoint SHA256 `15BF7E45D0C6AA1EA79BC43F1ADD6A7499BBB3F39216EC50FF9BB7B0BC49B276` match; 23 tail rows excluded.
- 6,950 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=213; transitions row1,686/3,371/5,055/6,738.
- Mean≈1.158s/task; ETA≈28min. Finite geometry only.


### 2026-11-03 — 1 nm checkpoint 7,175 integrity
- PID14588 active at7,175/8,421, f5@284nm/m78. Bound-prefix/checkpoint SHA256 `D9228D0A8E00105E27A9967D77AE0823282C77C89D0EC4616E7CD7DCFBE04235` match; 19 tail lines excluded.
- 7,175 unique keys, malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=438; transitions row1,686/3,371/5,055/6,738.
- Mean≈1.153s/task; ETA≈24min. Finite geometry screen only.


### 2026-11-03 — 1 nm checkpoint 7,250 integrity
- PID14588 active, 7,250/8,421; f5@299nm/m76, elapsed8,343.82s. First7,250 JSONL-row SHA256 `11233BBE276C4F123EB4547D1EF5321F27D9AC7F0E348C9BCFE804C82E04F3FC` matches checkpoint; physical file has7,288 lines, excluding38 post-checkpoint rows.
- Unique keys7,250, duplicate/malformed0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=513. States: in_array2,301,601; outside_array1,577,866; aperture_clip412,533. Approx.1.15s/task, ETA≈22.5min. Finite 37-core×16-direction candidate+adjacent geometry screen only.


## 2026-11-03 22:40 +08 — GPU边缘ROI与嵌套加密检查点

- 基于已完成13行p201筛查，选择f5/200nm/m110作为面阵边缘风险锚点：p201中心x索引8173，距8192阵列高x边界18像素；ROI裁剪明显。此次结果只定位风险点，不替代全带扫描。
- 新版v4运行完成全芯37/37，64×128传播瞳、GL3、401×401虚拟像素patch。远程PID30092，耗时722.2s；全部37个NPZ与checkpoint哈希匹配，本地快照再次核验37/37。结果SHA256 `7BA9D9B4F596FB1FC5F78F9516C53AA15E1BD362ECED9D4EF05A852487C6BC7`，checkpoint SHA256 `505AC40D22759FBFC822450A032A1C4146B0399BFE68490834F6C933C93AC2FE`。active patch为396×219；虚拟patch内加权active功率2.132956e9、detector外1.837809e9，active/virtual边缘能量分数0.7045%/0.9938%。局部patch内detector外占比46.2835%，不等于全焦平面截光率。全窗投影宽度1899.057µm / 局部标定斜率14956.169µm/nm = 0.126975nm，仅作ROI候选诊断，不是固定提取FWHM或通过/失败验收。
- 对p401 node19另用独立输出路径重新传播，401×401 node map SHA相同、最大像素差0；像素索引/active mask、PCHIP中心线/斜率、采样与像素面积定义相同。这支持跨ROI复用相同中心子图。
- 启动p601 nested runner v5时预检阻止仿真，原因是operator-manifest hash常量少字符；失败日志和空目录保留。v6修正后身份/源/波前/ZMX/中心线/瞳采样/像素积分等全部13项预检通过。PID37140于22:33:06启动p601，v6只对401²之外新增环带计算200,400像素/芯，复用经核验的160,801像素/芯；22:39:41 checkpoint为16/37，耗时约24s/芯，结果待完成。
- 远端块设备50GiB，挂载ext4仍为20GiB，22:39:41可用2,266,243,072B；未执行扩容/格式化，保持2GB余量要求。
- 整个独立Python任务仍未完成：覆盖为有限波长候选筛查；固定W90尚未数值冻结；ROI级profile与全带最差FWHM未收敛。接续同一p601检查点，比较固定提取和累计能量，再根据结果决定p801与全带自适应批次。

## 2026-11-03 - p401/p601 corrected fixed-aperture audit and p801 start

- Verified local p401 and p601 outputs are complete 37/37 and every node NPZ SHA matches its checkpoint; operator manifest SHA is 4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4. The p601 sidecar virtual map and active mask are consistent with the active detector map embedded in result.json.
- Corrected pixel semantics: W90 is computed on the unmasked virtual ROI plane; the measured fixed-aperture profile uses the active detector map only, with no renormalization. p401/p601 common 401x401 virtual and active maps are exactly equal. ROI powers are 3.970765e9 and 8.918083e9; p401 carries 44.52% of p601 local virtual ROI energy. Detector-off fractions within those finite patches are 46.28% and 56.48%.
- Local virtual-ROI W90 grows 3268.902 to 4898.993 um. Applying the pilot common width 4898.993 um to active maps gives FWHM 0.126504 and 0.185682 nm. These are not acceptance: only one anchor, finite-ROI W90, and edge truncation remains severe.
- Current remote GPU host is cvm-para-ubuntu-20261020195904, RTX4090. Whole ext4 filesystem on /dev/vdb was online-grown to the already provisioned 50GiB after read-only checks; exact command and before/after capacity are in work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/remote_logs/p801_host_resize_and_launch_20261103.txt. No data files were deleted or moved; p601 result SHA stayed unchanged.
- p801 nested run02 is active: orchestrator PID46988, node1 completed and hash-verified, node2 active. Run uses p601 nested reuse, 64x128 pupil, GL3, 9um pixels, and preserves a 2GB+10MB per-node disk gate. Remote output/log paths are recorded in the reproduction note.
- Full-band coverage, calibrated per-branch W90, ROI closure, pupil/subpixel convergence, and full-band worst FWHM remain unverified. Continue current run; do not treat this checkpoint as acceptance.

## 2026-11-03 - p801 run02 recovery and run03

- Run02 completed p801 node1 at 33.8s and verified its NPZ against checkpoint; node2 failed in FWHM profile summary before writing node2. Cause was a checkpoint loop variable x shadowing global profile-axis x; traceback is retained in run02 log. No propagation formula was changed.
- New v8 runner renames the profile axis and checkpoint record variable. It accepts the prior v7 checkpoint only with identical non-runner input hashes and verifies all stored NPZ hashes; node1 map was reused in 0.6s, SHA unchanged. v8 SHA and wrapper v3 SHA are indexed above.
- Run03 active: PID48453, node2 PID48480, checkpoint 1/37 at launch, log path under persistent remote logs, free disk 32,575,062,016B. Continue until 37/37 with the 2GB+10MB per-node gate.
- Full-band and scientific acceptance remain pending; no result from this edge anchor substitutes for adaptive all-band calibration and convergence.


### 2026-11-03 — 1 nm scan finalization and adaptive-plan audit
- PID14588 reached 8,421/8,421 at f5@600nm/m38 and finalized normally. Checkpoint `stage=complete`; bound rows/coverage/summary hashes: `410B3C0D1603458F5ACD91D3274DD2CA8F7B161BF1DCDDF68F41AB339A12F557`, `7E9BCDF5BE1064C6D60A16903D479D01A8DFC9E655D2742E549651A012B5E8F8`, `5F02E8899FC7F56FE55C65BA4AE944CBE6808FC582406CA323B073FFF060CC06`.
- Audit v1 failed only in final Counter aggregation after parsing; stdout/stderr retained at `.../v57_1nm_final_adaptive_selection_audit_v1/`. v2 corrected and completed: exact keys 8,421, 2,005 coverage pairs, no raw union mismatches. Result `.../v57_1nm_final_adaptive_selection_audit_v2/result.json` SHA `7DA211FB503903F2893DFD84925A2A15551852C77CB510E14BC0547480BCC494`; adaptive plan SHA `A4705675C353043167EDF383E24A4D654B4A01E494D027DFB57FDDD572ED3809`.
- Finite assigned-order geometric union is complete on sampled rays, but individual orders show outside-array/aperture-clipped rays; no physical efficiency, continuous λ/NA, solids or optical resolution inference. Next: provide candidate pool to GPU agent for staged p601/p801; first five lowest-margin points and both band endpoints, then handoff-side candidates. Continue broader full-core/PSF extraction validation.

### 2026-11-03 — p801 full completion; p1001 active
- p801 f5/200nm/m110 NR64×128, GL3, 9um pixels completed 37/37. Remote result SHA `664272BD2852D3AB5CA408C95EAA4AAE28F500F86A12242E832D9C10DA6BA7C8`; checkpoint SHA `6B26529496432204E6C948E5BC8B4B3AC2A5378A22356C2B703841895C8AB81F`; node NPZ files were checked against checkpoint metadata.
- Nested ROI audit v2: p401/p601/p801 W90=3268.902/4898.993/6528.949um. Fixed pilot width=4898.993um; active detector fixed-profile FWHM=0.126504/0.185682/0.247423nm. p601→p801 outer ring is 43.70% of larger ROI local virtual energy; common active crop mismatch count 0. These shifts show no ROI closure; no tail bound or branch-frozen width.
- p1001 continuation started under wrapper PID60649, first node PID60650, log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1001_f5_200_m110_nr64_np128_20261103_run01.log`; at last checkpoint node1/37 verified, node2 active, 32,375,230,464B free. No output overwrite; p801 retained.
- Overall independent full-band acceptance remains pending: cross-band calibration/holdout, coverage/branch transitions, ROI and pupil/subpixel convergence, and worst-case FWHM uncertainty are not yet established.

### 2026-11-03 — P1001 ROI complete; P1201 active
- p1001 completed 37/37, all node NPZ hashes checked against checkpoint. Result SHA `6C7978DEF9AA374645CBF52FAB8692E0DA98ACE13E09A0F59B3AF9B7D4F36A21`; checkpoint SHA `1746378F7BD29BC9992F893812AC7051DC3A5169CE80CF200927CAEDD03E1F8F`.
- Four nested levels p401/p601/p801/p1001 show W90 3268.902/4898.993/6528.949/8159.376um; fixed pilot window 4898.993um produces active-map FWHM 0.126504/0.185682/0.247423/0.309227nm. Outer ring shares 55.48/43.70/35.97%; nested common active crop mismatches 0. This is evidence of continuing ROI dependence, not a converged FWHM.
- p1201 nested run is active: wrapper PID73510, first runner PID73513, node1 started, initial free space 32,102,006,784B; check log and checkpoint before any continuation.


### 2026-11-04 — p1201 complete, p1601 running
- p1201 completed 37/37 on RTX4090 with per-node checkpoint/NPZ verification; result SHA `229829F07798C5718298D386F4C88CCB3A77C4D86183A8A6159CC8D45693FA19`, checkpoint SHA `80FAEA46C37F12470BC3A8158883924F60652CB18C677246F7B4B32AE305121B`, weighted virtual-map SHA `ECD6D0E081D8238D4E8B0D3178646A9710F4F667601D53C186CE3C5A44833335`; final node 37 NPZ SHA `1A99A7F2BDA6FF8AB8B0E6CE896E588AC725203BC3A02005570929D8D1E432F4`.
- Five-level fixed-aperture nested audit verified all 37 node hashes at all levels, p801→p1001→p1201 checkpoint bindings, and exact common active-map crops. Output SHA `AAF70B46CFC501D63760F39E36D179EED01460D796440A582335E47786F1A4A8`. W90 values p401/p601/p801/p1001/p1201=3.269/4.899/6.529/8.159/9.789mm. Fixed pilot width 4.899mm yielded active-map FWHM 0.126504/0.185682/0.247423/0.309227/0.372006nm. The fixed aperture intersects the virtual and active ROI edge at every level; p1001→p1201 outer ring is 30.53% of larger ROI energy. No ROI closure.
- p1601 was launched from the verified p1201 parent; runner SHA `F8F52FDF84D6E3C50834E7AD16AB06436BE40E93B7EFA80F824DF2C28B350442`, guarded wrapper SHA `1DB90252F49AB759A9EF26009DF38A5C6FB9EF7300125DC7E39059CFE802EFAC`. Remote wrapper PID91089, log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1601_f5_200_m110_nr64_np128_20261104_run01.log`; node1/37 verified in 125.7s, NPZ SHA `CDC307BAF88ACCD342D04306EF789D9A8EDD95C2B37660D76EDF5EC6A51BF728`, size 19,307,487B. At 16:50:54 UTC node3/37 verified, node4 started, free data disk 31.576GB, RTX4090 1.158GiB used/100% utilization. Estimate ~72 min remaining based on first three nodes, subject to change.
- Overall task remains active: p1601/p2001 single-anchor ROI diagnostics only; full branch `W_branch=max_i W90_i` calibration, independent dispersion-map holdout, all-band adaptive full-core response, sampling/ROI convergence and worst-FWHM error bound remain outstanding.

### 2026-11-04 01:22 +08 — p1601 17/37 reverified; SSH path recovered
- A direct SSH attempt from the GPU subagent timed out. Read-only `Test-NetConnection` to port 22 succeeded locally, and the configured `GPU-cloud4090` alias reconnected to the same host and key identity; host, wrapper PID 91089, log and active node were verified, so no restart was performed.
- Node 17/37 completed: result SHA256 `7FDC2D467F49D80BFC82EDC433174BAB9654C0B1D8122ED8763FD3EBC30EA6D7`, NPZ SHA256 `86090BE609A7F521249C3E51408D87158F53192B524B0ABBD9CD571BEA1A1816`; node18 PID106427 active at the last poll. `/dev/vdb` total/free: 52,655,996,928 / 31,306,506,240 bytes; RTX4090 100% utilization.
- Six-level audit v5 script/reproduction/module hashes were checked locally; audit requires complete result/checkpoint/maps and all 37 node NPZs for p401/p601/p801/p1001/p1201/p1601. p1601 raw maps/NPZs have not yet been archived locally. Continue same wrapper to 37/37, then audit ROI and continue full-band validation. This is not an acceptance result.

### 2026-11-04 01:24 +08 — p1601 checkpoint 18/37
- Reconnected through the configured host alias and independently verified wrapper PID91089; direct SSH timeout did not mean the host or process had stopped. Node18 result SHA `1E93283C050CB1AAAA455EE45753B51855CAB14AA503C6F31014C0A6899ACDFC`, NPZ SHA `4AF74C623BD9887392ADA613AB342C00D72F4DBA741725C7C14C70327E3F98BB`, checkpoint 18/37; node19 PID108166 active, log clean.
- Disk `/dev/vdb`: 52,655,996,928 bytes total, 31,287,201,792 bytes free. RTX4090 at 100%, 1,158 MiB. v5 audit dependencies staged separately with exact SHA; audit pending 37/37. Continue same run; no full-band acceptance yet.


### 2026-11-04 01:25 +08 — remote audit dependency staging verified
- The isolated transfer directory is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/`. Independent remote `sha256sum` matched the local v5 audit script (`E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654`), analysis module (`FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`) and operator manifest (`4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`). Original result data was not modified.
- Remote log independently shows node18 verified 18/37 and node19 started at 17:24:07 UTC; continue the same wrapper. Audit is not runnable until p1601 reaches 37/37.

### 2026-11-04 01:27 +08 — p1601 checkpoint 19/37
- Node19 verified after 128.3s, NPZ SHA `A13FC475F066950512835298A54C7C9678DBCE482E3D36EF74682D33921AF9A2`, result SHA `A4A054B4AF265EAEBA542FEC5C960EF81EA27D3A258C50E8FA377050DA037A18`; node20 PID109023 active under wrapper PID91089. Disk available 31,267,893,248B; RTX4090 100%/1,158MiB. Continue same process, no acceptance yet.

### 2026-11-04 01:29 +08 — p1601 checkpoint 20/37
- Node20 result SHA `BF6A39435B1B462CBBA913CFDBD3800CF1555E0781AB8B2A320A13AAB969A45A`, NPZ SHA `957F923848B0FEF0C48152BD575FAF4A8F337C0AAC85562AD1527716D19E9BA4`, wrapper-confirmed 20/37. Node21 PID109793 active; data disk available 31,248,592,896B; RTX4090 100%/1,158MiB. This remains the single-anchor diagnostic.

### 2026-11-04 01:32 +08 — p1601 checkpoint 21/37
- Node21 result SHA `5BEB8C73929FEBE06A6F52EB8D4EA46F616CB5C1632044999FF5AF2ACA40D796`, NPZ SHA `951FDD5AABEA76424204765DA6AA540D80F8B2892DA0121575B66632A24636FF`; checkpoint verified 21/37, node22 started. Same wrapper PID91089 survived transient SSH timeout; data disk available 31,229,292,544B.


## 2026-11-04 02:05 +08 — all 375 branch chief-ray mapping refinement
- Reused the existing 1nm geometry scan (source JSONL SHA `410B3C0D1603458F5ACD91D3274DD2CA8F7B161BF1DCDDF68F41AB339A12F557`); streamed 1.18GB once, no geometry scan rerun. Operator manifest SHA `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`; all 375 branches and 1478 handoff-side calibration rows represented.
- Level1 all 375: 0.5nm calibration / 0.25nm independent heldout, max sampled mapping residual 3.19447e-4nm; level2 all 375: 0.25nm / 0.125nm, max 5.47444e-5nm, p95 5.05766e-5nm; level3 62 high-risk: 0.125nm / 0.0625nm, max 6.05334e-6nm. Zero invalid branches or failed trace points. These are empirical heldout sampled maxima, not continuous error bounds and not resolution/fullband acceptance.
- Existing 1nm scan accepted-ray minimum edge margin over branch ranges was 0.0002399px; 24 branches are below 0.05px. Signal/PSF margin still requires response-level verification.
- Reproduction note: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_all_branch_geometry_mapping_v1.md` SHA256 `A4A3C5D22BAE4FD09E4A6964DF256E561826BEEAD85E047B8D88B3BE6C718C28`; execution log `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1/audit_execution_log.md` SHA256 `1A8B4A62BA8D6E197005A60AD566F8098C0ED9D622F8D6DD775D6B64DB16AFAB`. Geometry audit code and summaries indexed. Full-core response calibration/holdout and worst FWHM remain pending.
- GPU p1601 remains the same remote job, not restarted. Read-only check at UTC 18:04:48: host identity matched, wrapper PID91089, node36 PID122353 running after node35 verified 35/37; `/dev/vdb` total 52,655,996,928B, 30,959,030,272B free; RTX4090 100%/1158MiB. Log tail clean; same isolated task continues.



### 2026-11-04 — p1601 v5 audit and p2001 nested continuation
- Read-only audit preflight on host cvm-para-ubuntu-20261020195904: /dev/vdb 52,655,996,928 B total, 30,919,909,376 B free before audit; RTX4090 available. p1601 checkpoint SHA A5CFDF5D8B8FB11E27B8E43D4653964A4730015CD1D79044CDE4DA75003AE14B, result SHA 428BD5F97C33533C48A4DE5871EEC17BA803DAA08ABEBCE39237DF5B14DFB6AB, COMPLETE_37_37.
- Audit v5 output SHA F25EA36B3ABBA916F1E88A84A35DA7BE73FECF43972A0D9922A685625792B00E: all six ROI levels p401/p601/p801/p1001/p1201/p1601 had 37/37 node records and matching node NPZ hashes; nested parent checkpoint chain verified; common cropped virtual and active pixel maps had zero exact mismatches. Shared settings verified: f5/200nm/m110, 37 equal-area source nodes, NR64xNphi128, fit grid32x64, GL3x3, 9um pixels/81um2, identical source table/wavefront/ZMX/operator hashes, identical center/tangent/normal/local dispersion. W90 local-ROI values were 3268.902, 4898.993, 6528.949, 8159.376, 9789.190, 13049.333um; successive new-ring shares were 55.48%, 43.70%, 35.97%, 30.53%, 43.73%. Fixed pilot-width FWHM increased 0.126504 to 0.495430nm. At p1601, 68.79% of virtual map energy was outside the active array. Audit status PILOT_NOT_ACCEPTANCE; no finite-ROI tail bound, no convergence, no PASS.
- p2001 v12 runner/wrapper/repro hashes: 00A38AF861E6D07FE6BD2E2A4C8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB, 18C0856EAD44A5318C4BA7C590D5D3FB4E9C137D556F725D1C5D48B0E5180A3F, 1CB1632089794E17AD748994987AC177D6B5542146D693FDEA1811BE0748FC91. Started 2026-11-03T18:14:21Z with wrapper PID128359; node1 completed in 161.0s, node NPZ SHA C5B8902B016DC595F46A835B3B39FFF60581217D234F0CD48394BDCB06D499C9, checkpoint SHA ED66A0268FE585F44382AECF07DE6D77A3083AE5DCCA17F0DE2C2A953EE1AFC3, result SHA 5515712A0801B998A03997DF4779F3C9A6E36E04759349D9806F245C8E1476FC. At 18:17:19Z node2 PID129564 active; free space 30,825,820,160B. Shell redirection created remote log at project root filename space-2, preserved.
- Audit remains one-anchor ROI diagnostic only. Full branch fixed-width calibration, 200–600nm response coverage, subpixel/pupil convergence, and worst-FWHM error bound remain unverified.


### 2026-11-04 02:29 +08 — p2001 node5 verified
- Same remote wrapper PID 128359 remains active; node5 completed and was hash-verified, node6 PID 134028 started. Node5 elapsed 161.9s; NPZ SHA256 `D4D16FC7D548D0E551D78881C5D9C4367F0F916842B701D19D76E19AF54B3039`; result SHA256 `D094CF8D5620678FACA71735DB4B7CF12340CE2DE37AB65945BC792B72566C01`; checkpoint SHA256 `B71CD078CA24AD8CD932EACE2888188E749C1B02308D187094B7FF6952815990`.
- `/mnt/stack_simu_data` free bytes `30,705,491,968`; RTX4090 reported 100% / 1246 MiB. Active wrapper log is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2` (literal space before `2`); log tail verified node5 and node6. No restart/resubmission.
- Local run manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json`, SHA256 `d9e327d7349dff75be27d067528d545634b2adce5ee04307208d4c335d7a2132`. This remains a single-anchor ROI diagnostic, not acceptance.


### 2026-11-04 02:44 +08 — p2001 node10 verified
- Same wrapper PID 128359 active; node10 verified, node11 PID 139599 started. Node10 elapsed 166.3s; NPZ SHA256 `DAA0E5BDE27EA5680859A98D3434B4A619D3075F970AE3778EAE020E9A7E780E`; result SHA256 `A3546843B878B1437A4EAB982B4EAEB3D2E3732A0A020C430FAC183B75F42053`; checkpoint SHA256 `A02D5EF45B95762E707C07FA0CCE29A6851E4BDAA77173A894380348DEA11F5B`.
- Free disk `30,554,914,816B`; RTX4090 at 100% / 1246 MiB. Active log remains the literal path `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. Single-anchor ROI diagnostic only; no ROI-tail error bound or fullband acceptance.
- Live manifest path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json`, SHA256 `15e18ff9a17f8e1802bab5a2625f90d711db0b77661ce48c1709955d1a823020`.


### 2026-11-04 02:58 +08 — p2001 node15 verified
- Same wrapper PID 128359 active; node15 verified and node16 PID 145643 started. Node15 elapsed 167.7s; NPZ SHA256 `BD20C3AA816EEB9FBEFE3BF3598F954A3422DBE4D2E05AC18BB253415864AD5C`; result SHA256 `3255D34C353AE423DCB56B784EBAA97911895D8EF72AC899A05D8CDD365E2735`; checkpoint SHA256 `43729CED9FB02B4A61FE77A2BE967EE6663206410A4344F9E4956B6B9A6EC903`.
- Free disk `30,404,263,936B`; RTX4090 at 30% / 1246 MiB. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is still a single-anchor ROI diagnostic without an ROI-tail bound or fullband acceptance.
- Local manifest SHA256 `5bffd4d46f2455b9152165345692e50bf1bc659b034bad9be96af857452f9d09`.


### 2026-11-04 03:12 +08 — p2001 node20 verified
- Same wrapper PID 128359 active; node20 verified, node21 PID 151295 started. Node20 elapsed 168.9s; NPZ SHA256 `4C9CE30F23D34BA2BD4C69CEFAC7908EE3E5B7EB0E0500DA6E951DCD9203E4F4`; result SHA256 `3AE227C90254F4218D61292D51A8A6AD4A66D24F1067E04F76E2618EC80F1EAE`; checkpoint SHA256 `EF65AD1BD4804492865E96C90BA112E21AA4C027167B1F6A9868D436A058BA0A`.
- Free disk `30,253,563,904B`; RTX4090 at 100% / 1246 MiB. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. Still one-anchor ROI diagnostic, not acceptance.
- Manifest SHA256 `651a11b47f39b9ebb688c18dbeecbf18239942a929306665e526a914fbf5a113`.


### 2026-11-04 03:28 +08 — p2001 node25 verified
- Same wrapper PID 128359 active; node25 verified and node26 PID 157316 running. Node25 elapsed 170.5s; NPZ SHA256 `B49AEC0CC4E5798C9DCB11256BCD42753F55A29D02C44EF8392B1F5FA48F0940`; result SHA256 `8F8B0833CD50B81CB44A752B078E85E731AE7607BD50DCA74900A62B9496FFC8`; checkpoint SHA256 `48FCF8CB0F9F32E23D018C9231A41C62A5AB2A3B8D011A3816A2416B46462E51`.
- Free disk `30,102,843,392B`; RTX4090 at 100% / 1246 MiB. Active log path is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`; no rename or cleanup. Single-anchor ROI diagnostic only.
- Manifest SHA256 `a024b8222dde730f933cd54d2c3d0eb2bf13abdb29c4fc3b15e1503a3eb59a26`.


### 2026-11-04 03:42 +08 — p2001 node30 verified
- Wrapper PID 128359 remains active; node30 verified, node31 PID 162766 started. Node30 elapsed 171.3s; NPZ SHA256 `C62111486060585A3772EBA3285357C4E9018A7D7BE1B6DF20003CED253ACFCA`; result SHA256 `C8E55BACE8129064C42EF72A19BFC99529E6EBEBF69A9FE5EBB85A007DCDFFA4`; checkpoint SHA256 `8C8B145F690FD0625411920E7FD7AD7ECB1AB152465DA3C34CEE35CC25120C79`.
- Free disk `29,952,110,592B`; RTX4090 briefly 0% at node transition. Active log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is a one-anchor ROI diagnostic, not fullband acceptance.
- Manifest SHA256 `d0530f3a2e2569c6a1cc7ab52e773146160e79195965c2b5bc2a27ae6ac7e556`.


### 2026-11-04 03:57 +08 — p2001 node35 verified
- Same wrapper PID 128359 active; node35 verified, node36 PID 168709 running. Node35 elapsed 172.2s; NPZ SHA256 `785A576B0BFBAE95E651FB23712A5F7462FB2AD8A6F63D5FF9BDF5CBD2FAA5FE`; result SHA256 `0FF7D8F50F2EE705786CDB5AF5CC543224A213272315573087D42918B01A98BB`; checkpoint SHA256 `3F8250C32A4C85D8D280B3981602E85212E0F0D791C143B58F1BCB0C65A81EB8`.
- Free disk `29,801,361,408B`; RTX4090 at 100% / 1246 MiB. Active wrapper log remains `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`. This is a single-anchor ROI diagnostic without fullband acceptance or ROI-tail error bound.
- Manifest SHA256 `8932ce74117265ab57901de49408ddaac7a2f9a3e7fc9db769032039dc1c0977`.


### 2026-11-04 04:10 +08 — completed p2001 nested ROI audit
- Verified remote p2001 result/checkpoint hashes and copied compact result/checkpoint plus audit JSON locally; local and remote hashes match. All 37 node NPZ hashes passed; p1601→p2001 parent checkpoint link and all seven level identities passed.
- Audit result SHA256 `EAF0EE1495345936243DAECA477F819E0E2D8688062C7BD711846C8F675AD68A`. Common nested pixel crops have zero mismatches. Outer ring adds 35.9809% of p2001 local-ROI power; active-array clipping is 70.3027% relative to virtual local ROI. W90 is 16,308.591µm at p2001, ~90.56% of ROI width; pilot fixed-aperture profile FWHM increases to 0.619099nm. The ROI is not closed and no outside-tail error bound is available.
- GPU idle; `/mnt/stack_simu_data` free 29,739,417,600 bytes. p2401 estimated 1.7GB output and ~2.5h, to proceed under current explicit authorization after preflight. No full-band PASS/FAIL.


### 2026-11-04 04:18 +08 — p2401 launch and targeted SHA correction
- p2001 audit v6 complete, all seven ROI levels hash/crop checked; p2401 outer ring is warranted (p1601→p2001 still added 35.98% of larger ROI power).
- v13 initial attempt rejected parent identity before propagation due a malformed expected runner hash; preserved run01 log and empty unique output. v14 fixes only that hash and writes to a new closure_v11 directory.
- Preflight: p2001 checkpoint plus 37/37 parent NPZ hash audit passed; closure_v11 and run02 log absent; remote script/wrapper SHA and py_compile matched; host identity valid, data disk 52,655,996,928B total / 29,739,307,008B free, GPU idle. Corrected run started: wrapper PID177030, node runner PID177031; log run02. First poll showed GPU 100% / 1,334MiB; node1 underway; no checkpoint yet.


### 2026-11-04 04:28 +08 — p2401 node3 checkpoint
- Wrapper 177030 has verified node3/37; node3 elapsed 197.5s, NPZ SHA256 `63272D381272DCAC95381CACE4211429A2D5BA5C2BE85B673783DC0D4936649D`, result SHA256 `55F318C4C4F2D57A1E0E3903EC12B9F6FBA54E6C85ECC2E1D00E944C0C6A628C`. Node4 runner PID182835 active. Free disk 29,518,147,584B, GPU 100%/1334MiB; no errors.


### 2026-11-04 04:35 +08 — p2401 node5 checkpoint
- p2401 wrapper177030 verified 5/37 nodes. Node5 elapsed 198.1s; NPZ SHA256 `3B06573F1316CED0D3003E48A4932710043EC331CE5024ED453F0B48D46A0B0E`; result SHA256 `DEDBCF621F66853104C82EC4C8E63F2776335B5C63227A68563405117F5016A9`. Node6 PID185819 active; free disk 29,431,468,032B; GPU100%/1334MiB; no errors.


### 2026-11-04 04:38 +08 — p2401 node6 checkpoint
- p2401 wrapper177030 verified node6/37; elapsed 197.9s, NPZ SHA256 `C0B2EB477F7CADA3993CD7C4039BB37F220A291A9CBF4C3CBE41CDFA04B56EDC`, result SHA256 `80F129FCD98F3A2C62B2893B829D663A8685401A89E6A44D8060DE804548AFF2`. Node7 PID186953 active; disk free 29,388,115,968B; GPU100%/1334MiB.


### 2026-11-04 04:53 +08 — p2401 node10 checkpoint
- Wrapper177030 verified 10/37. Node10 elapsed199.4s; NPZ SHA256 `78A90D37384AC14ECEDEE8D22A19C5A938226C0577C1DA344ED43DC14640E8FD`, result SHA256 `CFC8FC5F34463B13D85B2452E8658D9A5D8BB78AC8D61C0647D9600EC7370B1E`; node11 PID192728 active, free disk29,214,711,808B, GPU100%/1334MiB.

### 2026-11-04 06:37 +08 — p2401 complete and nested ROI v7 audit
- p2401 corrected v14 wrapper completed nodes 1–37, with `COMPLETE_37_37` in `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log`. Result/checkpoint/node37 SHA256s: `E576DCF8862FFBBD4E17A37732027A1C87A115CB6E97A8A0DCE5D1724EEC973E`, `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`, `B9FCFBE1390990404083F6D9E7BEFFBDA916EE92D614E790536294D2A7CEAC29`. p2401 output status remains diagnostic/not acceptance.
- Eight-level p401–p2401 audit v7 verified 37 node hashes at every level, all parent-checkpoint links, and exact adjacent shared crops (0 pixel mismatches). Audit script SHA256 `8402468723490D5C0C06C3ADFD63118FA32F9B71493810EC28DB5CDD4FC4282B`; output SHA256 `BB58BB9FB54E492D13FB3FC1AE4936593FB9A9E55847914F528C3038899EC8A9`; reproduction note is next to code.
- ROI is still not closed: p2001→p2401 ring share 30.5411%; W90 16,308.591→19,567.565µm; fixed pilot profile FWHM 0.619099→0.742166nm. At p2401 W90 diameter uses ~90.55% of 21.609mm ROI; ROI perimeter fraction 0.1666% is not a tail error bound. Active sensor loses 71.3476% of virtual ROI energy. No fullband acceptance claim.
- Completion resources: `/dev/vdb` total 52,655,996,928B, free 28,043,190,272B; GPU idle. Raw p2401 node maps remain remote; only 875,716-byte audit JSON was copied locally.

### 2026-11-04 06:43 +08 — p3201 nested outer-ring run started
- p2401 audit v7 found continued ROI growth; p3201 authorized and launched from verified parent. Parent p2401 checkpoint hash `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`, all 37 parent NPZ hashes match.
- v15 runner SHA256 `817659F9518E78F2225E4AA6CC18DA5A078868B99DD395E1946A337CCE4809DC`; guarded wrapper SHA256 `BFCA4153E0909142CA7D39C681C9061D55654524B5FB9A12003480ABE695F384`; local/remote hashes match, py_compile passed. Output is isolated at `.../same_anchor_fullcore_roi_closure_v12/f5_200nm_m110_nr64_np128_p3201_s3_gpu/`. Unique output preflight passed.
- Wrapper PID230349, node1 PID230350; log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p3201_f5_200_m110_nr64_np128_20261104_run01.log`. Start line records min-free 2,000,000,000B and per-node reserve 25,000,000B. At first poll node1 active, RTX4090 100% / 2082MiB; disk free 28,042,219,520B. Estimated ~4h; output ~3.02GB.
- This is ROI diagnostic only, one f5/200nm/m110 anchor; no full-band coverage/resolution determination.
- p3201 first response verified UTC22:51:56: node1 elapsed 492.9s; NPZ SHA256 `F35EE999FD9ADBBAAE043B69729392461FDA5E88A7AD9FBAA80CA0AAF263E790`; result SHA256 `FE9C7C25681A8A4831166B889A7C7929192F7BD5E8FE2E954A9ADAF4FC38CCA1`; node2 active. Actual projected runtime now ~5.1h based on node1; disk free 27,804,729,344B, GPU 100%/2082MiB.
- p3201 node4 checkpoint UTC23:17:59, 4/37 verified. Node4 NPZ/result/checkpoint SHA256s: `2523F8663A999B6D384B9A8730421B24389E0309BBEC967233454E18FC44B261`, `2879151D116F4E58E5DEEE25C4CD1B7E008EFBA065FE4D19CD9FD78629B26EF5`, `402BB748D87AEDE964E9C0CBFAAC898CE22234F1E33C39D07C6D34F2B3052018`. Node5 PID242603 active; disk free27,573,915,648B. Actual ~494s/node; full estimate ~5.1h.
- p3201 node5 checkpoint UTC23:26:42, 5/37 verified. Node5 NPZ/result/checkpoint SHA256s `132F8D71D8E908CAB27E2D843D67D4FAE7B540591252D94141570AC715CDD854`, `1B77EC534089FC75A74D69FB122977FD02DC093B77EFE4FD495786C24987B549`, `D1285D1F98CE2C93BA60612A0DE9ACBA1D78FCB2B06DF3AA168C35D0B239C011`. Node6 PID245732 active; disk free27,496,894,464B. Five nodes average 494.4s/node; remaining ETA ~4.4h.


- p3201 checkpoint UTC23:35:25, 6/37 verified. Node6 elapsed 496.2s; NPZ SHA256 `12B2D9396E808061CB26401581E4C5A1AC222EDDC7353CB34891FEE4E9391845`, result SHA256 `98DFE59217816702B37CF3909BB410FB1B0E90F51BFC5F8E78F73345900AE65A`; cumulative checkpoint SHA256 at 6/37 `EB3983F51FDBC0198FC7D2489101E417FC10AE9EF444EE9B95516FC4B83BBC23`. Node7 PID249333 was active at UTC23:37:56, elapsed 152s; wrapper PID230349 alive. Mean worker time ~494.7s/node; remaining 31 nodes estimated ~4.35h. `/dev/vdb` free 27,419,856,896B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC23:44:08, 7/37 verified. Node7 elapsed 496.3s; NPZ SHA256 `2F88A16957E60A6DD597438CE0BBE406425289C8FEE428D9B08903BEB33846E8`, result SHA256 `ECB81BC4DDCE7A559178A8A999F95CFDFD99093F19AED8775348F25EFB299CB3`, cumulative checkpoint SHA256 `8E5707256AE30554481E0EE10FC39512FE58424C24B0F4D168D1A4C397A9F2F7`. Node8 PID252195 had just started at UTC23:44:12; wrapper PID230349 alive. Seven-node mean worker time ~495.0s/node; remaining 30 nodes estimate ~4.21h. `/dev/vdb` free 27,342,827,520B. GPU was 0%/0MiB at the node8 initialization poll; recheck after startup.

- p3201 checkpoint UTC23:52:52, 8/37 verified. Node8 elapsed 496.7s; NPZ SHA256 `7B14AEB6AE4F23FCC26E527F12F25BBA521CD2AB87038C9F2F79335537C4B9CA`, result SHA256 `04AC40F23CF232A0A147CDF02965810C87A0EA6E9C016431A5C4206C62ACE009`, cumulative checkpoint SHA256 `5561AEC7248563E38D0E2DC119EBC38CD593D638C0F6569645832E556062088B`. Node9 PID255567 active at the next poll; wrapper PID230349 alive. Eight-node mean worker time ~495.2s/node; remaining 29 nodes estimate ~4.07h. `/dev/vdb` free 27,265,785,856B; RTX4090 100% / 2082MiB after node9 startup.

- p3201 checkpoint UTC00:01:36, 9/37 verified. Node9 elapsed 496.8s; NPZ SHA256 `8F688F3A77B49469B3634F09757B28374B381ADBFD7B81345C05420AF8D2C393`, result SHA256 `594B63BFBD4ED27D5FBB11338766BC456EEFC26A6661B8CC00029072E3B52CE1`, cumulative checkpoint SHA256 `BC813F3DCB7293C30347298BF202233A5182C00C805ED11F4843609E1BD903D6`. Node10 PID258769 active at UTC00:02:18, elapsed 42s; wrapper PID230349 alive. Nine-node mean worker time ~495.1s/node; remaining 28 nodes estimate ~3.93h. `/dev/vdb` free 27,188,752,384B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:10:21, 10/37 verified. Node10 elapsed 498.2s; NPZ SHA256 `0D3C458857E805A9C8F52EAA2C13BEA16DC1F8233E12879A00C781C03C249469`, result SHA256 `FFC71A71420C2BDD65EDA32545DB2571DF41E1DF4512F0D6678FC52FCE03F7CB`, cumulative checkpoint SHA256 `627B99E15FE995085F79BC27D770BFFACC00E2196A6F27AA30D71A6BF6157E98`. Node11 PID262111 active at UTC00:11:11, elapsed 50s; wrapper PID230349 alive. Ten-node mean worker time ~495.4s/node; remaining 26 nodes estimate ~3.67h. `/dev/vdb` free 27,111,702,528B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:19:07, 11/37 verified. Node11 elapsed 498.5s; NPZ SHA256 `67693B2B7BD805E514545D69CAAD684B919CFF7D26644FDDBA37A372A5F481BE`, result SHA256 `8F32B3244E33FA125DD41C60D6BF043DCDC69D91C7B9ED509851777C2022CCA2`, cumulative checkpoint SHA256 `FC19B9A44629BA77CD4D11A339DFF0CC15E64886DD2372A5D6B3DA74E0C4E80E`. Node12 PID265503 had just started; wrapper PID230349 alive. Eleven-node mean worker time ~495.7s/node; remaining 26 nodes estimate ~3.67h. `/dev/vdb` free 27,034,636,288B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:27:54, 12/37 verified. Node12 worker elapsed 499.6s; NPZ SHA256 `73ACFE96858213490A8A1D02A1F3DD3302020A23FEF3B01FA0739CE18D354D05`, result SHA256 `732B166A5EDBC59DBB8A5A3CBA09A9567EEF9EEC07385DFB9D7262EF4DC7615C`, cumulative checkpoint SHA256 `273DED1BE30C07D92ACEE153FAA00E25E1934A3311491EE42CE8CF3B8F18D080`. Node13 PID268850 active at UTC00:28:55, elapsed 61s; wrapper PID230349 alive. Twelve-node mean worker time ~496.1s/node; remaining 25 nodes estimate ~3.52h. `/dev/vdb` free 26,957,574,144B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:36:43, 13/37 verified. Node13 elapsed 501.2s; NPZ SHA256 `EA8A776F4C299E742C7357127CDBF6ED428B8C69B33BE524296F8F370694EE27`, result SHA256 `AAFEAD1C228610A53B7ABAC9543C41AC0EA03BDB6947A2257CD50DE2BA9CADF5`, cumulative checkpoint SHA256 `562CA1FBB0230242344E2F32E5E3AA3277357A4F7A8EBF740F66C51C4084071D`. Node14 PID272257 active immediately after node13; wrapper PID230349 alive. Thirteen-node mean worker time ~496.5s/node; remaining 24 nodes estimate ~3.37h. `/dev/vdb` free 26,880,495,616B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:45:31, 14/37 verified. Node14 worker elapsed 501.0s; NPZ SHA256 `082AF4B2FBEB6D8CF7B6710557E53DD0C6742E7F9240A4486074DADB2BECA10B`, result SHA256 `39007B0797F75E450B0BB9B3B44CFF451A0023F00CCF369FC2930CBB985A6EC2`, cumulative checkpoint SHA256 `68A053DD17E170EA7859BDFC9BE4AEC6BFB5B43B7E9DA1C85F620853DCE496DB`. Node15 PID275577 active at UTC00:46:20, elapsed 49s; wrapper PID230349 alive. Fourteen-node mean worker time ~496.8s/node; remaining 23 nodes estimate ~3.24h. `/dev/vdb` free 26,803,417,088B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:54:20, 15/37 verified. Node15 worker elapsed 500.9s; NPZ SHA256 `0E77DB126F5DDF3289FFCB98492AF27D3DDBB469D5E365C735E372D57D37B43A`, result SHA256 `2E2BC243D781A142421CFDC10B4827948E8699DA4AB23AF7EB4DE79942D1A121`, cumulative checkpoint SHA256 `F929F10C9015A309408EAAA33A1BC852812F992A4338BACF1397DA17E82C3C11`. Node16 PID278821 active at UTC00:55:17, elapsed 57s; wrapper PID230349 alive. Fifteen-node mean worker time ~497.0s/node; remaining 22 nodes estimate ~3.09h. `/dev/vdb` free 26,726,322,176B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:03:09, 16/37 verified. Node16 worker elapsed 501.6s; NPZ SHA256 `047FE5DC60B650DD36B3769635CF9F68CB0BAE0817839E670DCC879343834CC6`, result SHA256 `EAD861588C3401ECA1651C5A65D79ABD410D483C38F961839C509008CC6A3683`, cumulative checkpoint SHA256 `C308C9D0E2DBBCFB5F10F93FBF3BBBFC37B1FC7F1CC8B110C42E909FD2B4B8D7`. Node17 PID281749 active at UTC01:04:03, elapsed 54s; wrapper PID230349 alive. Sixteen-node mean worker time ~497.3s/node; remaining 21 nodes estimate ~2.96h. `/dev/vdb` free 26,649,239,552B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:11:58, 17/37 verified. Node17 worker elapsed 501.9s; NPZ SHA256 `8B0669D6C386027A7B64B71E1CCC85410928D2E5364A78433A352BCB238D40D9`, result SHA256 `76A5C46E3913BB16C0C0090E63A6CACD43AAD03060EF77D4C51DA39F18534AD5`, cumulative checkpoint SHA256 `8795FF2640106F4EF2C4BF32755D5D9F31414B2360731350A3FA2AB7B531A6F0`. Node18 PID284947 active at UTC01:13:08, elapsed 70s; wrapper PID230349 alive. Seventeen-node mean worker time ~497.6s/node; remaining 20 nodes estimate ~2.81h. `/dev/vdb` free 26,572,140,544B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:20:49, 18/37 verified. Node18 worker elapsed 502.9s; NPZ SHA256 `67D388BC2855C59D7CA6F310EFEC7E1B727264115131C0AFB41BBAEB7766C0FE`, result SHA256 `9159979A625AC657654190C3A0953E2A9205F814DAA68AA25EB785D832AD0EB9`, cumulative checkpoint SHA256 `B044F3EA8B6DAB5649F10B903C2BCF9C3364179BE74F90FD76FC437B83E21E8E`. Node19 PID288400 active at UTC01:21:33, elapsed 44s; wrapper PID230349 alive. Eighteen-node mean worker time ~497.9s/node; remaining 19 nodes estimate ~2.53h. `/dev/vdb` free 26,495,045,632B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:29:39, 19/37 verified. Node19 worker elapsed 502.9s; NPZ SHA256 `698FF3D916520BCD7E0C4DA528CAFE23BDE0876F1921524013687F4136665E90`, result SHA256 `37C3CD22E25A5BF16A7518D0B475E6DB4AFDD025B80932366919BF271EC72E17`, cumulative checkpoint SHA256 `C948318C6B6AA3B7FC37A9E17AC5D28FAEFAB8E2B1117852810842691A7E4D5D`. Node20 PID291740 active at UTC01:30:44, elapsed 65s; wrapper PID230349 alive. Nineteen-node mean worker time ~498.1s/node; remaining 18 nodes estimate ~2.39h. `/dev/vdb` free 26,417,950,720B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:38:31: node20/37 verified, worker elapsed 504.0s. NPZ SHA256 `F580D927ADCC542F1F42C479EFF99A7FD54A7869469DC627A6B926CE629508DA`, result SHA256 `EB74D4BD573C8CDBDF4C4CB801F402DC1C66F2F0DDE6C98CD31B2E103796615A`, cumulative checkpoint SHA256 `AC2C8951E20CAC1CC9F07ED0C00FCAB25C1ACBC93D653889FF4B1E62473CF8AA`. Node21 PID295039 was active about 40s after node20 completion; wrapper PID230349 remained alive. Twenty-node mean worker time ~498.4s/node; 17 nodes remain, projected ~2.36h. /dev/vdb free 26,340,851,712B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:47:23: node21/37 verified, worker elapsed 504.1s. NPZ SHA256 `E325A31E5F2493DEE243DABC80DC734710205BB3C2CED60F5E75AD5B6E3E287A`, result SHA256 `FD7EFE1CE8AAB6C51C0AEFB55ADC54FEE622F7D22DE9FF6327E97B9B7BBBE394`, cumulative checkpoint SHA256 `73B6398A1172FC9880807D5CFB4BE6F267E96E3206C1ECE73B7305FADACF9F35`. Node22 PID298366 was active ~41s after node21 completion; wrapper PID230349 remained alive. Twenty-one-node mean worker time ~498.7s/node; 16 nodes remain, projected ~2.22h. /dev/vdb free 26,263,744,512B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:56:16: node22/37 verified, worker elapsed 505.2s. NPZ SHA256 `3457569435F20DC4692DD1099F864961E48E390195407829F943520983CACE2D`, result SHA256 `D2548883381CBD5742436FF6554851E9412868D04B29238096E022929FA3686C`, cumulative checkpoint SHA256 `1C51A46550A7E4BBD389783E1514A17E32D5D081C82D34AB993675487F2C0CA1`. Node23 PID301959 was active ~9s after node22 completion; wrapper PID230349 remained alive. Twenty-two-node mean worker time ~499.0s/node; 15 nodes remain, projected ~2.08h. /dev/vdb free 26,186,641,408B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:05:10: node23/37 verified, worker elapsed 506.4s. NPZ SHA256 `C21AC4619257A57288E02653A330E4732726F788A39A0421AC26D4331A72701A`, result SHA256 `56FA25D661BC575DCCC267F34BB47509E75538A5D1A8A0025DDE0CE9F187D972`, cumulative checkpoint SHA256 `5EF62A1F5C239202D5982D4BA44AD72787A8AA112511D7DAD2C50EC970C0547C`. Node24 PID305434 was active ~16s after node23 completion; wrapper PID230349 remained alive. Twenty-three-node mean worker time ~499.3s/node; 14 nodes remain, projected ~1.94h. /dev/vdb free 26,109,530,112B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:14:06: node24/37 verified, worker elapsed 507.6s. NPZ SHA256 `E56DCCE79BF62C3362CD6C65DF5930B7B106FF2324ACA2F28FDC2E0529611CB2`, result SHA256 `90C937445A40D9483FAB0B69C5287E3F30F0E5F758228ED19DD35ECE43152358`, cumulative checkpoint SHA256 `51349E8760ED2336374AF31F7F1663855526BAAD04E2E2A747BEBCF57B96BA92`. Node25 PID308469 was active ~15s after node24 completion; wrapper PID230349 remained alive. Twenty-four-node mean worker time ~499.7s/node; 13 nodes remain, projected ~1.80h. /dev/vdb free 26,032,422,912B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:23:03: node25/37 verified, worker elapsed 508.7s. NPZ SHA256 `3F20DA051BA93D0FA857BC743C9CE2488E8FD3D43CB5DEF776ED6F482C49D917`, result SHA256 `1C9EE0C3A11BA3A5AF949B055F63888751A4431D33943D736CDF9FDF81FDD261`, cumulative checkpoint SHA256 `3AD6495F4DB69EEEB037DA9157EF970FBD36F7C84536DC3C8C4C1AF2730EFCAC`. Node26 PID312333 was active ~51s after node25 completion; wrapper PID230349 remained alive. Twenty-five-node mean worker time ~500.1s/node; 12 nodes remain, projected ~1.67h. /dev/vdb free 25,955,311,616B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:31:59: node26/37 verified, worker elapsed 508.7s. NPZ SHA256 `04ECF5449152AC5DD42BC2AA33F82A4C8547887F5D039E18F209C04FC4A22C59`, result SHA256 `8465EA4D9A25EE16E7677D7DBE8220EEC0B0506295701CB165E79179013911DE`, cumulative checkpoint SHA256 `2E6EEE6D7F1C023FE18A7A90805A3509589463B44CAF27EE97E55425491DA2F5`. Node27 PID316239 was active ~20s after node26 completion; wrapper PID230349 remained alive. Twenty-six-node mean worker time ~500.4s/node; 11 nodes remain, projected ~1.53h. /dev/vdb free 25,878,200,320B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:40:57: node27/37 verified, worker elapsed 509.2s. NPZ SHA256 `B981F4E0A3ECD264C5D45380DBF2AE4910C69C6158F9795F02360A5A2BDFC681`, result SHA256 `E13397BEBB138498EECAA77FA32C850661FA96BF3183718329E364AF980C6317`, cumulative checkpoint SHA256 `230E866C7565CF00D52B6DD1653C1B96FF2F4BE1A344FFE3B1D0EE374DC0CE2D`. Node28 PID320197 was active ~31s after node27 completion; wrapper PID230349 remained alive. Twenty-seven-node mean worker time ~500.7s/node; 10 nodes remain, projected ~1.39h. /dev/vdb free 25,801,084,928B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:49:53: node28/37 verified, worker elapsed 507.8s. NPZ SHA256 `7AE03DF91EAF7E2A6EAB3E3F97E5CA1D2B8F6AC1657D89BCE96ED3ACF9D80418`, result SHA256 `7E158BCEAE567A2D76B1829ACB1E40044D8BC1AA1F6465FD733D02CDCEE6348D`, cumulative checkpoint SHA256 `A4A6673E51372280EE99AE0E01682837B86EFCFCCA5FA95B33B107F760B0048B`. Node29 PID324212 was active ~11s after node28 completion; wrapper PID230349 remained alive. Twenty-eight-node mean worker time ~501.0s/node; 9 nodes remain, projected ~1.25h. /dev/vdb free 25,723,977,728B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:58:49: node29/37 verified, worker elapsed 508.1s. NPZ SHA256 `3E3CDDDBB0DAE7D9EF320EC4CD850F601B208E9A9F7AD9D5398A7B483FEA3DB9`, result SHA256 `10B5D54BE27A4F17EA9A0B64ED1707047D55C841887776670BEEFF385BFC371D`, cumulative checkpoint SHA256 `23979C7668EFEB25A0F4EDF89CAF503CFA316A11D5D807A6EA937D44B45A9FDD`. Node30 PID328287 was active ~19s after node29 completion; wrapper PID230349 remained alive. Twenty-nine-node mean worker time ~501.2s/node; 8 nodes remain, projected ~1.11h. /dev/vdb free 25,646,858,240B; RTX4090 100% / 2082MiB.

Checkpoint update UTC03:07:46: node30/37 verified, worker elapsed 509.0s. NPZ SHA256 `4E5119FBC22CF0135984013DA501529F9F3A1029D9567D394C9CC6E5AFCF426B`, result SHA256 `6DF0937D8DD1797DE87ACE88369D9840360620AFF69081581AD55BFB3BC23A52`, cumulative checkpoint SHA256 `5DC48153769E5B7480C3DBEFE1DC6279484B04F03C84368675233823443242A0`. Node31 PID332203 was active ~15s after node30 completion; wrapper PID230349 remained alive. Thirty-node mean worker time ~501.5s/node; 7 nodes remain, projected ~0.98h. /dev/vdb free 25,569,742,848B; RTX4090 100% / 2082MiB.

Checkpoint update UTC03:16:44: node31/37 verified, worker elapsed 509.4s. NPZ SHA256 `0BDAB2BC515C8C0471F178A20884FA8A81EA99A4E2757DE7295FF6C73ABDD689`, result SHA256 `E604855D3FEF595B8A9DEE20A9A6F27513E985AE50E2372BD2A996AA584DEEC2`, cumulative checkpoint SHA256 `A6ECF9DA1CDAC71AF580DD01B2B37C0B674CB3911F2C098CE7E77AAA806E2A12`. Node32 PID336213 active at UTC03:17:37, elapsed ~53s; wrapper PID230349 remained alive. Thirty-one-node mean worker time ~501.8s/node; 6 nodes remain, projected ~50min. `/dev/vdb` available 25,492,627,456B of 53,687,091,200B (50GiB); prior RTX4090 active at 100% / 2082MiB. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:25:42: node32/37 verified, worker elapsed 509.5s. NPZ SHA256 `71656EE06EB65BA55D0BDB2E66C1424BA4EABCE687B755DCE22074870F17E020`, result SHA256 `AC404FB24CB525DB886994C5CC102299C69DB95089FB36C01B08C7DC9BADB09E`, cumulative checkpoint SHA256 `CCD97AEB49C78DCC0AE7309F890FA0BC8B078A50F053052C3738A469262A74A5`. Node33 PID340252 started; wrapper PID230349 active. Thirty-two-node mean worker time ~502.0s/node; 5 nodes remain, projected ~42min. `/dev/vdb` available 25,415,507,968B of 53,687,091,200B; GPU was in transition idle at observation (0%, 0MiB). This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:34:41: node33/37 verified, worker elapsed 510.4s. NPZ SHA256 `D45B3BBCD740A1A715B0917605F63ACD0535EFACC4A8EB8AE57315510D61A421`, result SHA256 `14176F245E6A0432EFAD34A999AA970E930331BFEFFCBAD8D418A5A5B5D710E0`, cumulative checkpoint SHA256 `FE739D3BCE5F9861145071B4F506BC18DBE5E8A53191612BB28E8945956F2C3D`. Node34 PID343851 started; wrapper PID230349 active. Thirty-three-node mean worker time ~502.3s/node; 4 nodes remain, projected ~33.5min. `/dev/vdb` available 25,338,392,576B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:43:39: node34/37 verified, worker elapsed 510.4s. NPZ SHA256 `C0F49D7D061D8BB296E44AB20BE4CC3EA9341A90BCCC5FA28C1D9F0B0401D192`, result SHA256 `677F5ABE28DF93651C336CA5AB59A94F691491D51FD261DA1F5C86B174D1C475`, cumulative checkpoint SHA256 `B3C8A2D5037EA755D100235077BF95FAAA1D4642194701FB1F80E09EAD1AC0F29`. Node35 PID346835 started; wrapper PID230349 active. Thirty-four-node mean worker time ~502.5s/node; 3 nodes remain, projected ~25min. `/dev/vdb` available 25,261,273,088B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:52:39: node35/37 verified, worker elapsed 511.6s. NPZ SHA256 `1EC2179FD641531D64D785488BC3FAE120511F2F85D5838D3608D291E0368880`, result SHA256 `8DAA6368382EDAABD1D7F3004D07634EEFE7AB5E6343E26CB7E88D03200C55D1`, cumulative checkpoint SHA256 `E76E53E173B8967CE142E61F47863D115EBA3397A79F2F6897C3D9BE3F6C2681`. Node36 PID350270 started; wrapper PID230349 active. Thirty-five-node mean worker time ~502.8s/node; 2 nodes remain, projected ~17min. `/dev/vdb` available 25,184,149,504B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC04:01:40: node36/37 verified, worker elapsed 512.0s. NPZ SHA256 `88DD917CE6D69F56B719156DF70DCE869552FE236147BDE65D304142628F08F8`, result SHA256 `E27DB01C403DD7C97DFEEF9F375BE285AF5CEA096A65A6EEC888B613B9624B82`, cumulative checkpoint SHA256 `FA81F98A549954FDDEF825A4926A8D7E1EFEAACB6CF07B2E4DA1C588E26CF84E`. Node37 PID353627 started; wrapper PID230349 active. Thirty-six-node mean worker time ~503.1s/node; one node remains, projected ~8.4min. `/dev/vdb` available 25,107,038,208B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC04:10:40: node37/37 completed, worker elapsed 512.1s. Node37 NPZ SHA256 `2881A7D8D3603D27DAB65887E1DAB5421E4CFFB49496E109C52650DC36076F07`, result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`, cumulative checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`. Log `COMPLETE_37_37`; GPU idle; disk `/dev/vdb` 53,687,091,200B total, 25,029,914,624B free. Run status is complete computation with integrity/nested-ROI audit pending; no full-band acceptance claim.


### 2026-11-04 05:14–05:24 UTC — restart recovery and virtual-patch preparation
- Read-only remote check after host restart: host identity verified through pinned known_hosts and key authentication; RTX4090 idle; `/dev/vdb` ext4 50 GiB total/24 GiB available. No prior simulation worker active.
- p3201 remains complete: 37 NPZ files, checkpoint 37 node-hash entries; checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`, result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`. No re-run.
- New virtual-patch producer was synchronized to a fresh remote path after target absence and input hashes were verified. Local/remote producer SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`; branch context SHA256 `C24864378530B5DD935DAF131661F3C9468FA925909B9C5989820B269DFABE07`. Remote Python env imports NumPy1.26.4/SciPy1.13.1/CuPy13.5.1; producer `py_compile` passed.
- Legacy common-crop CPU node19 started as PID386259 at `virtual_patch_f5m56_391p5_p401_v1/legacy_cpu_node19/`, log `.../logs/legacy_cpu_node19.log`. At latest poll elapsed 2:22, CPU≈102%, RSS≈115 MB; no node checkpoint yet.
- Virtual CPU/GPU closure and 37-node response are pending. All current outputs are pilot diagnostics only.

### 2026-11-04 — virtual patch node19 gate and full37 launch
Node19 three-way closure passed as implementation validation: legacy clipped CPU crop equals virtual CPU active crop exactly; virtual CPU/GPU normalized maximum difference `5.165e-16`, RMS `6.332e-17`; energy partition active+off detector closes to virtual total. Comparison JSON SHA256 `AE7D179C12F4D38FF5B741411F5B5C55A8C6C4E622572A12D7885998A4CD2659`. Compact copies of the JSON, three stage checkpoints, and three accumulators are in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/node19_artifacts/`; exact hashes and reproduction steps are in REPRO v3.

Started a fresh virtual full37 GPU response for f5/m56/391.5nm, p401, NR64×Nphi128, GL3. Wrapper PID401043, runner PID401045. Initial log showed nodes 1–3 complete; checkpoint SHA256 `D5B5B8BB6F504961B10AB631ED655CFBC644A26B08CEEC093BDA02E353356F29`. Output is isolated under `.../virtual_patch_f5m56_391p5_p401_v1/full37_gpu/`. This is an edge/coverage pilot, not final acceptance.

Manifest hash after full37 launch: `BDDBF2878F45D1C14ACD3CEA6F30530DC86F6F613C12102434E91BCB7AB7B518`; it supersedes the immediately prior D2EE... checkpoint while preserving that historical file state. REPRO v3 SHA256 `3E442B63B203ED96F0292B68F763E880E1B94EEB805429A4CD060B8BA1C1C880`.

Full37 progress update (UTC 05:40): wrapper PID401043 and runner PID401045 remain active; checkpoint 10/37 SHA256 `81EC6E6A6BFDE1C7E18CBA7633EDDF47C2C3EA5E4B3E1D5E4FEDDFC7C5B89031DA`. Node10 map SHA `5DCC738FFE692680CE4815062F593A2653F93F281A17BFD915650F0D108F0A47`, accumulator SHA `AEB5490C07494664680B1C2E39A5CB8DAAF1F83B625E35A1EA0CD73F8BF17D24`; elapsed 195.4s, GPU 100%/964MiB, disk 50GiB total/24GiB free. Initial measured ETA about 9 minutes. Current manifest SHA256 `BAA30568F252980E8529FA4457F2BE61E46FB7406FFDF48F0B99B60F0F924857`; REPRO v3 updated with this progress.

Full37 progress update (UTC 05:43): same wrapper/runner PIDs 401043/401045 active; 16/37 nodes complete. Node16 map SHA256 `F750555A0C4A9DC4E63F5821C3D0CDAFEA1D90D401BDF8543B749D6295DA7598`, accumulator SHA256 `C1A5345A2C2068C62D0E5614A8065EBC87621E2CEF6CA3E8F6942A78D5D3F61E`; checkpoint SHA256 `35B050FF0952CF11BFBAC94E8E26699EC09AACBFC59319110AFA5F4D37100BBA`. Elapsed 312.1s; GPU 100%/964MiB, data disk remains 50GiB total/24GiB free; estimated 7 minutes remain.

Full37 progress update (UTC 05:45): PIDs 401043/401045 active; checkpoint 22/37 SHA256 `B6D0B7A21D620C09D2416FB308D2C5C8D1E5D314BDCA564CB5A9A06D60D837B6`. Node22 map SHA256 `703921773FAC6E304AAA2B8949447ED3B32F5AA3B9D30E5F21A6E0238C57B89A`, accumulator SHA256 `B3347CE7AC6516450614019B6D2015F4E8DA33771A83BB68805866541F4EFF5F`; elapsed 428.7s. GPU 100%/964MiB, 50GiB disk with 24GiB free, estimated 5 minutes remain.

Full37 progress update (UTC 05:49): wrapper/runner PIDs 401043/401045 active, checkpoint 27/37 SHA256 `B8276E6944D5885B670C849C83FAE341A5C31ACAF6FCEB1CFEF2A5347B6D0ADC`. Node27 map SHA256 `6F209A51A838B41139AA46C79E571B6BE8AAA620775FBDD89042611A414EBDA1`, accumulator SHA256 `698CB0AD5FCF49B97E95ACAD040B6B408B11BE0BF1884C4A7F59232D73B2E32D`; elapsed 525.9s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 3 minutes remain.

Full37 progress update (UTC 05:51): wrapper/runner PIDs 401043/401045 active; checkpoint 32/37 SHA256 `C6417A98795CB68EEEF0211722B41A46277A2647187716CE4BDD38B781D56E03`. Node32 map SHA256 `227A02FC02F614FFCF50ECBF42DF88678BDF4DF19E41FB487394A50D64640DD7`, accumulator SHA256 `7A69B28F9246FA063B19351E5732BB4BAA6FD4AC05F3F5C6300511860E5323CB`; elapsed 623.0s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 2 minutes remain.

### 2026-11-04 — p401 virtual full37 complete; p601 nested run active
- p401 full37 completed 37/37 and local artifact audit passed. Local bundle: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/`. Response SHA `E333A179F1AF83F32F216D804BFA60824A0661BF678898CF71926B746145363B`; checkpoint SHA `6F47FB5DCB6F5798FE75CE960F28ECE63D66EB8D39FE3FD30266E1DCB8C70CE8`; profile SHA `FB548E36319A48A2EC6DE1AB94EDA72F0BB73F0ACA24951EDED269176589DB7D`; virtual map SHA `44CCA587FD79CAFEF45A5589799FCEDE1C6357663EE873741A81567AF1062C09`; node-hash-set `8956C455814A41532F1554C66BF0D3C0DC82AC8E3B0C2303141E86E650AFE00C`.
- Independent audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/integrity_audit_v1.json`, SHA `554050DC4C5DE39605CD4D54AA566A296D113E85C5FD78C73BC48A626FC3E896`, verified 37/37 node IDs, response/profile/map bindings, node hash-set and active/off energy recomputation. Active fraction 0.294854, off-array 0.705146, power closure residual 0; W90 3239.47µm, ROI perimeter fraction 0.009974.
- This remains one calibration row. `fixed_width_um` is not frozen; emitted active FWHM 0.154933nm is not a scientific resolution value: 119 active x columns span 1071µm, while profile FWHM is 1071.767µm and captured fraction 0.26535. Prior p201 remapped width 0.02390394nm was 169.462µm within 19 active columns (171µm). Both are detector/window-limited edge profiles. Virtual profile FWHM is 3.615mm with dispersion-map extrapolation flag.
- Started nested p601 same model/context: PIDs 407447/407449, output `.../virtual_patch_f5m56_391p5_p601_v1/full37_gpu/`, log `.../virtual_patch_f5m56_391p5_p601_v1/logs/full37_gpu.log`; checkpoint 4/37 SHA `10267D9488433ACCF80B98DBC64B6FAEAD81457E7A6231D3EEDA63B473376766`, node4 SHA `2D98C55A40C5E091223A828DA50F5EDC8D16A214703EE02A50F75CBD93BE007D`, accumulator SHA `72939CE5C0549E1CE7508F4F73A24CB629890CF9755A39C5C4277CDDC90BFC74`. GPU 100%/950MiB, 50GiB disk/~24GiB free; current expected remaining ~23min.
- p601 manifest `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_full37_manifest_v1.json`, SHA `096B200EBBD68D200193EA1D7E8E5DAF29C37CDAB3B16CF70DD526F2A629F480`; REPRO `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p601_v1.md`, SHA `DEDEE9D4CD4FA1705B8E3280FB9BBFAB7BB1EA47C87B23246487FC3872CE756D`.
- Official schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` SHA `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`; it lists 391.5 as f5/m56 handoff-left calibration, 391.75 right calibration, 391.625 holdout. Candidate schedule SHA `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238` says 391.5 m56 is outside active array (edge margin -0.707975mm), 391.75 inside, and `orders_changing=[56]`. No m57/m58 substitute is assigned by this schedule.

P601 checkpoint update UTC 05:58: wrapper/runner PIDs 407447/407449 active; 7/37 nodes complete; checkpoint SHA256 `1FDF22962CA7D08FE6EA3E1E8C5A74A317FA8D8917419E020493D6BD38CC0D85`; node7 map SHA256 `1FDD4643F1127F614BC3F1685FB7DA3C7CF05961B7D84E05BF344508CE50F517`; accumulator SHA256 `A753ABCDEA554AF22BB9F290CDF1B66A1AAA68AB626A548224E256630B39AE2F`; elapsed 289.5s. GPU 100%/1088MiB, 50GiB disk/~24GiB free; estimated ~21 minutes remain.

P601 checkpoint update UTC 06:19: same PIDs 407447/407449 active; 9/37 nodes complete; checkpoint SHA256 `BB2C51075E8DBE8967C4188CA76869619DEF31A545ED61420DB120784066FC62`; node9 map SHA256 `8D7822FB448EC43A8F73AB6CB56C230AFD961C079515315E2398998571D5461D`; accumulator SHA256 `E511433AE4DEFC875B29FB146F92F7C3918211F338FACC8B03C4C7EBF4D482EE`; elapsed 371.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; current estimated remaining ~19 minutes.

P601 checkpoint update UTC 06:22: PIDs 407447/407449 active; 12/37 nodes complete. Checkpoint SHA256 `91B0A439DE6AABC0079746175DB89B6CDF1FCE699BFB9C5BD944B688F2994BFB`; node12 map SHA256 `79A7FA1BB1A40E901A49A44FF7EB370111AB0F014E8693E11959E76DE73A726E`; accumulator SHA256 `9FDFD6FBE719B2EA7EF7C38322CB8B57BAD12CACD2EF523A08EE3EC700D8EEB8`; elapsed 495.4s. GPU 100%/1088MiB; data disk 50GiB/24GiB free; ETA about 17min.

P601 checkpoint update UTC 06:25: same PIDs 407447/407449 active; 15/37 complete. Checkpoint SHA256 `2252E441924B0C59BF0A78F1942D8FA2F4786699CFB1AB1FB94597F0C9137985`; node15 map SHA256 `5167B9173C0149D0AC1506468097809A38068DD7A105F5190A8BD87724F019CE`; accumulator SHA256 `DF31978B70AED5488AFAD3109D8FDE5CD0496A51AE3A0442D36B4365B96AC800`; elapsed 618.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~15min.

P601 checkpoint update UTC 06:28: same PIDs 407447/407449 active; checkpoint 18/37 SHA256 `C2A4C6E3C69A14C068E0A85FE9BE31E84C9DDA102A247132CBBAF60634C2E7EC`; node18 map SHA256 `7AA7E58BFC6BDA078D635D06BB1069E6CDF5F08BCB9B9EACB6FB6AC324C31DDD`; accumulator SHA256 `F839BA54B6333AF2ED803A4B57B6CB130DE385E7FBDD46D80DDCDB7A37395BCF`; elapsed 742.5s. CPU ~103%, GPU showed 0% at this instant with 1088MiB retained; disk 50GiB/~24GiB free. Keep observing same PID; ETA ~13min.

P601 checkpoint update UTC 06:33: same PIDs 407447/407449 active; 22/37 complete. Checkpoint SHA256 `7E77D993D089693F308D015DE9724E14E0377AD4DD2A12D8D48A6604942593DD`; node22 map SHA256 `6FD983D134263DD40349670A3664C98E7C311AA63BE01EE43E199E16D6B66226`; accumulator SHA256 `B6F64FF00482831F0D0A3D43D9040DC880CA5673B4EAF1B9226058031B1DFBB6`; elapsed 907.3s. GPU 88%/1088MiB, disk 50GiB/~24GiB free; ETA ~11min.

P601 checkpoint update UTC 06:36: PIDs 407447/407449 active; 25/37 complete. Checkpoint SHA256 `2D283909906E9FC91DF16F462892D4E583EFE62FED748B9FA1A98D814D31907A`; node25 map SHA256 `9216F7A977A9FE3DAE953B1FD0287D0037417BAA4BFBCBA25F70B0A7AB1493BB`; accumulator SHA256 `01B11BA40432DE6F30D27430A90217508FD904EAC1544460C1E8133ED335D430`; elapsed 1031.0s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~8min.

P601 checkpoint update UTC 06:40: PIDs 407447/407449 active; 27/37 complete. Checkpoint SHA256 `7D2C3BD68D8A3E45323964D51602A5CE34BD2FCE0DCC177BF4FF2727D3EFEBB0`; node27 map SHA256 `D58F6068616BB2478AFAC65328AADC5D47B86579CD2370266F6B0F82DA6F1D4E`; accumulator SHA256 `C9B65EDDD52703AC3CC7398B252CF09BC5C8C6FA46BBD40E116F501B97B8D9E6`; elapsed 1113.4s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~7min.
