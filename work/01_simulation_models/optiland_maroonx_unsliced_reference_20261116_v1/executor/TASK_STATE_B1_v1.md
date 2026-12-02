# TASK_STATE_B1_v1

任务 ID：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01
阶段：B1 单波长原生 CaF2 grism continuation。
状态：B1_READY，等待父线程独立审查。

复用已审查上游raw `results/stageB_upstream_lambda402.696_v3.npz`，未重跑上游。单波长402.69588141772nm、m=61；固定两面CaF2 surface grism，60°顶角、30°参考入射、1000 lines/mm、q=-1。C1来自固定几何参考；C2由474nm Corning Sellmeier参考折射方向沿内部350mm光程一次设定，不随仿真波长移动。

实际完成：15360条全源记录（7680接受、7680拒绝）经Optiland 0.6.2续追入口与出口。拒绝人口、IDs、权重、源与逐面p/d/valid、局部交点和t均保存。每纤完整源权重1，接受/出口权重0.4；两面所有接受光线正t且通过实际360×360 mm方形面口径。入口Snell和出口相位切向残差约1e-15；与独立解析轨迹位置最大差6.82e-13mm、方向最大差1.78e-15。父线程独立凸体半空间审计通过。

旧输入角度字段误命名：上游 `source_angle_input_sine_xy` 实际存输出侧正弦；恢复入口源侧需乘冻结relay_M=3.342262706610598。原始NPZ不变。

限制：仅一个波长、一个红臂级次和grism两面连接；未做全波段、CCD、真实F2、光学效率或分辨率判定。native phase效率1仅为分支追迹记账。后续多q分支需将native `rays.i>0`纳入有效性，避免复活倏逝/TIR；本q=-1样本独立确认7680条均可传播，此限制不影响本B1结果。交付后停止等父线程审查。
