# Independent review tools

Scope: TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01. Read frozen Optiland inputs only; write new audit reports in this review/ directory. No COMSOL launch or optical retrace.

From repository root run:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_inputs_v1.py --output input_audit_v1.json

Requires Python 3 standard library only; no packages installed, no randomness or seed. Inputs and expected SHA256 values are in the saved script. Each report refuses to overwrite an existing output: use a new filename when rechecking. The result validates input identity and basic prescription consistency only, not COMSOL L1 or instrument L2/L3.

Independent native saved-model audit (execute only after executor batch has stopped):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/run_native_stage0_review_v1.py

Requires the verified local COMSOL 6.3 installation and Ray Optics licence. This compiles ReviewStage0V1.java and loads the new minimum solved mph read-only. It verifies 19 released finite rays, 50mm propagation and unchanged transverse coordinates; unallocated slots are counted separately. Saves exact commands, logs, input hash and result. No solve; no model save. At creation this check has not yet been executed.

Stage-0 artifact/prescription audit:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_stage0_artifacts_v2.py

Requires existing NumPy 1.26.4. Recomputes file hashes, source quadrature/directions, coordinate transform, prism placement and frozen fields. V1 failed JSON serialization of numpy.bool_; preserved unchanged. V2 converts checks to built-in bool and saves stage0_artifact_audit_v2.json. This is not an optical solver.

Actual stage-0 audit status: input checks22/22, artifact/prescription checks75/75 passed; independent COMSOL reload passed19 active/500 unused, max straight-path error1.42108547152e-14mm. All L1 minimum model and input consistency only. Logs and command JSON are retained.

Analytic uniform-source budget, standard library only, no random seed:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/analytic_uniform_budget_v1.py

Exact integrals over200-600nm with the frozen cosine eta. Outputs expected powers/electrons/full-array ADU at0/.5/1/2 source scales; no COMSOL execution, no geometric-loss or throughput pass claim.

Preliminary native grating chief-ray audit (NumPy1.26.4):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_grating_control_v1.py

Uses frozen prescription and actual Stage1GratingControlV2.java/stdout hashes. Recomputes tangent wave-vector law and reflected normal root from two post-grating points. Actual execution passed4cases m0/44/65/127, max direction difference5.8869e-14; only representative chief-ray controls, no whole-instrument or CCD pass. Output stage1_prelim_grating_audit_v1.json; prior output is never overwritten.

Standalone parabola control diagnostic (actual previously executed version saved):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/summarize_parabola_control_v1.py

Run from repository root, NumPy1.26.4. Reads frozen parent focus and V1/V2 actual native post-reflection positions, measures straight-line distance to analytic mother focus. Actual37 rays/version, max miss4.0131718834854974e-10mm, RMS7.200811954441698e-11mm; both versions agree. Only component diagnostic, not full circular-aperture or CCD pass.

Native prism control Snell diagnostic (NumPy1.26.4, deterministic):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_prism_control_v1.py

Reads actual V2 TRACE logs, independently identifies pre/inside/post prism straight segments by frozen face planes, recomputes both Snell interfaces for3wavelengths and n=1, and binds code/log hashes. Excludes0.5mm near each interface when estimating segment direction; not a full photon/CCD or power test.

Source packet and native free-flight probe audit (NumPy1.26.4):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_source_packet_v1.py

Checks all4704 CSV/TXT records and normalized weights against the frozen source, plus4 actual native release-probe start/end records at50mm free propagation. This is not an all4704 native-track or full optical pass. Saves stage1_source_audit_v1.json without overwriting an old report.

Full-pilot native raw-log endpoint audit (NumPy1.26.4):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_full_pilot_v1.py

Reads400nm full trajectories and seven-case native endpoint logs, common input CSV and matching same-input native Optiland NPZs. Independently checks stable4704ray IDs, initial positions, actual CCD plane/bounds/frozen endpoints, reference validity and0.1pixel differences, binds hashes. Missing references are pending, not passes. Excludes source-corner diagnostics, event IDs and convergence, so cannot alone approve stage1.

Revised-geometry pilot audit:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_full_pilot_v2.py

Uses new raw native logs and both same-input stage1 references and frozen exact native order44 anchor endpoints for588.2417337702772/600nm. Verifies matching stored slit/pupil/weight arrays (allowing their float32 storage precision); checks fresh-reference initial directions too. The two exact boundary references were not absent in the project: V1 did not yet audit those existing anchors. V1 failures remain preserved.

2026-11-08 recovery: independent stage1 native reader V1 compiled but failed because COMSOL disallowed Java FileReader under its filesystem security setting. Process exit0 was correctly rejected for missing success marker. V1 source/log/report preserved. V2 hardcodes the scoped relative mph path and uses ModelUtil.load only, matching the earlier successful stage0 method. Pending execution, do not claim native stage1 reload passed yet.

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/run_native_stage1_review_v2.py

