# B1独立审查：单λ原生两面grism通过

任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01；只限402.69588141772nm/m61，红臂A60deg/i30deg/g1000mm^-1/q=-1。固定出口由474nm材料指数一次确定，未随科学λ重定位。实际面口径360×360mm、内部参考程350mm；这不是最终加工尺寸或可制造证明。

独立重算输入上游NPZ、两面凸体首次入/出、Snell及切向相位，并逐ray比较执行者native NPZ：7680接受源entry/exit均有效正t，每纤完整源分母1、各面几何权重.4；位置最大差6.83e-13mm、方向1.78e-15。全15360源身份保留，理想入口拒绝人口未复活。详见B1_NATIVE_REVIEW_v1.json、B1_analytic_expected_summary_v1.json；原始NPZ及对照SHA已绑定。

通过限于B1原生局部/数值一致性。总体B未通过：全带/边界源、真实共同瞳、固定CCD、实际F2、上下游实体遮挡、寄生级次、几何线宽及PSF/效率均待后续。旧source_angle_input字段实际为output角，新B1已附乘M的input侧重建，旧原始数据未覆盖。

后续代码必须将native rays.i>0并入good，禁止把native倏逝/TIR在复赋强度时复活；本B1所有q=-1已独立确认可传播，故不影响本次单λ结果。镜/背板等实体风险仍须B2/B3实际审查；不采用旧M1交付。
