---
type: experiment
status: draft
created: 2026-10-09
updated: 2026-10-10
sources:
  - ../../work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py
  - ../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/progress.json
tags:
  - multi-roi
  - continuous-fullband
  - known-film-inversion
---

# 五ROI已知膜层：连续200–600 nm反演任务

## 当前状态

2026-10-09已实际启动，643个空间节点及连续全波段五ROI观测已生成；随后缓存索引错误导致停止。2026-10-10按用户要求修正后恢复，复用原观测和全部节点，当前进入数值检查与后续反演流程，**不是已经完成反演**。上一轮三窗口结果保留，不冒充本轮全谱结果。最新阶段以progress.json为准。

本页记录启动配置；最终结果由程序完成后另行生成[[OpenSource_MultiROI_KnownFilm_FullBand_Results_20261009]]，该页在计算结束前不存在。应以结果目录内summary.json及progress.json的completed状态判断任务完成，不能仅看启动命令是否成功。

## 1. 本轮与上一轮的区别

| 项目 | 上一轮 | 本轮 |
|---|---|---|
| 正式拟合波段 | 三个分离的2 nm窗口 | 连续200–600 nm全部数据 |
| 输出采样 | 0.04 nm | 0.02 nm，与此前全谱统计采样口径对齐 |
| 每ROI数据点 | 153 | 20,001 |
| 内部仪器轴（用于ILS积分） | 0.002 nm | 保持0.002 nm |
| ILS | 严格FWHM0.02 nm | 保持原严格ILS、source/QE及参考归一化 |
| 几何谱节点 | 每窗口7个 | 连续643个，含边缘余量，间隔0.625 nm |
| 最终残差和候选排序 | 三窗口 | 连续全谱，不用三窗口替代 |

**波段与采样对齐，不等于完成此前的噪声统计复现。** 本轮仍为一个无噪声已知膜层案例；尚不包含Monte Carlo、实际共同标定误差或统计测角精度。

## 2. 保持的物理口径

- 已知膜层HSQ/PSS/SOC/TiO₂=30/10/40/40 nm，Cu基底；材料和RF接口采用原模型。
- 生成L₀=100.173 μm、βx=0.0011°、βy=−0.0007°；三个未知量只在生成与事后误差评价中使用真值，不把真值/上一轮拟合结果作为主搜索初值。
- L(x,y)=L₀+x tanβx+y tanβy，各ROI局部间隙不同；β为wafer相对RF的斜率角，不是照明名义入射角0.1°。
- 五ROI中心为C、X±250 μm、Y±250 μm，各直径200 μm；1 mm硬边照明，NA0.0125、理想返回成像、零离焦。
- N512/W1.6 mm；pupil128×512，ROI24×96；prompt+12次wafer返回，实际矢量空间场与法向能流观测。
- bounds：L₀∈[95,105] μm，βx、βy各∈[−0.005°,0.005°]。

manifest/generation中的configuration字段是通用参数模板，实际候选几何由各候选parameters覆盖；生成几何以generation.json的truth_parameters以及对应节点目录configuration.json为准。

## 3. 执行流程与放行条件

1. 实际生成643个几何节点的完整返回场与五ROI能流Gram；逐节点保存，断点恢复只读取完全相同配置的已有节点。
2. 对连续内部波长恢复当前材料系数和腔载波，再施加原source/QE、严格ILS，输出五条完整200–600 nm光谱。
3. 检查谱节点留出、N512→1024以及pupil/ROI积分加密。任何检查超过2×10⁻⁵则记录失败，不启动反演。该门槛是数值门槛，不是噪声σ。
4. 对全部20,001点执行近似模型候选搜索：L全bounds上501点粗扫描及14个非真值初值局部搜索。不是从上一轮恢复参数出发。
5. 最佳候选在连续全波段空间模型中复核、缺陷修正迭代；每次候选几何重新计算完整643节点，近似模型只用于搜索和近似Jacobian。
6. 固定粗扫描L、已知正确L的oracle对照分别在全谱计算；两个竞争候选亦进行全谱空间评估，保存整段残差。
7. 保存summary、残差图及独立结果报告；核对原三窗口代码和网页forward/接收代码哈希未变。

这仍是有限近似搜索加实际空间残差迭代，不是精确空间模型的穷尽全局搜索；竞争候选点评估不等于排除所有盆地。数值加密只是明确波长的抽查，不保证所有W/边界/多程截断已收敛。

## 4. 耗时、恢复与交付

