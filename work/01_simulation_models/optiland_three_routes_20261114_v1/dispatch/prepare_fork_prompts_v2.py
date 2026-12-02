from pathlib import Path
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch'
note='''# 统一源复用及计数规则

母线程32芯节点×48镜面节点是对f75/D25入口接受域做带Jacobian权重的求积，不是整个NA0.22输出锥的完整人口；其权重之和约为入口接受率，而非1。完整物理输入分母仍为每根纤维1，旧完整NA验证作为补充证据。不得把这些已接受光线重新归一为整根纤维输入。

候选若改变准直器焦距、口径、姿态或插入切分/重排光学，必须在原始200µm全芯/NA0.22输出定义下重新产生相应入口求积与Jacobian/权重，并单独核算未进入新入口的光。不能只将母线程已接受出射光线换个方向继续传播后宣称实现候选入口全NA效率。可采用物理全NA方向网格或有正确Jacobian和NA裁切的孔径重要性求积；两者均需要独立接受率/能量对照。源坐标ID、切片ID、原始权重及丢失原因需可追溯，切分须保存相空间和通量，不能靠人造焦面移位或无物理光学的坐标映射通过。

1496×7680=11489280是17波长×88级基线的正式条件数，按实际检查点计数。所有额外pilot、guard、加密、虚拟无截光诊断均单列，不能重复累计相同已保存原生追迹；几何计算、插值节点或图点也不记作原生追迹。guard是边界支撑不是功率样本，其数量比例不能当效率。再次运行前核对实际live进程/日志/输入哈希，不能仅因观测超时而重复启动。

本规则不改变用户指标，只澄清统一源基线与候选重新设计的物理接口。A2=27µm净空、A4Δλ≤0.04nm及150mm元件尺寸均已确认，无待填写门槛。
'''
(D/'COMMON_REUSE_AND_COUNTING_v1.md').write_text(note,encoding='utf8')
for route in 'ABC':
 base=(D/f'FORK_{route}_PROMPT_v1.md').read_text(encoding='utf8')
 addition='\n补充共同阅读：dispatch/COMMON_REUSE_AND_COUNTING_v1.md，尤其入口改变后不得沿用f75已接受瞳人口重归一。'
 if route=='A':addition+='\n另读dispatch/CROSS_GRATING_ALIAS_NOTE_v1.md；其22组双光栅几何别名是设计守卫，需在你的原生模型中验证相关寄生级次与效率，不得将该解析守卫称为你已完成的原生候选。'
 addition+='\n任务身份自检：你继承的是母线程历史，不是继续其中旧M1固定尺寸任务。若内部已有旧active goal/continuation指向旧目录，请先核实并明确纠偏，不得将旧M1归档冒充新路线结果，也不得为绕过状态而虚假声明旧goal完成。当前唯一工作范围为本路线新目录及本合同。\n'
 (D/f'FORK_{route}_PROMPT_v2.md').write_text(base+addition,encoding='utf8')
print('Saved v2 fork prompts with full-source counting and identity checks; not yet dispatched.')
