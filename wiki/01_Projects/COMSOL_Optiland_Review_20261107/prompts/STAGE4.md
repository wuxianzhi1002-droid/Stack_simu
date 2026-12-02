# 阶段4正式执行：阶段3已独立审查通过
任务TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01。只执行阶段4，输出work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/stage4/。COMSOL原生核/波长标定/geometry owner/平场采用已经审查通过的阶段2/3冻结版本。旧项目只读，不覆盖任何旧文件，本线程review/只读。

按原Optiland冻结输入重放连续背景及21条线。原项目work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/final_config.json、truth_lines_phys_v2step002g64.csv、实际生成源代码及manifest是冻结依据，必须读取核对hash，不能按摘要重建略有变化的源。14孤立、两组双线4成员、3FSR边界线共21条，Gaussian本征FWHM.006nm，保持各线功率、continuum公式和唯一路由。连续部分积分以已验证的步长为基础，谱线Gauss64为已冻结基准，并对有影响的线积分做数值收敛检查，原版本保留。

生成实际二维CCD(W/pixel、电子数、ADU)，只施加一次冻结eta，使用独立COMSOL标定/flat。盲提取入口只接收科学CCD、标定/transfer、flat_response、detector/settings。科学真值或线标签只能在前向和提取后的验证模块读取；不得用于修改提取答案、调整order归属或按线心重映射。

主输出仍40000个.01nm bins的lambda-S(W/nm)及bin_power(W)，同时对孤立线/边界线/双线局部窗口以.001nm输出加密，必要时.0005nm检验线宽/线心/峰谷收敛。局部细提取要重新按相同面积算法生成transfer和flat_response，不能对.01nm结果插值后声称.001nm分辨率。科学CCD不随输出bin变更而重渲染，除非积分收敛确有需要。

量化验收：孤立线积分功率误差<2%，FSR边界线<5%，全带总功率误差<1%；线心误差<=max(.002nm,.1FWHM)。采用冻结Optiland最终feature windows/线心/半高插值算法作可比基准，验证阶段可读取源真值作预算/误差，提取过程不可。若相邻特征重叠不能独立积分，明确报告耦合及同方法窗口限制，不能假装完美去混叠。

同方法比较COMSOL与Optiland线宽，目标相对差<=5%。旧Optiland.01nm输出不能直接与COMSOL.001nm输出比较后归因求解器；必要时在当前新stage4目录对旧Optiland只读CCD/flat/calibration，按相同fine transfer算法重新提取，保存新比较代码/结果，不改旧工程、不重求解未变化光学。对.04nm(588.60/588.64)及.10nm(589.10/589.20)两组，报告实际峰数、峰间谷/峰比、(峰-谷)/峰定义、分离结论及输出bin敏感性。不得预设.04nm双线可分开；当前长波几何展宽~.068nm的限制应如实复现。

保存全部实际代码、依赖、命令、输入/输出hash、原始CCD/光谱CSV/线指标/校正2D/局部线形图/summary/gates/复现说明及manifest，更新TASK_STATE/sources/log。结果仅冻结几何与合成响应的L2闭环；不代表波光学/真实衍射效率/硬件功率L3或全带.04nm达标。若门槛未过，保留失败版本并诊断实现/数值；不放宽门槛或修改冻结物理/用真值回填。完成本阶段后停止，等待本线程审查，不启动最终归档阶段5。

已通过root审查wiki/01_Projects/COMSOL_Optiland_Review_20261107/STAGE3_REVIEW.md；stage3_manifest_v1.json SHA256 9b15efb477f3bb0733f78d4c85502304175bdb433a9ebe83494f474ee033bda2。owner全CCD独立验证、CCD账目、盲稀疏逆运算、线性与输入/文件SHA已通过；主均匀谱RMS0.573708%、max4.993558%、全带总量误差0.00221992%。使用已冻结独立flat，不变更旧结果。本轮实际执行4，最多4CPU核，不新增环境、不原生重算光学核。
原stage3 flat_corrected_2d仍是CCD坐标平场归一，不是λ展开；阶段4请另外输出按级次提取后的二维谱或局部λ展开图以呈现波长校正。实际phase4局部fine transfer可对旧Optiland只读CCD作同方法benchmark，不得复制旧校准到COMSOL支路。
