# B3a独立审查：两臂完整束有限子项通过

任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01，2026-11-17。

正式pilot：蓝274.452663995nm/m90、红450.706668395nm/m55，各q=-1和q=0，共4例、93780条源记录历史，每例23445记录，其中接受科学源7680、零权重control8085均通过三面native交互；每纤完整分母1，最后几何有效权重0.4，60%拒绝人口保持无效。

父线程实际执行review/audit_B3_native_raw_v1.py，绑定B2原始ID、权重、输入p/d和输入文件hash；逐例独立重算native薄分色面反射/透射、两面Snell、出口q相位/正向与单位向量；检查所有声明的上游背板和两个玻璃凸体，非预期实体占用为零。正式4例及额外anchor300/500各q=-1/0的探索4例均通过有限子项，可在后续批量中引用复用，不重复追迹。

交付manifest_B3a_v1.json的27项大小/hash独立校验通过。实际成功执行代码冻结为executor/b3/run_b3a_native_frozen_v2.py，SHA256=4d3613fae66f8840b0878a8671f45e304dc64d4febb8627a79adc9757a27305c。执行线程曾在v1原名中修改调用/统计/选例，冻结副本保留当前可复现版本；旧探索raw只按已独立验证的光学字段复用，不声称不存在历史源版本覆盖问题。

判断：B3a有限native组件/输入/实体子项通过，允许B3b扩展39个case-arm及传播q枚举。整体B尚未通过，B4相机/CCD与C未开始。不能从这四例宣布全带/完整角向采样收敛或谱线分离通过。

边界：理想薄分色面是几何参考，镀膜、基底、效率unknown；q分支的phase efficiency=1仅为几何记账。q=0和q=-1都传播并不等于真实串扰或真实零串扰；未做CCD可达性或物理效率。入口40%亦不是系统绝对光学通量。

证据：review/B3a_formal_native_raw_audit_v1.json、B3a_exploratory_native_raw_audit_v1.json、B3a_manifest_audit_v1.json；executor/b3/REPRODUCE_B3a.md及模型/原始数据。
