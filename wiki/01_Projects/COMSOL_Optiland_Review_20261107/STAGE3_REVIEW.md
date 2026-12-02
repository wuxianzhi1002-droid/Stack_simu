# 阶段3独立审查：通过（限定L2）

任务TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01；2026-11-09。read_thread交付turn01a1bbf0-a28c-7c23-837d-491af580dc90。

从COMSOL已验证PCHIP核重新积分科学.005/.0025nm；固定Sflat=1e-12W/nm独立入口单独前向，flat.005nm。无新增原生追迹。

独立从实际ADU反读出并仅以calibration/flat/settings做稀疏逆运算，40000单元全有效；39980内段RMS=0.573708107%，max=4.99355778%，全带积分相对误差=0.00221992033%。均过原门槛，max接近5%须保留原始残差。

全4194304像素归属从stage2原始标定/几何独立重算，与candidate加速实现完全相同（413986拥有像素）。全部逐级科学数据无未归属/错级电子；不同分块/bincount独立重放44与131级细网格前向，与保存结果一致。

功率/光子能量/QE/曝光/暗电流/增益/偏置与独立解析预算吻合；0/.5/1/2幅度实际经过线性响应缓存、ADU读出与盲提取。未利用科学真值修正输出；S0仅后验比较。

几何、波长解、owner、transfer和flat均使用本轮COMSOL数据；提取纯算法v7只读共享。初始44/45级粗电子数组缺失，原v1保留并仅补粗电子到v2；科学细网格未重算/改动。初始源版本有如实标明的重建记录，最终实际版本和补齐代码均保存。

交付576文件55419746字节及所有输入hash通过，manifest SHA 9b15efb477f3bb0733f78d4c85502304175bdb433a9ebe83494f474ee033bda2。科学CCD和恢复残差图已实际视觉核查。

这是冻结几何/合成响应/固定求积的限定L2闭环，不是硬件定标、波光学或分辨率证明。2D flat-normalized图仍为原CCD坐标的平场归一视图，不是已展开的λ坐标图。阶段4应提供分级/局部细λ提取。

实际审查代码audit_stage3_owner_v1.py、audit_stage3_numerical_v1.py、audit_stage3_delivery_v1.py；机读报告在work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/review/，命令及依赖见REPRODUCE.md。阶段3允许进入4。
