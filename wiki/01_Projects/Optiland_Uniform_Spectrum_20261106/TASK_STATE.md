# TASK_STATE — TASK_OPTILAND_UNIFORM_SPECTRUM_20261106_01

## 目标与人工授权
用户要求“如果可以的话均匀输入下再跑一轮”，既有Optiland thread执行，源thread独立审查。source thread01a1a780-3304-7523-92d7-697e2a9909bb；人工turn01a1b142-db48-7900-99c8-9bafe05469a8/userMessage01a1b142-dba5-7181-bce3-d0f7efb47782已read_thread实时核实。

## 当前阶段与运行状态
**本轮完成：限定L2均匀源数值检查及归档通过。** 执行threadlocal/01a1a760-57c7-7fd3-9af7-a5c64904f62b，turn01a1b145-2ae0-76b1-877d-4bdb02d9a3bc已completed，实时状态idle。两侧文档已完成，无待运行科学作业，无远程/GPU/光学优化任务。完成后停止。

## 参数来源与范围
冻结旧光学/标定/像元分配/平场/提取核心v7，复用已核实原生Optiland核，实际重新前向沉积均匀科学CCD。原任务非均匀+21线文件全部保留。
200–600nm恒定S0=1.2018309886183792e−12W/nm、总功率4.807323954473517e−10W，每个0.01nm输入1.2018309886183793e−14W，附加谱线0；eta/QE/曝光/增益等沿用原假设。粗0.005nm、细0.0025nm分别80045/160046积分单元，最终用细网格科学图vs旧独立0.005nm平场。

## 实际结果
40000/40000区间有效。39980内部bin平坦度RMS0.573704%，最大绝对偏差4.993558%（接近5%门槛）；最差m66 RMS1.258142%。恢复总功率480.743067260pW，误差+0.002219907%。87个FSR交接±0.1nm已查，最差387.803810nm/68–67级，max3.827659%。两档像元图相对L1差0.921788%。
原始探测120.183098862pW，photoelectrons19360503.331808，与独立解析预算一致。盲提取CSV复算/0,.5,2倍线性/光子电子ADU单位/理论单箱方差/能量守恒通过独立核验。无信号像元掩模遗漏。4张PNG已实际查看。

## 权威路径与哈希
实现work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/；主数据science_ccd_uniform_step0025.npz与recovered_uniform_step0025.csv；源码render_uniform_ccd.py、extract_uniform_spectrum.py、validate_uniform_results.py、make_uniform_figures.py、finalize_uniform_manifest.py；配置final_config.json；复现REPRODUCE.md；归档final_manifest.json。
主CSV SHA256 a0a75c75692f16da2c07f011c2291d4dc9d9d79cc7cbbeef5e1c1b95d3f681dd；主CCD e68bfc1929104739bec6931913f03ccda87acd57362d24649663c5c0a6b908d1。
新manifest SHA256 72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd；旧manifest39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6保持不变且其引用文件hash全部实查。
审查本目录REVIEW_REPORT.md、HANDOFF.md、INDEPENDENT_BUDGET_v1.md、INDEPENDENT_UNIFORM_REVIEW_v2.md、INDEPENDENT_ARCHIVE_REVIEW_v1.md，保存实际执行代码与输出；源代码均在本地保存。归档347记录/233唯一路径、88原生缓存、5冻结相机关键文件无hash差异。
执行端状态wiki/01_Projects/Optiland_Uniform_Spectrum_Model_20261106/TASK_STATE.md已完成。环境work/06_environment/open_optics_validation_20261001/Scripts/python.exe，Python3.12.4，原生缓存来自Optiland发行0.6.2/模块0.6.1。

## 验证边界及已纠正问题
粗档与flat同采样相消为代数一致性控制，不能冒充独立验证。细网格结果保留真实残差尖点；总量稳定但局部采样敏感性仍在，未做第三档/瞳面/狭缝求积加密，不声称全面收敛。输入均匀无特征，无法测光谱分辨率，未改变旧0.04nm全带目标未通过的结论。
合成η/QE、理想单FSR路由、几何光学、无随机噪声期望帧；非实测绝对功率/相机数据，无波动PSF/真实效率/杂散光/实测校准。理论误差条未包括箱间协方差/系统误差。
审查v1报告自己的renderer哈希读取被访问钩子阻挡，保留中断，v2修正范围后通过，未修改执行端算法。REPRODUCE能量残差单位笔误已修正并重新hash归档，绝对约4.31e−22W，相对约8.96e−13。

## 下一步
本轮完成后停止；进一步数值加密、实测标定或光学性能改进需由用户另行提出。
