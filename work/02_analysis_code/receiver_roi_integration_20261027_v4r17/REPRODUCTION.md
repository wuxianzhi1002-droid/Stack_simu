# 接收端A/B整合 v4r12 复现说明

任务 `TASK_RECEIVER_ROI_INTEGRATION_20261027_01`。本版本独立于v1-v4r1，保留所有失败包与回执。

- 本地代码包：`work/02_analysis_code/receiver_roi_integration_20261027_v4r12/`
- 本地输出：`work/04_results_and_datasets/receiver_roi_integration_20261027_v4r12/run_20261027_01/`
- 版本单一来源：`receiver_package_identity.json`。代码先读该文件，将`package_version`与manifest版本核对；报告、continuation和P2续块记录使用已校验版本。
- 云端根目录：`/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261027_v4r12`；原生场及环境沿用已核验只读路径。
- 运行示例：`bash code/launch_receiver.sh block_13 p1p2`。P1全部门槛通过后才执行P2。软预算3300秒、单块硬限3500秒、共享GPU锁。
- P2跨块续行须使用新的递增block号及`p2`阶段；入口验证前一块存在终态回执，且P1报告/continuation哈希与当前包一致。
- 代码包冻结后不热改；变更须复制到新独立版本。旧v4/v4r1失败材料不覆盖。

本版本用于诊断P1旧/新理想接收比值不一致。`legacy_dual`仅作并列诊断，不替代物理Poynting默认路径、不改门槛；报告比较其与FFT/NUFFT差异，并记录腔网格、介质折射率和旧积分设置。未经结果验证不得据此判定根因。

修正：复场已按固定接收轴去载波，FFT频率本身是相对频率；孔径与像面离焦使用相对频率，矢量功率计算只加回一次轴频率。P1报告保存逐ROI功率/比值。

修正记录：v4r3在复场处理时遗留两个旧频率变量名，block_07在P1阶段触发NameError；v4r7把Jones变换后相同的绝对波矢网格传入通量计算，新增残留变量名静态测试。

本地命令：`python -m unittest discover -s tests -v`；云端入口：`bash code/launch_receiver.sh block_13 p1p2`。单GPU、GPU锁串行，软预算3300秒、硬限3495秒。


## block_09 diagnostic scope

Only P1 is run first. The diagnostic adds a side-by-side `legacy_dual` flux convention copied from the frozen `continuous_receiver.py`, while the production/default receiver remains physical `E×H`; the P1 threshold remains `1e-8`. The report also records cavity/grid coordinate agreement, `c.nr`, path count, and frozen spatial integration settings. A positive compatibility result is evidence about implementation consistency, not a physical-model certification.

Local checks: `python -m unittest discover -s tests -v`, Python AST parsing for every code module, and manifest size/SHA check. Upload command after checking the destination root is absent: `scp -r work/02_analysis_code/receiver_roi_integration_20261027_v4r12 GPU-cloud4090:/mnt/stack_simu_data/STACK_simu/`. Remote launch only after verifying machine, disk UUID, GPU UUID, no task process, and shared lock free. No existing version or result is overwritten.


## block_10 correction

Frozen `Cavity.paths(returns=12)` returns 13 physical sample-return fields (prompt plus 12 returns); `c.incident` is the separate reference field. v4r2-v4r5 incorrectly added the reference field into the sample and also expected 12 paths in the P2 field builder. v4r7 centralizes the 13-path coherent sum in `receiver_eval.coherent_return_field`, keeps the reference separate, and updates both P1/P2 path-count checks. No optical thresholds or model bounds changed.

## block_11 correction

block_10 showed that the P1 legacy-ideal comparison had overridden the frozen relay's f3 from 50.8 mm to 203.2 mm and used a 200 um image-plane fiber, rather than the frozen 50 um fiber. The comparison must use the package's f2=203.2 mm, f3=50.8 mm (|m|=0.25), 50 um image-plane core (200 um object-equivalent), 5.08 mm pupil and NA=0.0125. v4r7 derives f2/f3/fiber from the frozen receiver configuration, reports those geometry values, and adds a regression test. The 1e-8 legacy-degeneration gate is unchanged.

## block_12 correction

block_11 stopped before P1 evaluation: receiver_config.json names the image core `fiber_core_diameter_m`, while receiver_power's optional override is named `fiber_diameter_m`. v4r8 maps the configured core field (with an optional explicit override fallback), retaining the frozen 50 um value and corrected f2/f3 comparison geometry. A regression test now checks the actual config schema. No physics or acceptance threshold changed.

