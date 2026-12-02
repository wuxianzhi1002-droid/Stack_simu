# 阶段3正式执行：阶段2已独立审查通过
任务绑定 TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01；仅阶段3。用户已批准整体实施且审查通过自动继续。执行目录work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage3/，旧Optiland和COMSOL项目以及本线程review/只读。

以已通过的wiki/01_Projects/COMSOL_Optiland_Review_20261107/STAGE2_REVIEW.md和冻结manifest为输入：阶段2的COMSOL原生核（44merged_v1，45v2p3，46–131v4p3）、wavelength_solution.json、冻结处方。不得读取旧Optiland光线端点进行传播，不得复用旧波长解、order_owner、flat或transfer数据。源/物理/探测器参数保持冻结，且每lambda仅分配到一个半开FSR。

完成均匀谱闭环：S0=1.2018309886183792e-12 W/nm，200–600nm内恒定，外部0，无附加谱线。科学积分每FSR按ceil(FSR宽/步长)等分中点，分别0.005nm与0.0025nm，后者为主结果；生成新的独立flat，Sflat=1e-12 W/nm，固定0.005nm。密集样本是PCHIP核插值，不称为COMSOL原生射线。不要启动约7.53亿原生追迹。

1. 保存独立可复现的COMSOL核加载/插值/前向CCD代码及输入hash；保留真实有效状态、像素范围、几何损失，不重归一化丢失权重。科学权重4704条和-15°狭缝只用一次。以原有像素沉积和提取算法为可比基准（读取旧代码可以，旧数据保持只读）；明确是否最近像素/双线性沉积，保持既有方法而非暗改假设。
2. 合成eta=0.25*(1+0.20*cos(2*pi*(lambda_nm-200)/400))只乘一次，不加新Fresnel/吸收；vacuum lambda计算光子能量hc/lambda。CCD2048²、pitch13.5um、QE.8、exposure.1s、gain2e/ADU、bias100ADU、dark.02e/pix/s、read noise3e。主图为无噪声期望，不取整/无随机噪声。输出W/pixel、photoelectrons与含偏置暗电流ADU三个层级，及反读出过程与功率账目。
3. 从阶段2COMSOL几何/独立标定重新生成geometry-only order_owner、pixel-to-lambda transfer以及flat_response。允许冻结extract_spectrum_v7.py纯算法只读导入（hash a66ffa885cfaef9c84fc928a28e85e04aee0d0d8b11c64e72558081b245e7b9f），但给它的是新的COMSOL标定/平场/探测器设置。提取入口仅科学CCD、标定、平场、settings，不能读取科学输入光谱真值或科学射线lambda标签。源真值只在前向与提取结束的验证中使用。不要按源真值调权重、修补bin、平滑残差或调flat。
4. 输出40000个0.01nm单元，全部有效。200.1–599.9nm内段RMS<2%、最大绝对相对误差<5%；全200–600积分功率相对误差<1%。同时报告边缘、逐级、87个FSR接缝、未覆盖/损失/欠溢出，不只给全局平均。0.005science与flat同网格的比例抵消是代数控制，不能替代0.0025science对0.005flat的主验证。
5. 运行输入幅度0、0.5、1、2倍的实际前向/读出/盲提取，检查零偏置扣除和线性。可明确使用可审计的线性单位响应cache，但要实际调用参数化API，不能只缩放已提取答案。报告逐像素/逐bin的偏置和线性残差。
6. 功率/电子/ADU账目：固定均匀源全带输入4.807323954473517e-10W；理想合成eta后未几何裁剪总功率1.2018309886183794e-10W；期望photoelectrons19360503.33180806；全CCDdark8388.608e；含bias/dark总ADU429114845.969904（实际几何损失须另列，不能强制匹配）。需要保存实际数值积分、各级损失与残差。
7. 保存可交付的二维CCD图、lambda-S(W/nm)/lambda-bin_power(W) CSV、均匀谱及残差图、flat图、校正后的2D谱带或分级提取图、settings和机读summary/gates，以及原始frame/calibration/transfer、代码/依赖/执行命令/实际状态/manifest。不要仅发截图。

若门槛失败先诊断并保留失败版本；仅在冻结模型与既有提取假设下修复实现或细化数值。不得放宽阈值、更换处方、从科学真值恢复答案。涉及物理或提取模型假设变更先报告，交本线程判断。阶段3完成后停止，等本线程独立审查，不启动21线阶段4。

更新执行线程TASK_STATE/sources/log。交付报告区分原生追迹与插值条件数，L1运行、限定L2闭环、真实硬件L3和全带0.04nm分辨率不作本阶段结论。

阶段2manifest SHA256 46b4865858539b0186270a230a19999158f207b7f1c5e27fd3603f768719559a；root审查summary位于review/stage2_review_summary_v1.json。root已实际重新打开order88原生模型并验证5184射线。所有88基础/留出/校准以及分段包络/源hash审查通过。不要重复原生追迹。CPU后处理也以4核为上限（如cKDTree workers=4），环境不新增安装。
本轮是阶段3实际实施，不是仅写计划。提交后停止等待root审查。
