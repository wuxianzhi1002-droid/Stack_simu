# TASK_STATE — TASK_OPTILAND_SPECTRUM_CLOSED_LOOP_20261106_01

## 目标与完成状态
在冻结 Optiland 相机处方上完成已知合成输入谱 → 合成单张 CCD → 平场响应 → 盲二维标定提取 → 恢复输入等效光谱闭环。**闭环数值验证完成，L2 合成辐射/谱线闭环通过。结果是模型合成，不是相机实测。**

## 最终权威版本
- Science/flat frame tag: `phys_v2step002g64`，连续谱步长0.005nm、窄线Gauss积分64点。
- Extractor tag: `phys_v2step002g64_geometryonly_finalv12`；extractor v7 / extraction driver v12。
- Results: `validation_spectrum_phys_v2step002g64_geometryonly_finalv12.json`, `extraction_summary_phys_v2step002g64_geometryonly_finalv12.json`, `recovered_spectrum_phys_v2step002g64_geometryonly_finalv12.csv`.
- Config/reproduction/archive: `final_config.json`, `REPRODUCE_FINAL.md`, `native_anchor_manifest.json`, `final_summary.json`, `final_manifest.json`.

## 已验证结果
- 200–600nm，40,000个0.01nm输出箱全部有效。总恢复等效输入功率相对误差−1.8930e−7；连续谱相对误差RMS 2.4134e−6。
- 最坏孤立线面积误差0.427738%；最坏边界线面积误差0.556707%；孤立线最大线心误差0.000432357nm。
- 标定88级，三阶二维波长映射；留出最坏RMS1.9803e−7nm，最大绝对误差4.1694e−7nm。几何锚点插值最大误差0.00212245px。
- 几何独立ownership掩模413,986像素；science/flat活动像元均有唯一所有级次。提取器盲接口线性与零输入检查通过。
- 诊断：0.04nm合成双线仍为一个峰；0.10nm双线为两个峰。它不是0.02/0.04nm仪器分辨率验收。

## 数值加密与掩模口径
连续谱步长0.01→0.005nm、窄线积分32→64点的最终结果见 `final_summary.json`。0.05nm粗步长因4,757个平场无响应箱被拒绝。连续谱验证及独立诊断采用“特征窗口与输出bin有任意正重叠即屏蔽”的一致保守口径：39,234个连续谱bin有效，746个排除；诊断脚本更早的bin中心口径39,250不是最终验收值。无狭缝/瞳面求积加密，不宣称光学核完整收敛。

## 边界与待解决科研问题
- 通过级别仅为L2合成辐射/谱提取数值闭环；不是相机实测、真实QE/效率标定或L3科学有效性。
- 仅几何光线足迹和像元面积映射，没有Huygens/FFT衍射PSF；采用理想单FSR路由，没有物理多级次泄漏、效率及串扰资格。
- 0.04nm双线未分开；不能声称全带0.02nm或0.04nm分辨率达标。
- 本阶段收尾完成，暂无本阶段待办；后续若要验证硬件分辨率需新的衍射与实测响应建模/授权，不自动启动。

## 关键文档
- 绑定方案：`wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/HANDOFF.md`
- 独立审查：`wiki/01_Projects/Optiland_Spectrum_Closed_Loop_20261106/REVIEW_REPORT.md` 与 `INDEPENDENT_DIAGNOSTICS_REVIEW_v1.md`
- 复现：`work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/REPRODUCE_FINAL.md`
