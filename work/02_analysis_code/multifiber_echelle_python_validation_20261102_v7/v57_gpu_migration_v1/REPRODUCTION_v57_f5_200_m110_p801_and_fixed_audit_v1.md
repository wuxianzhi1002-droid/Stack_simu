# v57 f5/200nm/m110 p801 nested ROI GPU run and fixed-aperture audit

Date: 2026-11-03 (Asia/Shanghai)

## Purpose and limits

Continue the independent v57 optical model from the verified p601 result, reusing the exact 601x601 center and computing only the p801 outer ring. Compare finite-ROI energy width and fixed-aperture detector profile with p401/p601. This remains one edge-anchor diagnostic, not 200-600nm acceptance.

## Inputs and bindings

- Operator manifest: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`
- Manifest SHA256: `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`
- p401 source output: `.../same_anchor_fullcore_roi_closure_v2/f5_200nm_m110_nr64_np128_p401_s3_gpu/`; 37/37 NPZ hashes match checkpoint.
- p601 source output: `.../same_anchor_fullcore_roi_closure_v4/f5_200nm_m110_nr64_np128_p601_s3_gpu/`; 37/37 NPZ hashes match checkpoint; result SHA256 `1CA41BB32A60341F5A31038245A1AB0A9BF4575E60482D0A1BB0ED14E83CB93D`; checkpoint SHA256 `A953F4325CA4886A77BF14D2842F6C8D704C8E6EA7F3C07E4C71048ABE62C5A7`.
- p601 runner SHA256: `052C0EA2212D9316A56D4DFB4F708F45ABB8487D64A647EB6A320F2893EAAA4C`.
- Fixed parameters: f5, 200.0nm, m110, 37 equal-area core nodes, NR64xNphi128, 9um pixels, GL3x3 square-pixel integration, float64/complex128 direct-RS GPU backend.

## Files and hashes

- p801 nested runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v7_nested.py`, SHA256 `D4D1028C6A304A827D06DD1F87B5060F2A9DAB96C871A77A335BF369DDBC5AE7`.
- Guarded per-node wrapper v2: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p801_guarded_v2.py`, SHA256 `99DBC831CFB9B71F2F307D21BF52C5917320DF9C1353771F4046FBB8CDA33351`.
- Local p401/p601 audit: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v1.py`; SHA256 0B91BBAD1D24B331B8B05B23349BF886D717ECA8AE3740A9BBFCFD4F5469DB6C.
- Audit output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fixed_operator_roi_audit_f5_200nm_m110_v1/audit.json`, SHA256 `39E1B7AB5A4E71F123108130A4CCD087B6EF60EEAAA4C02D215CCD76C154D0A8`.

## Host and filesystem

Host `ubuntu@36.103.199.179:22`, known host verified, remote hostname `cvm-para-ubuntu-20261020195904`, RTX4090 24GB. The data disk device was 50GiB but ext4 was still about 20GiB. Read-only checks confirmed `/dev/vdb` is an ext4 whole-device filesystem mounted directly at `/mnt/stack_simu_data`, with no partition child, and no v57 ROI job was running. The p601 result SHA was readable and matched the local snapshot.

Under parent-directed authorization, ran exactly `sudo -n resize2fs /dev/vdb` online; no partition, format, delete, or move operation was used. Before: ext4 size 20,957,446,144B and 2,202,435,584B free. After: ext4 size 52,655,996,928B and 32,591,052,800B free. p601 result SHA remained unchanged. Keep at least 2,000,000,000B free during p801.

## Reproduction commands

Run from the remote persistent project root:
```sh
/usr/bin/python3 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p801_guarded_v2.py
```
The wrapper pins project root, checks runner hash, runs nodes sequentially with `64 128 801 3 gpu <node> 200.0 110 5`, reuses verified p601 nodes, validates each node NPZ against the checkpoint, and does not start another node when free space is below 2GB+10MB. It is launched with `nohup`; stdout/stderr is retained in the remote log.

- Remote output: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu/`
- Remote log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p801_f5_200_m110_nr64_np128_20261103_run02.log`
- Orchestrator PID at launch: 46988; first child PID 46990. Refresh completion from log/checkpoint; do not infer completion from wait timeout.
- An earlier wrapper attempt failed before propagation because v1 assumed cwd=/home/ubuntu. Preserved log: `.../logs/p801_f5_200_m110_nr64_np128_20261103_run01.log`; no output/checkpoint was created. v2 uses an absolute project root.

## Fixed-aperture audit interpretation

The result JSON contains the detector-active map embedded in the virtual ROI grid (zeros outside the active mask); the sidecar NPZ contains the unmasked virtual optical map and active mask. W90 is computed from the unmasked local virtual map; fixed-width profiles use the detector map with active mask and no renormalization. The pilot width is the larger of p401 and p601 local-ROI W90 and is not a frozen branch W because the full calibration schedule is absent.

Initial p401/p601 audit:
- W90: 3268.9017um / 4898.9933um.
- Pilot fixed width: 4898.9933um.
- Active detector profile FWHM: 0.1265044nm / 0.1856822nm.
- p401 and p601 common 401x401 center maps match exactly for both virtual and active maps.
- Both values are finite-ROI pilot diagnostics, not acceptance. Sensor clipping is severe and ROI convergence is unresolved.

## Validation state

p801: RUNNING at 1/37 verified nodes as of 2026-11-03 14:57:49 UTC; node 1 runtime 33.8s. No science conclusion yet. After completion, audit all 37 node NPZ hashes, p601-to-p801 common-map pixel errors, incremental ring energy, active/off-array energy, edge power, W90, and fixed-aperture FWHM using the same pilot width across nested levels. If the ROI does not close, continue to a wider ROI while retaining every prior level. Later increase pupil and subpixel sampling independently. Full-band adaptive calibration/holdout and worst-case convergence remain open.


## Addendum: checkpoint-resume bug and run03

- Preserved run02 log shows node1 completed and matched NPZ SHA C6248E56B9614DB0F3BE3E43CCF4E99CB28387C8EB65EE900B3F388BE9A268EF; node2 failed in summary profile crossings with TypeError before writing node2. Root cause: checkpoint-load loop used x as a module-level loop variable and overwrote the profile axis x. No propagation formula caused the error.
- v7 is preserved unchanged. Corrected v8 runner only renames the profile-axis variable and checkpoint record loop variable. It accepts a checkpoint created by v7 only when all non-runner input hashes match, then verifies each checkpoint NPZ hash before reuse. v8 SHA256 9EFCB36088599FDB0F8378F140ED5BA074B860A2A92E4B2AC25AC1F594A66AA4. No node1 recomputation: it was loaded from checkpoint and verified in 0.6s.
- v3 guarded wrapper SHA256 49CA012B7CD00F3EA413F7B2C327027531C57DBFCF2C5279E647ABDE4DE1646D; run03 PID48453, current child PID48480 (node2). Current checkpoint is 1/37 until node2 completes; current free disk at launch 32,575,062,016B. Log: /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p801_f5_200_m110_nr64_np128_20261103_run03.log.
- v1/v2 wrapper startup/failure attempts and run02 error logs remain preserved; no output or source was deleted or overwritten. p801 task resumes the one verified node1 checkpoint.
