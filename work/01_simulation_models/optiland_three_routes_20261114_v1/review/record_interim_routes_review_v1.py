from pathlib import Path
import json,datetime
b=Path('work/01_simulation_models/optiland_three_routes_20261114_v1');w=Path('wiki/01_Projects/Optiland_Three_Routes_Review_20261114')
s='''# 三路线中间审查 v1

任务：TASK_OPTILAND_THREE_ROUTES_20261114_01。A2完整像包络净空≥2像元，A4全带Δλ≤0.04 nm；全部目标仍未完成。

## 实际证据

- A：v6、25线/mm、q=0/+1/+2各1496条件、11,489,280光线历史已落盘。独立重读三份完整汇总，各抽4级中点raw，共12份；核对SHA、权重非负/不增长、活动段正向及方向单位化。详见review/interim_routes_native_review_v1.json。此为有限原生几何证据；不是多级次串扰、连续包络、效率或分辨率通过。
- B：全带1628分支条件、12,503,040历史及全局遮挡审计已保存。发现遮挡overlay的loss_stage解释与切零索引差一，抽查MID m56 wl00共6448权重单元不同，CCD权重和由.09631589796变为按其定义应有的0。该数字仅证明索引不一致，物理交点仍需有效段/正向检查。限定修正已派发，不接受未叠加有效遮挡的CCD统计。
- C：此前6切片坐标映射不是物理切分器；150mm面/旧45mm内路程的棱镜原型含逆向传播，已拒绝。完整光纤重排原型声明pitch .45mm但旧中心坐标乘法产生.36mm、低于.4mm外径，已要求修正。独立给出132×10×10mm、输出pitch .45mm的机械中心线候选，见review/route_C_proposed_fiber_routing_bound_v1.md；最小包层间净空下界48.869µm、弯曲半径下界1800.834mm，只是几何界，未证明UV传输、FRD和整机性能。

## 任务身份问题

A/C新路线已产生新文件，但随后最终回复回退到旧M1任务，C再次说任务范围是旧M1。B的最新进度也引用旧归档。协调拒收这些回复，重新明确当前路线ID、限定新目录，并要求先保存TASK_STATE再继续实际检查点。没有新增空白线程或替换fork；使用原A/B/C。旧M1中出现审计附加文件的写入证据，不能笼统声称旧目录完全未写入；目前仅核查到归档/审计活动，不能据此推断原始raw修改，保留现状不删除。

## 验证与下一步

本轮独立审查代码实际执行（L1），部分有限几何接口一致性；没有A1–A7系统通过。待A/B/C完整交付及限定纠正后逐项审查，之后才允许母线程汇总。不可把失败原型泛化为整条技术路线不可能。
'''
(w/'INTERIM_ROUTES_REVIEW_v1.md').write_text(s,encoding='utf-8')
with (b/'review/REPRODUCE.md').open('a',encoding='utf-8') as f:f.write('''\n\n2026-11-15中间审查补充：independent_channel_slice_budget_v1.py及refine_channel_slice_budget_v1.py生成v2近轴预算，采用条带完整支持宽度纠正FWHM/N假设；仅示例包装，不是原生候选/普遍下界。route_A_initial_pose_precheck_v1.py检查早期固定旧相机姿态不可满足衍射向量；route_C_initial_geometry_precheck_v1.py检查早期150mm棱镜与45mm内段逆向问题；均不代表当前修正版或整条路线不可行。route_C_proposed_fiber_routing_bound_v1.py保存实际几何中心线和净空/曲率界，不是导波损耗解。audit_interim_routes_native_v1.py实际读取三组A汇总并抽12raw，核对B一个overlay索引；输出interim_routes_native_review_v1.json含输入SHA。全部命令使用本页同解释器，NumPy/SciPy/threadpoolctl及Optiland依赖，不修改候选raw。此前“仍待fork”及“guard待核验”为历史状态，现已完成冻结和fork，最新事实见wiki TASK_STATE和INTERIM_ROUTES_REVIEW_v1.md。\n''')
with (w/'sources.md').open('a',encoding='utf-8') as f:f.write('\n- work/01_simulation_models/optiland_three_routes_20261114_v1/review/interim_routes_native_review_v1.json：实际A12raw抽查、B遮挡索引实证及输入SHA。\n- 同review/route_C_proposed_fiber_routing_bound_v1.py/.json/.md和中心线npz：独立物理重排几何候选，仅机械界。\n- 同review/independent_channel_slice_budget_v2.json/.md：近轴条带支持宽度预算，非实际器件验证。\n')
with (w/'log.md').open('a',encoding='utf-8') as f:f.write('\n2026-11-15：独立审查A原生q0/+1/+2完整汇总及12raw；B全局遮挡overlay索引实证失败并派发限定修正；C机械重排几何建议和pitch错误纠正已发送。发现三路线继承旧M1任务的恢复串线，拒收旧结果并重申新任务，各路线仍未正式通过，不启动最终母汇总。\n')
with (w/'TASK_STATE.md').open('a',encoding='utf-8') as f:f.write('\n\n2026-11-15当前更新（覆盖前述运行状态快照）：见INTERIM_ROUTES_REVIEW_v1.md。A已完成q0/+1/+2各1496条件；B1628分支条件已保存但遮挡overlay需修正；C须纠正真实完整光纤输出间距和物理几何。A/C已启动新的纠偏turn（仍同fork线程），B最新明确新任务消息待处理；旧M1最终回复被拒收，不能算路线交付。完整目标active。\n')
print('saved interim review and reproducibility/state/source/log updates')