Run only after executor batches stop; COMSOL6.3/Ray Optics required. No new solve, no input model save. Exact commands and model hash are retained; Python independently verifies unchanged mph.

2026-11-08 remaining stage1 raw-data audit, NumPy1.26.4, no randomness, no solver rerun:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_stage1_remaining_v1.py

Independently recomputes8x480 corner-source comparisons,8x4704 tightened-vs-baseline endpoint changes and32x4704native stop-at-face diagnostics; uses actual logs and native Optiland NPZ. Verifies stable IDs, actual wavelength, source rotation once, true/frozenCCD geometry, clear aperture and positive segments; computes analytic reflection normal and incomingCCD/return-prism finite-plane obstruction counts. Directions/normals inferred from diagnostic intersections are labelled, not direct field exports. Existing valid simulations are read only. Output stage1_remaining_audit_v1.json refuses overwrite.

Stage1 delivery binding audit, standard library+NumPy1.26.4, no solve:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_stage1_delivery_v1.py

Streams all manifest file hashes, frozen-input identity, binds independently loaded native model, compares4704 native400nm endpoints and37 already-released isolated-aperture rays. Labels nonfinite/forward/reflected rather than inventing direct absorption events or downstreamCCD results. Output stage1_delivery_audit_v1.json.

Actual stage1 review completion2026-11-08: V2 native read PASS,4704 rays at400nm, input mph unchanged. Remaining numeric96/96 and delivery426/426 checks PASS; full-pilot V1 failure retained, V2 passes8cases. Qualified stage1 acceptance is recorded in wiki/01_Projects/COMSOL_Optiland_Review_20261107/STAGE1_REVIEW_R2.md.

Stage2 selected-order independent native-cache audit, NumPy1.26.4/SciPy1.13.1, no solver:

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_stage2_orders_v1.py --orders 45 --version v2p2 --output stage2_order045_audit_v1.json

Reads each completed checkpoint and bound raw native log, independently verifies all row IDs, actual wavelength, source positions, true/frozenCCD positions, scientific/calibration separation and reusedCOMSOL records. Recomputes all17native-anchor errors and PCHIP heldout predictions from raw-bound caches. Does not fit using the heldout. Path labels retain sampled-turn inference/independent stage1stop distinctions. Selected orders only; all-band/calibration gates remain separate. Exact raw/cache SHA are retained.

Read-only live progress snapshot (standard Python library, Windows PID query only when recorded by task):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/status_stage2_v1.py

Reads known stage2 checkpoint/postprocess files and scoped completed-order checkpoint metrics, queries only the runner PID if recorded. No mutation, solve or scheduling, no pass claim for full stage2. Repeated reads observe changing input state.

Prepared stage2 final calibration audit (not run until all88 native/calibration outputs exist):

    python -X utf8 work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/audit_stage2_calibration_v1.py --output stage2_calibration_audit_v1.json

NumPy1.26.4. Reads explicit production cache choices44merged/45v2p3/46-131v4p3, final wavelength_solution and centroid CSVv3. Checks480 known calibration rays/node, source heights/weights, train9even/held8odd,45/40centroids, train-only normalization, cubic rank, independent refit predictions, residualnm/normalpixels and extractor-compatible map keys. No science source labels or power used. Prepared only; current all-band calibration pass not asserted.

## 阶段2完整光束包络独立检查（待全88结果后执行）
代码audit_stage2_envelopes_v1.py；NumPy/SciPy同上，无随机数。输入固定44merged/45v2p3/46-131v4p3科学17节点及独立留出点，逐级84672点凸包、87对相邻级次的分段线性垂直包络最小间隔；正间隔保守包含所有离散样本，不能证明连续波长/衍射PSF。命令`python -X utf8 .../review/audit_stage2_envelopes_v1.py --output stage2_envelopes_audit_v1.json`，尚未执行/通过。

## 阶段2最终交付绑定（待全88结果/manifest后执行）
代码audit_stage2_delivery_v1.py，NumPy1.26.4，标准库。命令`python -X utf8 .../review/audit_stage2_delivery_v1.py --output stage2_delivery_audit_v1.json`。输入stage2 manifest、已通过逐级独立审查、assembly及原始尝试日志、冻结17输入。哈希全文件，核对合并/状态扩展数组、case对应实际attempt及np4，非重算。尚未执行。