## block_13 correction

The legacy spectral receiver stores its auxiliary vector as `(Hy, -Hx)`, and forms the flux by the dot product with `(Ex,Ey)`. The v4r8 diagnostic had treated it as `(Hx,Hy)` and used an incorrect antisymmetric contraction. v4r12 corrects that diagnostic, and evaluates physical Poynting using the refractive index at the cavity/sample plane (`c.nr`) for P1 and all A/B mode evaluations. The P1 1e-8 ideal-relay gate is unchanged.


## v4r12 block 13

This freeze corrects the legacy auxiliary-vector contraction and uses the sample-medium refractive index for physical kz in P1 and A/B mode evaluations. The P1 threshold is unchanged.


## v4r10

Independent implementation of the polar pupil and ROI NUFFT quadrature is used for the production receiver path, matching the frozen quadrature convention without calling the frozen raw receiver. The P1 `1e-8` gate is unchanged. Local unit tests are required before the first cloud block.


## v4r12

Launcher derives its remote root from its own script location. P1 and A/B use the new polar NUFFT receiver path; acceptance gates are unchanged.


## v4r12

Fixes P1 spatial-settings assignment order. No numerical threshold changed.


## v4r16 P3/P4 continuation

- Package identity is `v4r16`; P1/P2 predecessor remains byte-preserved `v4r12`.
- Entry: `bash code/launch_stage34.sh block_21 smoke`, then a new block ID for `calibration`, followed by selected `spectrum CASE_ID` blocks. P3 knot cache is under `runs/run_20261027_01/output/spectra/CASE_ID/nodes`; blocks must be serialized and each block directory is unique.
- The stage runner verifies the predecessor identity, P1/P2 reports and all 39 P2 node arrays before doing work. A one-mode 400 nm Gram/direct polar receiver closure is required before calibration. Soft budget 3300 s, hard process limit 3495 s, shared lock and one RTX4090.
- Full spectra use 0.625 nm receiver-Gram knots based on local 4-node complex-field/source-metadata interpolation from the existing native wavelength set; central cavity phase is evaluated at every 0.002 nm detector-internal sample; the frozen detector is applied separately to sample and reference, then ratio and 20001-point 0.02 nm output. Eight held-out wavelengths are compared against exact native input fields; failure is retained and reported, not silently passed.
- This is a numerical continuation of the available native field package, not newly generated native input fields at every 0.002 nm. A failed holdout threshold does not stop the already-authorized P4 comparisons, but it downgrades their interpretation. No web deployment, noise study or hardware qualification is included.


修正说明：v4r13 block_17 在 receiver-config 与 model-config 合并前访问 `cfg["receiver"]`，因此在光学计算前 KeyError 退出。v4r16 恢复原入口合并步骤；P1/P2 前驱仍固定读取 v4r12。当前版本号从 identity 文件读取，并与 manifest 交叉验证。


修正说明：v4r14 的单源 Gram/直接接收闭合通过。检查后发现校准的栅格空间图诊断调用未传入样品平面折射率，v4r16 为该调用加入 `n_phase=float(base.nr)`；极坐标响应矩阵计算及门槛不变。


修正说明：v4r15 block_20 在校准第一个节点写响应矩阵时退出，原因是向CuPy数组切片赋入NumPy数组。v4r16保留GPU端响应矩阵累积，不发生设备数组与主机数组混写；旧回执保留。


## v4r17 修复记录

独立复制自 v4r16；block_22 已证明 39 个校准节点及空间映射均写出，但在最终筛选处失败：`spatial_map_metrics` 实际是 5 个源位置 × 5 个接收通道的嵌套结构，旧代码按单层列表读取。v4r17 将 25 个源—通道指标展平，按同一映射逐项比较 A00 与候选；不改变接收物理模型、通量定义、校准输入、A*/B*/A_bad 评分规则或阈值。新增嵌套结构回归测试。

本地验证：`D:\Users\wuxianzhi\anaconda3\python.exe -m unittest discover -s tests -v`；远端仍须先做新块 smoke/校准，不能复用失败块的完成标记。远端根目录 `/mnt/stack_simu_data/STACK_simu/receiver_roi_integration_20261027_v4r17`，本次校准应使用下一个唯一块号 `block_23`，校验 GPU 共享锁及机器/数据盘/GPU 身份后才提交。
