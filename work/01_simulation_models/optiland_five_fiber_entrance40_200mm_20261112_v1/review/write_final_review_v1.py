from pathlib import Path
import json
OUT=Path(__file__).resolve().parent;TASK=OUT.parent;ROOT=OUT.parents[3];W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_Entrance40_200mm_Review_20261112'
full=json.loads((OUT/'fullNA_independent_raw_audit_v1.json').read_text());ref=json.loads((OUT/'refinement_independent_raw_audit_v1.json').read_text());na=[x for x in full['rows'] if x['level']==8192];fine=next(x for x in ref['scenes'] if x['level']=='32x4096')
text='''# 200mm入口、五纤M1、40%接受目标：独立最终审查

2026-11-13；TASK_OPTILAND_FIVE_FIBER_ENTRANCE40_200MM_20261112_01。

## 结论

入口几何接受率超过40%的目标通过有限数值验证。Optiland线程实际建立并追迹有限离轴抛物面准直器，镜后光线直接进入冻结后级。五纤完整NA.22均匀辐亮度、完整200µm圆芯、400µm外径、p=.8mm、M=1不变；没有缩芯、降NA、重指向或对幸存光线归一。

当前入口位置与原后级的完整五谱接收不兼容。紫外部分相机返回光束被新增入口OAP截获，中/长波外侧光纤另有CCD越界。入口>40%成立，不等于CCD端全带>40%、五条完整光谱或全带Δλ≤0.04nm成立。

## 处方和尺寸

| 参数 | 本轮实际值 |
|---|---:|
| 入口镜 | 原生有限离轴抛物面反射镜 |
| 母焦距 / 顶点曲率半径 / 圆锥系数 | 75mm / +150mm / −1 |
| 投影圆通光口径 / 离轴量 | 25mm / 25mm |
| 物理源中心到镜片中心参考距离 | 77.0833mm |
| 入口镜片中心到原光栅中心 | 100mm |
| 光源 | 五纤M1、芯200µm、OD400µm、NA.22、p=.8mm；源−15°变换一次 |
| 后级保持 | 光栅50×40、单60°CaF2两面50×40、相机OAP D68/f450、CCD24.192×48.384mm及全部姿态 |

局部母面z=(x²+y²)/300，口径(x−25)²+y²≤12.5²，源中心(0,0,75)mm。全局片心=−100si，顶点再减25ai及625/300·si；源端面法向指向片心。真实f75入口已替代旧f300理想角边界，冻结JSON中旧collimator_f_mm=300只属历史字段。

完整NA8192已采样原生镜后光束均投影在真实倾斜光栅50×40清口径内。含完整400µm源端面圆周、有限镜全口径rim和到实际光栅的对接光束，采样包络约41.20×26.19×116.90mm。建议对接预留100×100×160mm，三轴≤200mm。较早75×60×120mm盒只覆盖到旧输入参考面，不能覆盖全部倾斜光栅对接点。

这是光学支持及空间分配，未建镜架、接头、封闭棱镜侧壁或完整机械CAD，不宣称成品外形通过。

## 接受率与分母

每根完整NA.22光纤输出为分母。均匀辐亮度按cosθdΩ求积；q=(sinθcosφ,sinθsinφ)盘等面积权重均匀；镜面积分使用实际固体角Jacobian。没有再次施加旧3.58%因子，不含真实镀膜/吸收/端面/QE效率或合成η。

| 光纤 | 原生完整NA8192镜接收/% | 扣前级交截后/% | 4096镜点有效入口/% |
|---|---:|---:|---:|
'''
for i in range(5):text+=f"| {i+1} | {na[i]['fraction']*100:.5f} | {na[i]['fraction_after_checked_blocking']*100:.5f} | {fine['effective_front_fraction'][i]*100:.5f} |\n"
text+='''
完整NA2048→8192镜接收最大变化约0.327个百分点，有效入口最大变化约0.467个百分点。4096镜点与完整NA8192有效入口最大差约0.208个百分点，40%目标仍有超过12个百分点裕量。局部1024→4096镜点的CCD完整源比例最大变化约0.150个百分点；这是6个指定条件的有限一致性，非全带连续采样收敛。

前级棱镜交截的光线被排除出预定路径并保留损失，不当作空气中直行；未额外追其折射或鬼像。完整400µm端面盘未见返回穿过，纤套和支架尚未验证。

## 后级失败证据

32core×4096mirror高密原始光线的两类失败已独立分解：

- 200nm Fiber4/5、m130低端200.588177nm Fiber3/4/5：大量相机出射本可投影到CCD内，却在相机→CCD段被新增入口OAP截获。例：m130低端中心纤Fiber3的相机功率、CCD内投影、入口OAP回程截获均为完整源0.524132962，最终CCD为0。不能归因于CCD小。
- 400nm Fiber5：CCD投影u约−15.115至−13.560mm，超过固定半宽12.096mm，CCD为0。
- 599.9nm Fiber1：u约15.471至17.087mm，同样越界；588.241734nm Fiber4/5也有明确越界。

全88级32core×48mirror、每级3波长粗网格漏掉边缘前级约1.2个百分点交截。五纤带平均CCD完整源比例约39.40/48.35/53.20/47.69/39.60%只作结构诊断，不当收敛效率，不以标量缩放修补CCD分布。每纤264节点中的零接收节点数为63/10/1/19/67，代表高密样本仍保持缺失。

新焦距较旧300mm短4倍，同样芯径/阵列产生更大角视场。本轮无PSF、Huygens/FFT、波前、完整盲提取或五路完整λ–power交付，不能宣称0.04nm达标。

## 执行数量及验证等级

| 已核对部分 | 原生历程 |
|---|---:|
| 全NA两档、五纤32芯点 | 1,638,400 |
| 全88级3波长后级 | 2,027,520 |
| 四连通pilot后级 | 30,720 |
| 初始32×48前端场景 | 7,680 |
| 4档局部前端场景 | 872,960 |
| 4档×6条件局部后级 | 5,237,760 |

不含临时单光线控制/早期console试探；v2元数据修复、复制及解析基准不计新原生光线。后级复用对应原生前端，不把前端重复计算88次。

本线程读取完整NA10个raw、全部88级raw、4档场景和24例局部raw，独立核对源/标签/λ/权重、解析母面命中与反射、矢量光栅、Snell关系、相机母面、CCD边界和失效后无复活；代表反射残差约1e−15。本线程没有新增原生光线。

旧coarse入口OAP遮挡函数缺少负判别式guard；独立确认未影响任何正权光线，新局部函数已修复，无须全88级重追。完整NA v1的32元素fiber_id已在v2补为逐ray；局部scene v1镜点辅助坐标tile形状已在v2修复。旧件及superseded说明保留，修标签不重追光学。

L1实际执行完成；入口有限L2与适用的局部/矢量物理一致性通过。全带光路兼容失败；连续采样、真实效率、机械CAD、PSF、分辨率及五谱提取无L3结论。

## 文件与复现

任务根：work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1/。dispatch为冻结输入及任务prompt；executor为实际原生代码/模型配置/raw/表/日志；review为本线程实际审查代码、REPRODUCE.md和独立结果。

关键独立证据在review/：fullNA_independent_raw_audit_v1.json、coarse_downstream_independent_audit_v1.json、refinement_independent_raw_audit_v1.json、zero_CCD_diagnosis_v2.json、actual_grating_entrance_envelope_v1.json；图为entrance75_independent_review_v3.png。完整源/后级/加密各自的原始哈希已记录。

## 任务身份恢复记录

执行端归档时因上下文恢复误转旧M1归档，已立即纠正。旧work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/executor/新增5个辅助归档件，未删除或回滚。本线程独立重查旧manifest全部353原文件，大小/SHA保持一致；本轮数据不受影响。新增件逐一见review/task_scope_recovery_audit_v1.json；旧25,651,200不能算入本任务。

## 最终清单

执行端清单的最终独立检查另记review/final_manifest_independent_audit_v1.json，仅在实际核验后生成。此处不提前声称该项通过；任务不启动新优化。
'''
(W/'FINAL_REVIEW.md').write_text(text,encoding='utf8');print('Independent scientific review saved')