## 阶段2原生重开（待后台计算完成后）
ReviewStage2V1.java、run_native_stage2_review_v1.py，单COMSOL -np4，只读取order88 attempt01代表mph，不重求解、不保存源模型；检查原生Grating指定88级、壁面/棱镜/圆孔配置、5184科学与标定射线及实际波长，导出端点。输入状态必须ready_for_independent_review。命令`python -X utf8 .../review/run_native_stage2_review_v1.py`。若实际代表文件来自不同attempt先保存新版本修改明确路径。当前已保存未编译执行，不宣称通过。

## 阶段2标定原生路径诊断（待全88结果后执行）
代码audit_stage2_paths_v1.py；标准库、无随机数。输入逐级原始日志中科学/标定source ID；独立核查88x18x480标定射线的原生采样OAP转向flag，非完整事件日志。命令`python -X utf8 .../review/audit_stage2_paths_v1.py --output stage2_paths_audit_v1.json`。尚未执行。

## 阶段2持续分批独立审查
实际monitor_stage2_review_v1.py；标准库/前述审查代码，无随机数；45秒读取当前阶段明确检查点，61-131每累计至少4个完成级次调用已保存逐光线审查程序，所有88及manifest齐备后依次运行标定/路径/凸包/交付绑定；任一失败停止并写stage2_review_monitor_status_v1.json。命令`python -u -X utf8 .../review/monitor_stage2_review_v1.py`。不启动COMSOL、不派阶段3，原生重开仍待root检查后独立进行。已有44-60审查不重复。日志逐批独立保存、wiki/log.md记录实际结果。

## 阶段2原生重开端点独立复算（待运行）
代码audit_stage2_native_endpoints_v1.py，NumPy1.26.4。输入原生reader实际导出的5184条初始/最终坐标和lambda、第88级case8 cache、源文件、冻结CCD轴和stage2 manifest。核验原生模型hash/实际lambda/source/CCD Freeze/端点，输出stage2_native_endpoints_audit_v1.json。命令`python -X utf8 .../review/audit_stage2_native_endpoints_v1.py`，在run_native_stage2_review_v1.py之后执行。当前仅代码保存，未执行。

## 完整包络方法的早期局部检查
代码check_selected_stage2_envelopes_v1.py，调用audit_stage2_envelopes_v1的凸包垂直截面函数；对已完成44-72级做方法适用性检查，特别排除整级曲率凸化导致的保守包络假重叠。命令`python -X utf8 .../review/check_selected_stage2_envelopes_v1.py --first 44 --last 72 --output stage2_selected_envelopes_check_v1.json`；后续全88审查仍必要，局部结果不替代全带结论。

## 分段Bezier控制点凸包审查（解决整级凸化的局限）
代码audit_stage2_local_envelopes_v1.py；SciPy1.13.1/NumPy1.26.4，调用之前垂直包络函数。对每级16个native波长区间，把4704条二维参数PCHIP三次曲线化为四个Bezier控制点，全部控制点局部凸包保守包含每条插值曲线，并加入实际0.371留出点。相邻级次所有u重叠的局部凸包配对，逐分段线性包络精确取最小垂直间隔。界限针对插值模型，不证明未追迹native波长或波动PSF。早期整级凸包44-72检查有12对长波包络非正，保留报告不作真实重叠断言。实际局部检查命令`python -X utf8 .../review/audit_stage2_local_envelopes_v1.py --first 44 --last 72 --output stage2_local_envelopes044_072_audit_v1.json`；最终全88仍须执行。

## 当前工作量估算（运行快照）
实际执行estimate_completion_v1.py，输入最近20个完整级次原生run及checkpoint文件时间；输出completion_estimate_20261108_v1.json。2026-11-08 12:16:45+08，36/88完成、当前80，完整级次周期中位98.3286s，未扣当前级已运行时间的剩余原生约85.22分钟。后续标定/CCD/收敛/归档耗时属工作量估计，不是实测完成承诺。

## 局部包络审查图
实际代码plot_stage2_envelopes_v1.py，输入44-72局部包络报告及对应固定cache，输出stage2_envelope_method044_072_v1.png/.svg；只重建审查几何，不进行光学传播。命令`python -X utf8 .../review/plot_stage2_envelopes_v1.py`；图中整体凸包虚线与局部控制点包络区分，标明最小间隔和适用范围，无波动PSF。

## 最终局部包络复用策略（待原生全88完成）
不重复已通过44-72的28对计算。实际后续应运行`python -X utf8 .../review/audit_stage2_local_envelopes_v1.py --first 72 --last 131 --output stage2_local_envelopes072_131_audit_v1.json`，仅重建72为新72/73连接处必要。然后`python -X utf8 .../review/combine_stage2_local_envelopes_v1.py`，以SHA绑定早期与尾部报告及全部88个当前cache，组合87对结果到stage2_all_local_envelopes_audit_v1.json。代码已保存，当前尾部及组合均未运行。