前5节点实测平均约7.9 s/新节点，仅据此估计一次完整候选空间计算约1小时量级；初始化、全谱近似搜索、迭代、对照及竞争解评估另计，总流程预计数小时。速度受其他运行任务影响，不是标准性能基准。

- [实际进度](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/progress.json)
- [执行日志](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/run.log)
- [输入及代码哈希](../../work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/manifest.json)
- 结果目录：`work/04_results_and_datasets/multi_roi_known_film_fullband_20261009_run01/`。
- 代码：`work/02_analysis_code/multi_roi_known_film_fullband_20261009/run.py`及`report.py`。
- 使用现有隔离环境`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`执行run.py。相同配置重新运行可恢复节点；如果参数/保护代码或runner改变，manifest检查会拒绝混用结果，需独立新版本目录。

本轮没有改动网页、上一轮反演或用户旧任务；未启动GPU迁移。严格全谱重建按2048内部波长分块，避免一次创建完整多GB Gram张量，不改变仪器积分或拟合波段。

分块实现已用上一轮200–202 nm缓存几何做独立计算回归：127点测试分块与整段张量重建的原始R及严格仪器输出最大差均为0，输出0.02 nm时共101点。证据为结果目录`blocked_reconstruction_smoke.json`。这是计算实现回归，不是本轮连续全谱物理验证通过。

## 5. 2026-10-10缓存错误修正与恢复

- 原任务于2026-10-09 23:37:56在数值检查入口停止：生成缓存用200.0/600.0，检查用200/600；JSON序列化形式不同导致两套哈希。不是场计算失效，也不是收敛门槛失败。
- 统一缓存配置的start_nm/stop_nm为float，保留已有`d1495f14e3eaf1ce1fac`缓存身份。物理参数、材料、空间方程、严格ILS、波段和采样均不变；没有调低检查门槛。
- `verify_cache_fix_20261010.py`实际验证：整数/浮点的缓存key一致；不同几何/膜厚仍有不同key；643节点完整；恢复观测与原观测逐元素完全一致，全部有限；原节点、观测、生成元数据及manifest的SHA256未改变。
- 原runner保存为`run_before_cache_fix_20261010.py`，原失败状态保存为`progress_failed_20261009.json`，原manifest不覆盖。`cache_index_repair_20261010.json`单独记录新旧runner哈希及验证证据；恢复只允许这次经验证的runner变更，物理配置或保护代码变化仍拒绝混用缓存。
- 恢复日志明确出现`CACHE HIT generate_truth_fullband ... no new spatial nodes`及`REUSE observations.npz; original file preserved`，随后进入numerical_gate。数值检查通过后才进入全波段拟合。
- 恢复后的全波段数值抽查已实际完成：最大单色R差2.36954×10⁻⁶，小于2×10⁻⁵门槛，`numerical_gate.json`记录passed=true。已进入全波段501点近似候选搜索；这不是最终反演完成或实验精度认证。
- 本节记录实际修复与恢复，不预先宣称全波段反演完成或最终精度通过。

## 6. 2026-10-10再次启动反演

上次恢复的日志停止于12:25:40，进程已消失，无Python异常堆栈；查询退出时段的Windows Application/System日志未取得对应崩溃或资源不足证据，具体退出原因未确证。日志中的拟合success=False仅为次数上限，不是搜索代码的退出条件。

虽然日志记录501点粗扫描完成，但`global_profile.npz`和`search.json`要等全部初值拟合完成才写入，实际均未保存；不能声称该阶段能完全断点恢复。

按用户授权，于14:38左右再次启动。此次仅增加独立后台启动器`launch_restart_20261010.py`，由独立监督进程启动原run.py；run.py的SHA256仍为修复后`07ca2093f407020c41f7dc3cbf831f37843f9c5878889f6b8c9332fb7e9b1164`。未更改原物理模型、正式采样、候选搜索设置或数值门槛。

- 实际日志出现原观测缓存命中、原observations保留及新的`PROXY GLOBAL 0 of 501`；由于旧搜索没有落盘，候选搜索重新执行。
- 独立监督器写入`launcher_restart_20261010T143841.json`、stdout/stderr日志；每30秒更新心跳，结束后记录退出码和十六进制退出码，便于后续区分正常退出与外部/原生中断。
- 原643节点及完整观测不重算，已通过的numerical_gate复用；退出前未完成的搜索结果不作为已认证结果。
- 已恢复每30分钟的完成后报告跟进；进程异常时仍按约定报告并暂停，不擅自降低门槛或重复重启。