## 报告字段修复的独立静态审查
实际audit_stage2_report_fix_v1.py，读取修正前备份、实际修正脚本和fitter AST，核对hash及唯一语义变更maxfit order->order_m。命令`python -X utf8 .../review/audit_stage2_report_fix_v1.py`。不执行正式report或模型。

## 2026-11-09原生读取器修正
V1使用不存在的PhysicsFeature.getInt导致编译未生成class（COMSOL仍返回0），失败日志保留；V2改用本项目已验证getString(mg)后数值解析，并检查class实际生成。不改模型/结果。实际执行`python -X utf8 .../review/run_native_stage2_review_v2.py`，成功后`python -X utf8 .../review/audit_stage2_native_endpoints_v2.py`。
全级局部包络已按原策略只计算尾部72-131，再combine绑定早期结果：stage2_all_local_envelopes_audit_v1.json。stage2_delivery_audit_v1.json已实际PASS1590文件6854865373字节。

阶段2最终门槛汇总实际代码finalize_stage2_review_v1.py，组合此前通过的报告/哈希不重复计算。输出stage2_review_summary_v1.json及wiki/STAGE2_REVIEW.md。已实际执行通过10910逐级检查及附加标定/路径/哈希/原生重开/包络，阶段3正式prompt见wiki对应prompts/STAGE3.md。

阶段3像素归属独立重建：audit_stage3_owner_v1.py，NumPy/SciPy同上，4核，无随机数。从stage2原始标定坐标/权重重建零高质心9节点曲线及4704光线管半径，对全4194304像素查询，不读取science/flat；核对stage3几何owner加速算法等价性。实际命令`python -X utf8 .../review/audit_stage3_owner_v1.py`。

阶段3独立数值审查：audit_stage3_numerical_v1.py，NumPy/SciPy、4核。核对88个逐级science/独立flat及总CCD，独立以不同分块和bincount重放44/131两级细积分，独立从ADU反读出后按cal transfer求光谱（不读科学真值），再后验验证S0/RMS/总量、0/.5/1/2线性与解析预算。不重复整个前向或原生求解；输出stage3_numerical_audit_v1.json。实际命令`python -X utf8 .../review/audit_stage3_numerical_v1.py`。

阶段3最终交付绑定audit_stage3_delivery_v1.py：全文件/input/hash/独立审查source身份以及实际执行脚本blind API检查；已有原图视觉核查，生成STAGE3_REVIEW.md。命令`python -X utf8 .../review/audit_stage3_delivery_v1.py`。

## Stage4 independent numerical audit
Actual script audit_stage4_numerical_v1.py; command: `D:/Users/wuxianzhi/anaconda3/python.exe review/audit_stage4_numerical_v1.py` (run from task directory). Python3.12, NumPy/SciPy; fixed deterministic data, no random draw. Reads stage4 sparse forward, CCD, stage3 calibration/flat, old Optiland read-only baseline and truth only for forward/posthoc checks. Outputs review/stage4_numerical_audit_v1.json; status determined after execution. `--finer --suffix v2` adds later .00025/.000125 nm direct CCD inverses without overwriting v1.

Actual stage4 additional commands: `python review/audit_stage4_numerical_v2.py --finer`; `python review/audit_stage4_convergence_v1.py`; `python review/audit_stage4_delivery_v1.py`. All executed and PASS. v2 tag binding preserves v1 script/results. Python/NumPy/SciPy unchanged. Convergence audit rereads adaptive detector transfer, line-integral replacement and posthoc feature metrics. Delivery hash binds current1224files and107 inputs. No additional native ray solves.

## Final native and archive audit (executed)
`python review/run_final_native_review_v1.py --manifest final_manifest.json`: compile4.35s/read13.62s; actual native load of m88 saved solution and400nm config; explicit PASS; source unchanged; no re-solve.
`python review/audit_final_native_endpoints_v1.py` failed only Windows slash-key schema, preserved failure JSON. `python review/audit_final_native_endpoints_v2.py` normalized keys; all5184 source/CCD endpoints PASS.
`python review/audit_final_delivery_v1.py` actually hashed3840 project files8,283,101,434bytes plus118external inputs/reports; no hash/missing/link errors. Initially flagged earlylog filename omission and prior snapshot binding. `python review/audit_final_delivery_v2.py` bound exact old/new native hashes, retained pre-figure snapshot and actual Java-save provenance; PASS. No scientific threshold changes or repeated optical compute.
`python review/finalize_review_v1.py` writes root FINAL_REVIEW/TASK_STATE/sources/log and freezes separate audit manifest. Python3.12.4 NumPy1.26.4 SciPy1.13.1 nativeCOMSOL6.3.0.290 max4cores. Deterministic, no random seed. Executor archive unchanged.
