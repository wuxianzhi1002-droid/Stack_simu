# 冻结归档维护记录（2026-11-18）

本文件保存本次实际执行的管理脚本；只更新wiki Markdown，不加载或运行仿真代码。依赖Python标准库；仓库根执行；无随机数。脚本内原始哈希检查为读取验证，不授权科研重跑。执行前先确认本轮用户授权；原始work资料不写入。

```python

from pathlib import Path
import json,hashlib,re
ROOT=Path.cwd();T=ROOT/'work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1';W=ROOT/'wiki/01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,s):
    assert p.is_relative_to(ROOT/'wiki') and p.suffix=='.md'
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def append(p,heading,content):
    old=p.read_text(encoding='utf-8-sig')
    if heading not in old:write(p,old.rstrip()+'\n\n'+heading+'\n\n'+content.rstrip()+'\n')
def date(p):
    old=p.read_text(encoding='utf-8-sig');new=re.sub(r'(?m)^updated: \d{4}-\d{2}-\d{2}$','updated: 2026-11-18',old,count=1)
    if old!=new:write(p,new)
final=read(T/'review/final_reference_audit_manifest_v1.json')
assert not final['instrument_qualified'] and not final['reference_resolution_requirement_met']
assert all(sha(T/x['path'])==x['sha256'] for x in final['files'])
line=read(T/'review/C2c_red_local_sampling_review_v1.json');assert line['two_successive_source_refinements_passed'] and line['two_successive_angle_refinements_passed']
ci=read(T/'executor/c1b_post/results/C1b_post_case_index_v1.json')['cases'];assert len(ci)==1445 and len(set(c['order'] for c in ci))==83
layout=read(T/'review/layout_export_20261118_v1/export_manifest.json')
assert all(sha(ROOT/p)==h for p,h in layout['inputs_sha256'].items())
assert all(sha(T/'review/layout_export_20261118_v1'/p)==h for p,h in layout['outputs'].items())
interactive=read(T/'review/interactive_layout_20261118_v1/delivery_checks.json')
assert all(sha(T/'review/interactive_layout_20261118_v1'/p)==h for p,h in interactive['files_sha256'].items())
P=read(T/'executor/b2/stageB_b2_parameters_v1.json');F=read(T/'executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json')['fixed_per_arm_camera_frames'];pose=read(T/'executor/b4c/results/B4c_final_pose_v3.json')
base='work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1'

def link(rel,label=None):return '['+(label or rel)+'](../../../'+base+'/'+rel+')'
report='''---
type: project-report
status: frozen
created: 2026-11-18
updated: 2026-11-18
task_id: TASK_OPTILAND_MAROONX_UNSLICED_20261116_01
tags: [echelle, optiland, multifiber, frozen]
---

# 五光纤阶梯光栅光谱仪：本轮方法冻结报告

**归档结论：五纤双臂参考光路已完成有限几何验证；当前冻结候选未达到全带 Δλ≤0.04 nm。此次冻结保存方法、参数、已验证结果及负结果，不将该版本归档为合格仪器。**

冻结日期：2026-11-18。按用户指令结束本轮推进；不自动恢复仿真、继续优化、补算PSF或派发下一阶段。未来新设计须另建任务与目录，并经用户明确授权。本次归档只写 wiki Markdown，没有修改 work 中的处方、代码、原始数据、结果或已有清单。

## 1. 范围与阅读入口

唯一任务：`TASK_OPTILAND_MAROONX_UNSLICED_20261116_01`。work 根为 `'''+base+'''/`。本报告冻结的是 MAROON-X 启发的**五根独立圆芯、不切分、双臂**参考模型及2026-11-18的布局导出。原2013论文、旧单纤/紧凑M1、三路线、Zemax和COMSOL迭代只作历史背景，不能把它们的参数或连续光谱结果混入本版。

- [本轮归档索引](index.md)
- [冻结清单与哈希复核](FREEZE_MANIFEST_20261118.md)
- [可复用建模与审查方法](../../03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md)
- [阶段数值总审查](CURRENT_REFERENCE_REVIEW_20261117_v1.md)
- [任务状态及阶段历史](TASK_STATE.md)

## 2. 目标与冻结模型

目标为五根光纤都得到200–600 nm完整谱带，每根入口几何接受≥40%，完整像包络净空≥2像元，10像元为软目标，参考线宽≤0.04 nm。本轮合同已经放开器件尺寸，**不沿用此前入口外形/口径≤200 mm限制**。允许较快参考相机，但要求用单源点的真实瞳足迹检查工作F数≥2。

光路顺序：

**五纤 → 理想远心入口中继/伪狭缝像 → 主抛物面准直镜 → 阶梯光栅 → 同一主镜返回 → 折转镜与实中间像 → 反射式瞳中继 → 理想薄分色面 → 蓝/红双臂 CaF₂ 棱栅 → 理想参考相机 → 各自固定CCD。**

| 部分 | 冻结参数 | 参数意义及来源 |
|---|---|---|
| 光纤源 | 5根，芯径200 μm，外径400 μm，NA=0.22，中心距0.45 mm | 独立全圆芯，不切分；全NA人口与失光记录保留 |
| 光纤阵列外形 | 约2.2×0.4 mm | 4×0.45+0.4；只表示阵列端面尺寸，不是伪狭缝像或整机外形 |
| 入口理想中继 | M=3.342262707，接受NA=0.139140217，输出f/12 | 均匀辐亮度假设下接受40%；无实际镜片处方 |
| 伪狭缝像 | 每纤圆芯直径约0.66845 mm，中心距约1.50402 mm | 原芯径/间距乘M，不能遗漏放大后像宽 |
| 主镜/瞳中继 | f=1082.514026 mm，抛物面R=2f、k=−1；离轴偏置300 mm；各口径600 mm | 真正有限反射曲面；同一主镜两次命中。名义准直束约90.21 mm，口径与束径不同 |
| 阶梯光栅 | 79线/mm，76°名义闪耀角，固定绕全局X转0.5°；500×200 mm口径 | 反射相位光栅原生传播；主级次m=41–123 |
| 折转镜 | 360×20 mm口径；声明背板30 mm | 既有有界修正后的冻结值；不是历史400×30版本 |
| 分色面 | 350 nm科学分配；500×300 mm薄参考面 | 蓝λ<350 nm反射、红λ≥350 nm透射；348–352 nm仅诊断重叠，不代表双计功率 |
| 交叉色散 | CaF₂ 60°棱栅；每面360×360 mm；固定内部参考段350 mm；q=−1 | 蓝2000线/mm、红1000线/mm；出口位置按蓝276/红474 nm各固定一次，不随科学波长重定位 |
| 参考相机 | 两臂f=275 mm；参考通光直径蓝251.118/红362.369 mm | 是有限口径理想角度成像模型，未设计真实透镜/OAP像差校正处方 |
| CCD | 15 μm像元；蓝4096×8192、红4096×6144 | 对应61.44×122.88 / 61.44×92.16 mm实体接收范围 |
| CCD姿态 | 蓝基准面；红统一δ=0.208798 mm、dz/dx=−0.005446906、dz/dy=0.000975599 | 红整臂统一倾斜约0.317°；不是按波长/光纤分别移动探测器 |

参数优先级为：冻结合同 → 已应用的B2/B3构造 → B4b的f275/有限相机口径 → B4c固定姿态 → C1b/C2实际审查。B2或B4a旧文件里的相机f=252.5866 mm不是最终焦距。完整坐标和方向应读取冻结JSON及原始数据，不从示意图量取。

关键处方来源：'''+link('dispatch/frozen_contract_v1.json','合同')+'；'+link('executor/b2/stageB_b2_parameters_v1.json','上游参数')+'；'+link('review/native_relay_cross_smoke_v1.json','折转/中继固定坐标')+'；'+link('dispatch/stage_B3_fixed_routing_candidate_v1.json','双臂固定几何')+'；'+link('executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json','f275相机')+'；'+link('executor/b4c/results/B4c_final_pose_v3.json','最终固定CCD姿态')+'''。

## 3. 本轮采用的方法

### 3.1 从源的相空间出发，而不是只画五条中心光线

全圆芯按均匀面分布、完整NA按均匀辐亮度建模。理想圆形角度接受下，接受比例为(NA接受/NA源)²；40%对应0.22√0.4=0.139140217。理想中继保持正弦不变量，放大光纤像以降低出射NA。它解释了入口通量、像宽及下游器件尺寸间的约束，不能将其当真实光纤FRD或镀膜效率测量。

拒绝的60%人口保留完整源权重与失光原因；不能删掉后把剩余重新归一为100%。零功率的芯缘/角缘控制光线用于边界检查，不加入能量线型。

### 3.2 分开解析预算、原生传播与独立审查

A阶段用源不变量、主色散、F数与CCD条带预算筛选候选；标量通过只代表必要条件。B阶段逐元件核验反射、光栅切向相位关系、CaF₂ Snell关系及有限抛物面，再接完整往返/中继/双臂光路；保留逐面位置、方向、前向传播状态及声明实体的遮挡检查。

全局坐标与每面局部坐标显式转换，位置mm、波长nm、方向为单位向量。源身份由ray_id/source_row_id、fiber_id、芯面/角向节点和权重绑定；后处理接续不能仅假设行号相同。未声明镜架/外壳不属于实体碰撞检查范围。

### 3.3 用完整有限包络判断谱迹净空

从每臂/每级3、5、9、17个嵌套波长逐步加密。比较同级不同纤、相邻级及非相邻级；使用全部有效科学样本与零权边界控制，相邻波长局部凸片的并集，而不是把整条弯曲迹线一次取大凸包，也不按80%能量或CCD裁剪缩小包络。

粗波长凸片可能过保守：下界小于2像元且没有真实点对反例时，应局部加密，不能直接宣布物理重叠；有真实有效点对低于门槛时才是该样本的反例。搜索在10像元截断的类别，只能写“≥10像元”，不能报告精确最小值10。

### 3.4 用真实固定接收平面与单点瞳足迹检查相机

同一臂的焦距、参考口径、中心、坐标轴、滚转/平移及CCD倾斜统一冻结。原生棱栅出口之后使用明确标注的理想相机映射，并做独立世界直线–平面相交与局部标量交叉核对。不得用逐波长/逐纤自适应移动CCD来制造净空。

工作F数按单个源点的完整接受角束足迹计算；跨全部视场的通光跨度用来选相机口径，两者不可混用。入口几何接受、条件CCD接收、光学效率和电信号分别统计。

### 3.5 线宽必须通过独立源/角向收敛检查

单色参考线用每级17个已知波长的chief位置作PCHIP标定；在二维CCD上同时区分谱方向和光纤空间方向，得到局部δλ。15 μm方像元沿该方向的响应由两个均匀分布卷积处理；密度法与独立CDF有限bin积分互相核对，不用高斯平滑、解卷积或源芯面真值扣除宽度。

单个半高连通区报告FWHM；多个半高区只报告连通区数及半高外包跨度。输出bin细化和波长标定细化不能替代源芯面与角向采样分别至少两次加密。细节见 [参考线型定义](C2_REFERENCE_PROFILE_METHOD_v1.md)。

## 4. 已得到的结果及验证等级

| 项目 | 冻结结果 | 可以支持的结论 |
|---|---|---|
| 原生目录 | 蓝54/红31个arm-order，共85个臂–级次组合，覆盖83个不同级次；17点共1445条件，1106新增/339精确复用 | 已完成本目录，不是1445个不同级次；另11个已有波长加入包络，总1456条件 |
| C1b源人口 | 每条件15360个科学记录（接受/拒绝各7680），另8085个零权控制，总23445 | 32芯面×48接受角/48拒绝角的固定有限样本，不是全连续源 |
| 几何净空 | 蓝同级4.340867 px、蓝邻级2.890117 px、红同级2.626383 px | 全17有限包络通过2 px硬门槛，10 px目标未全面达到 |
| 波长层级变化 | 9→17点净空变化最大约0.009811 px | 适用的波长采样检查通过，不代表全带高密源/角已收敛 |
| 接收 | 每纤入口接受40%；已接受人口中几何CCD接收100%；全源CCD比例40% | 三种分母明确；不是实际端到端光学效率40%或100% |
| 单源点工作F | 蓝最坏2.105506、红2.063929；红联合加密2.063649 | 本有限样本的点源F≥2 |
| 红端局部收敛 | λ=591.891889820279 nm；芯面32→64→128→256，角48→96→192→384→768→1536，分别变化，并做联合加密 | 连续两轮线宽相对变化≤2%、质心≤0.1 px、同λ纤间净空变化≤0.2 px，限该局部波长 |
| 最终联合线宽 | 256芯面×768接受角；五纤0.05014742 / 0.05074771 / 0.05154635 / 0.05237009 / 0.05301078 nm | 均为单半高区且均>0.04 nm；构成该冻结候选全带目标的局部反例 |

C2共10个新增原生条件，加旧32/48基线形成11条件×5纤结果表；最大联合条件包含2,954,245个源记录。芯面最后两轮最大线宽变化1.4499%/0.8194%，角向最后两轮0.2293%/0.2018%。这些是局部L2证据，不是全带线宽/净空L2完成。

**等级划分：**运行/接口/导图具备适用L1；C1b有有限几何与波长层级L2；C2有单红端波长局部源角L2；没有真实仪器L3。不能通过放宽阈值、更换求解器或把细bin当分辨率来消除当前反例。

主要证据：'''+link('review/C1b_final_closure_v1.json')+'；'+link('review/C1b_full17_envelope_levels_v1.json')+'；'+link('review/C2c_red_local_sampling_review_v1.json')+'；'+link('review/C2_local_widths_and_convergence_v1.csv')+'''。

## 5. 已保存的图与复现入口

| 产物 | 入口 | 阅读边界 |
|---|---|---|
| 离散二维谱迹布局 | '''+link('review/C1b_full17_spectral_layout_v1.png','PNG')+' / '+link('review/C1b_full17_spectral_layout_v1.svg','SVG')+''' | 1456条件包络，不是连续灰度CCD或盲提取光谱 |
| 红端线宽收敛 | '''+link('review/C2_red_reference_width_convergence_v1.png','PNG')+' / '+link('review/C2_local_widths_and_convergence_v1.csv','CSV')+''' | 单红端波长，按五纤分别报告 |
| 标注三维总览及三视图 | '''+link('review/layout_export_20261118_v1/REPRODUCE.md','导出说明')+''' | Optiland底层曲面绘图及已存路径；新增追迹0 |
| 三维交互布局 | '''+link('review/interactive_layout_20261118_v1/echelle-interactive-layout.html','交互图源')+'；'+link('review/interactive_layout_20261118_v1/REPRODUCE.md','代码与说明')+''' | 旋转/缩放/显隐/筛选五纤；真实坐标未拆散；不是碰撞检查器 |
| 数值执行和分析复现 | '''+link('review/REPRODUCE.md','完整阶段复现记录')+''' | 保留各阶段实际版本、失败、控制与命令；冻结后只读查阅，非自动重跑授权 |

交互图的15项DOM/Canvas适配器逻辑检查通过；浏览器端目视检查未完成，原因见其delivery_checks.json。不能将适配器通过写为浏览器渲染已全面通过。静态布局图仅抽取6条件共150条已存代表路径，不代表完整束包络或新的全局无遮挡证据。

## 6. 尚未解决的问题

- 全带≤0.04 nm已被本候选的红端局部反例否定；当前结果不支持仪器分辨率合格。
- 缺少真实入口中继镜片、真实像差校正相机/平场镜及相应波前误差、波动衍射/Huygens/FFT PSF；不能把理想相机当作已完成的真实镜头。
- 瞳参考面是既有质心方差参考，不是已证明的全带精确消色差白瞳；没有复制MAROON-X的3倍瞳压缩和真实切瞳。
- 没有本版连续均匀谱/21线“输入→合成CCD→独立标定/平场→盲提取λ–power”的闭环；不得继承旧模型结果充数。
- 未证明真实VPH/镀膜/吸收/QE效率、非选阶梯级次和全部寄生q的全带杂散隔离、制造与装调容差、机械包络。
- 原论文≥10像元的分离口径、源端面与本版完整圆芯包络不完全等同；不能只用10像元这一数字对比架构优劣。详见 [文献与结构对照](MAROONX_STRUCTURE_COMPARISON_v1.md)，其中旧“待C阶段”措辞按本冻结报告更新理解，历史原文不改写。

## 7. 证据优先级、勘误和冻结规则

1. 本报告给出当前冻结状态；机器可读结果以C1b最终闭环、C2c局部审查及final_reference_audit_manifest为准。
2. B4c的姿态JSON仍留有历史`NEEDS_REPAIR`，初始合同的`current_stage=A_ONLY`、旧TASK_STATE中的active/pending以及阶段报告标题不代表现在仍待执行。保留原文件，以最终审查覆盖其状态语义；不修改哈希封存资料。
3. 实际环境为Python3.12.4、NumPy1.26.4、SciPy1.13.1、Optiland0.6.2。历史回复误写0.6.1的地方按已核验产物勘误，不更改原始产物。
4. 保留JSON文件锁异常、元数据修复、C2a wrapper exit1等失败历史；父清单修复不等于新增原生执行。解析checker/距离内核的共享关系已披露，不能宣传为两套完全独立物理求解器。
5. 此次冻结是逻辑归档：保留原目录与哈希清单，不移动、覆盖、删除原始资料，不修改文件系统权限，也不声称已远程停止或关闭其他聊天任务。
6. 如获新授权，后续先定义独立任务和处方变更，再联合入口成像、主镜返回、中继、相机像差与焦面布局设计；原冻结负结果保持有效记录。未解决问题是将来研究入口，不是本轮自动待办。
'''
write(W/'FROZEN_METHOD_REPORT_20261118.md',report)
method='''---
type: method
status: frozen-reference
created: 2026-11-18
updated: 2026-11-18
tags: [echelle, multifiber, optiland, validation]
---

# 多光纤阶梯光栅：Optiland建模与分阶段审查方法

来源：[2026-11-18冻结报告](../../01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118.md)。这是从指定参考模型沉淀的方法，不是任意结构都能满足指标的设计公式。

## 输入先于结构

冻结芯径、外径、中心距、完整NA、源空间/角向分布、切分与否、带宽和分辨率定义。均匀辐亮度及圆接受锥下，角向几何接受为(NA接受/NA源)²；理想中继用正弦不变量连接两侧像尺寸与NA。保持全源分母，将接受、拒绝及零权边界控制分开保存。真实FRD和效率若没有数据就标未知。

## 三类模型与数据接口

- 解析预算：源不变量、主/交叉色散、F数、CCD范围，只筛必要条件。
- 原生几何：有限反射曲面、阶梯光栅、返回主镜、实中间像/反射中继及棱栅；逐面保存交点、方向、状态和失光原因。
- 理想参考：未设计真实镜片的入口/相机及理想分色面显式标注，不把代理模型升格成硬件。

ray_id与source_row_id贯穿原生及后处理；保留fiber_id、order、λ、源坐标/方向/权重、逐面有效性。mm/nm/单位方向矢量明确。无效与离CCD记录不能删除后重新归一。标定与科学提取若开展闭环，必须分离入口，不能让科学真值改善恢复。

## 审查顺序

| 步骤 | 必须解决的问题 | 不可替代的验证 |
|---|---|---|
| 元件控制 | 反射、光栅切向相位、Snell、抛物面、正向传播 | 完整系统不能只凭漂亮光线图通过 |
| 有限光路 | 多λ、多纤、芯缘/角缘及声明实体首次命中 | 中心光线不是完整包络；名义位置不是无遮挡证明 |
| 波长布局 | 每臂每级3/5/9/17嵌套节点，比较同级/邻级/非邻级 | 保守下界与真实点对反例分开；局部加密排除粗采样伪重叠 |
| 固定CCD | 单一实体平面、有限相机口径、像元轴与坐标一致性 | 不允许逐λ/逐纤移动CCD；全场口径不等于单源点瞳 |
| 局部线宽 | 实际源权重、波长标定、方像元卷积、单/多半高区 | 细输出bin不代表光学分辨率；多峰外包跨度不能冒充单峰FWHM |
| 收敛 | 源芯面与角向各自连续两轮加密，再做联合检查 | λ层级收敛、线型积分收敛不能替代源/角收敛 |
| 可视化 | 读冻结曲面及已存路径，真实坐标旋转查看 | 默认Optiland draw可能追迹；仅导图应绕过该入口并设置追迹阻断 |

包络采用局部相邻波长凸片并集，不对整条弯曲谱迹取单一大凸包，不裁边或按能量分位数美化全包络净空。截断距离搜索只报告下界。完整源点瞳、全场通光范围与机械口径分别说明。

## 四个不同的接收/效率分母

入口接受=入系统源权重/全源权重；条件CCD接收=到CCD权重/已接受权重；全源几何CCD接收=到CCD权重/全源权重；真实端到端效率还需反射率、衍射效率、吸收、探测器响应及损失数据。当前40%与100%是前三者中的不同量，不代表硬件光学效率。

## 复现与停止条件

保存冻结输入、实际代码、参数、环境、命令、清单/哈希与检查点。增量复用必须精确匹配输入和代码，不重复已审运行。执行成功L1、适用数值一致性/收敛L2、明确条件下科学有效L3分别报告。若某局部收敛后已给出全带指标反例，应保留负结果，另建新处方版本；不可通过放宽阈值抹去失败。冻结归档后未经新授权不自动执行后续设计。

## 本例提供的证据

本例有限全17几何最小净空2.626383px；红591.891889820279nm源/角局部收敛后五纤参考FWHM0.0501–0.0530nm。因此只能复用其建模、追溯与审查方法，不能把它当作全带0.04nm合格处方。波动PSF、真实像差校正镜头、绝对效率及本版连续盲提取闭环尚无资格证据。
'''
write(ROOT/'wiki/03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md',method)
index='''---
type: index
status: frozen
created: 2026-11-18
updated: 2026-11-18
---

# 五光纤阶梯光栅参考模型 · 冻结索引

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。用户于2026-11-18要求冻结本轮方法；不再自动推进。有限几何/局部数值审查完成，0.04nm目标未达标，不是合格仪器归档。

## 优先阅读

1. [冻结总结报告](FROZEN_METHOD_REPORT_20261118.md)：目标、参数、因果关系、方法、结果及未解决项。
2. [冻结清单](FREEZE_MANIFEST_20261118.md)：来源、哈希、实际核验范围。
3. [方法沉淀](../../03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118.md)：可复用流程与审查门槛。
4. [2026-11-17数值总审查](CURRENT_REFERENCE_REVIEW_20261117_v1.md)：C1b/C2最终证据。
5. [任务状态](TASK_STATE.md)、[来源](sources.md)、[日志](log.md)。

## 分阶段历史

- [MAROON-X结构对照](MAROONX_STRUCTURE_COMPARISON_v1.md)
- [B2上游](STAGE_B2_REVIEW.md)、[B3a](STAGE_B3A_REVIEW.md)、[B3b](STAGE_B3B_REVIEW.md)
- [B4a相机诊断](STAGE_B4A_REVIEW.md)、[B4b修正](STAGE_B4B_REVIEW.md)、[B4c固定CCD](STAGE_B4C_REVIEW.md)
- [C1a](STAGE_C1A_REVIEW.md)、[C1b全17](C1B_INDEPENDENT_REVIEW_v1.md)
- [C2a源角加密](C2A_INDEPENDENT_REVIEW_v1.md)、[参考线型定义](C2_REFERENCE_PROFILE_METHOD_v1.md)

旧标题/历史状态不覆盖冻结报告；尤其B4c姿态JSON的NEEDS_REPAIR及早期A_ONLY不是当前活跃状态。

## 代码、数据及图形

原始目录：`'''+base+'''/`，保留dispatch / executor / review分工。主要实际入口及对应说明：

| 工作 | 实际入口（相对work任务根） | 复现说明 |
|---|---|---|
| 全级次原生核 | review/run_C1b_full17_native_v2.py | review/REPRODUCE.md |
| 固定CCD后处理 | review/run_C1b_post_shared_v2.py | review/REPRODUCE.md |
| 局部源角原生加密 | review/run_b2_c2a_v2.py、run_b3b_c2a_v2.py、run_C2a_red_native_v2.py、run_C2b_red_native_v1.py、run_C2c_red_native_v1.py | review/REPRODUCE.md |
| 线型与像元积分 | review/geometric_reference_profile_v1.py、independent_pixel_bin_profile_v1.py | review/C2_REFERENCE_PROFILE_METHOD_v1.md、review/REPRODUCE.md |
| 静态布局 | review/layout_export_20261118_v1/export_layout_no_trace_v1.py | 同目录REPRODUCE.md |
| 三维交互图 | review/interactive_layout_20261118_v1/extract_interactive_geometry_v1.py、compact_interactive_data_v1.py、build_interactive_viewer_v1.py、viewer_runtime.js | 同目录REPRODUCE.md |

文件浏览链接见[冻结总结报告第5节](FROZEN_METHOD_REPORT_20261118.md#5-已保存的图与复现入口)。本索引不授权重跑上述入口。所有NPZ、CSV、PNG、SVG、HTML及原生结果仍在work，wiki仅保存Markdown。
'''
write(W/'index.md',index)

# Freeze the unique set of key configuration, source, catalog and result paths.
paths={T/x['path'] for x in final['files']}
for rel in ['dispatch/frozen_contract_v1.json','dispatch/source_manifest_v1.json','dispatch/stage_B_frozen_candidate_v1.json','dispatch/stage_B3_fixed_routing_candidate_v1.json','dispatch/stage_C1B_full17_native_v1.json','dispatch/stage_C1B_post_only_v2.json','dispatch/stage_C2B_red_refinements_v1.json','dispatch/stage_C2C_red_angle1536_v1.json','executor/b2/stageB_b2_parameters_v1.json','executor/caf2_source_reference.json','executor/b2/run_b2_upstream_pilot_v5.py','executor/b3b/run_b3b_native_frozen_v1.py','executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json','executor/b4c/results/B4c_final_pose_v3.json','executor/c1b_full17/results/C1b_case_index_v1.json','executor/c1b_post/results/C1b_post_case_index_v1.json','review/C1b_full17_envelope_levels_v1.json','review/final_reference_audit_manifest_v1.json','review/run_C1b_full17_native_v2.py','review/run_C1b_post_shared_v2.py','review/layout_export_20261118_v1/export_layout_no_trace_v1.py','review/layout_export_20261118_v1/REPRODUCE.md','review/layout_export_20261118_v1/export_manifest.json','review/interactive_layout_20261118_v1/REPRODUCE.md','review/interactive_layout_20261118_v1/delivery_checks.json']:
    paths.add(T/rel)
for rel in layout['outputs']:paths.add(T/'review/layout_export_20261118_v1'/rel)
for rel in interactive['files_sha256']:paths.add(T/'review/interactive_layout_20261118_v1'/rel)
assert all(p.is_file() for p in paths)
rows=[(p.relative_to(ROOT).as_posix(),p.stat().st_size,sha(p)) for p in sorted(paths)]
manifest='''# 2026-11-18 冻结清单与完整性复核

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。冻结主报告：[FROZEN_METHOD_REPORT_20261118.md](FROZEN_METHOD_REPORT_20261118.md)。

## 实际核验范围

- 重新读取最终数值清单的21项文件并逐项核对SHA256：21/21一致。
- 读取原生和CCD目录：规则17点目标1445，覆盖m41–123共83个不同级次；蓝918、红527个case-arm。
- 静态布局导出的登记输入、5项图像输出均按既有清单重新哈希一致。
- 三维交互delivery_checks登记的10项文件按既有哈希重新核对一致；其复现说明单独纳入本次快照。
- 下面关键处方、实际入口、目录、审查与展示产物逐项计算当前SHA256。未重跑仿真，未重新核算全部科学统计，未重新遍历全部原生NPZ哈希。原始光线的既有审查范围见原清单及数值总审查，不能把本次文件核验称为全量原始数据再审。
- 没有对文件系统设置只读位或另存整份数据副本；这是保留原路径的逻辑冻结。work文件本次零修改。

## 冻结结论标签

`reference_resolution_requirement_met=false`；`instrument_qualified=false`；`fullband_high_source_sampling_separation_qualified=false`。C1b有限L2与C2单红端局部L2分别保留。未解决项不自动转为新运行。

## 关键文件SHA256快照

共 '''+str(len(rows))+''' 项；路径均相对仓库根。大文件未复制到wiki。

| 路径 | 字节 | SHA256 |
|---|---:|---|
'''+''.join('| `'+p+'` | '+str(n)+' | `'+h+'` |\n' for p,n,h in rows)+'''
## 归档维护说明

本次实际wiki写入脚本与使用边界保存在[ARCHIVE_MAINTENANCE_20261118.md](ARCHIVE_MAINTENANCE_20261118.md)。关键哈希表是冻结时点快照；后续获授权另建版本，不覆盖本表来追认变更。
'''
write(W/'FREEZE_MANIFEST_20261118.md',manifest)
notice='''> 冻结归档（2026-11-18，用户明确要求）：本轮方法与当前候选已逻辑冻结；不再自动派发、补算或优化。数值阶段已结束但全带≤0.04nm目标未达标，不能标记为合格仪器。当前入口为[FROZEN_METHOD_REPORT_20261118.md](FROZEN_METHOD_REPORT_20261118.md)和[index.md](index.md)。work原始数据、处方、代码及封存报告保持不变；以下active/pending/下一步均为阶段历史，不构成执行授权。\n\n'''
p=W/'TASK_STATE.md';old=p.read_text(encoding='utf-8-sig')
if not old.startswith('> 冻结归档（2026-11-18'):write(p,notice+old)
append(p,'## 2026-11-18 用户要求冻结归档','目标：保存本轮方法与证据，不继续科研计算。完成：冻结报告、方法页、关键哈希快照、项目索引、知识库/输出/任务索引与日志。验证：最终21项封存文件、静态布局输入/输出及交互登记文件哈希一致；未重跑原生仿真或全量NPZ科学审查。剩余：0.04nm、真实镜片/波PSF、全带高采样及连续盲提取闭环仍未实现；仅作将来新任务的问题清单。恢复条件：用户明确授权独立新版本；当前不自动恢复。')
append(W/'sources.md','## 2026-11-18 冻结归档来源','本轮冻结范围仅TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。来源清单与逐项SHA256见[FREEZE_MANIFEST_20261118.md](FREEZE_MANIFEST_20261118.md)，综合解释见[FROZEN_METHOD_REPORT_20261118.md](FROZEN_METHOD_REPORT_20261118.md)。直接依据C1b_final_closure、C2c_red_local_sampling_review、final_reference_audit_manifest、冻结B2/B3/B4处方及静态/交互导出清单。此次实核21项最终文件、静态输入与5图像、交互10项登记文件；未逐一重新哈希全量NPZ。所有原始资料继续保留work；仅wiki新增与更新。')
append(W/'log.md','## 2026-11-18 用户指令：冻结本轮方法','状态改为已冻结归档，不启动后续仿真/优化。新增冻结报告、方法沉淀、关键哈希快照和本地索引；更新TASK_STATE、wiki根索引、输出索引、Active_Tasks的冻结区及两级sources/log。保留当前未达标结论：最小有限净空2.626383px，红端收敛参考线宽0.0501474–0.0530108nm；不把导图或适配器交互逻辑检查当新科研验证。原始work文件及历史报告未修改；旧NEEDS_REPAIR、A_ONLY、待审标题保留，以最终报告覆盖状态语义。')
rootref='[[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118]]'
append(ROOT/'wiki/index.md','## 2026-11-18 阶梯光栅光谱仪方法冻结', '- '+rootref+'：五纤200–600nm双臂参考模型冻结；有限几何2px通过，红端0.0501–0.0530nm未达0.04nm。\n- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/index]]：报告、代码、数据、静态/三维交互图及哈希入口。\n- [[03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118]]：源分母、原生传播、包络/固定CCD、线宽与收敛审查方法。\n- 已归档，不作为当前活跃仿真恢复入口。')
append(ROOT/'wiki/00_Knowledge_Flow/D_输出成果索引.md','## 2026-11-18 五光纤阶梯光栅方法冻结', '- '+rootref+'：本轮方法、最终参数、负结果与验证边界。\n- [[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FREEZE_MANIFEST_20261118]]：关键处方/实际代码/目录/图形的哈希快照。\n- [[03_Methods/Simulation/Echelle_Multifiber_Optiland_Workflow_20261118]]：可复用方法。\n- 原始NPZ/CSV/PNG/SVG/HTML保留`'+base+'/`；有限几何与局部L2不等于全带0.04nm或真实仪器达标。')
p=ROOT/'wiki/01_Projects/Active_Tasks.md';old=p.read_text(encoding='utf-8-sig')
block='''## 已冻结归档（不自动恢复）

| 任务 | 归档入口 / 状态 | 冻结日期 | 结论与恢复条件 |
|---|---|---|---|
| 五光纤阶梯光栅双臂参考模型 / TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 | [冻结报告](Optiland_MAROONX_Unsliced_Reference_20261116/FROZEN_METHOD_REPORT_20261118.md)；[状态](Optiland_MAROONX_Unsliced_Reference_20261116/TASK_STATE.md) | 2026-11-18 | 本轮方法冻结；有限几何/红端局部L2已审，0.04nm未达标、仪器未资格化。仅在用户明确授权新版本后恢复设计，不自动执行历史待办。 |

'''
if '## 已冻结归档（不自动恢复）' not in old:write(p,old.replace('## 使用规则',block+'## 使用规则',1))
append(ROOT/'wiki/sources.md','## 2026-11-18 阶梯光栅本轮方法冻结来源','归档任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。work来源根：`'+base+'/`；最终数值审查`review/final_reference_audit_manifest_v1.json`等21项一致，补核静态及交互展示登记文件。wiki汇总：'+rootref+'；逐项清单[[01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/FREEZE_MANIFEST_20261118]]。只登记当前候选，不借用旧M1/COMSOL/Zemax的资格结论。')
append(ROOT/'wiki/log.md','## 2026-11-18 冻结阶梯光栅光谱仪本轮方法','依据用户指令，仅wiki归档，无新科研仿真、无work修改。新增冻结总结、方法页、哈希清单与项目索引；更新项目状态、知识库索引、输出索引、Active_Tasks冻结区及sources/log。当前结论：五纤有限几何2px门槛通过；红端收敛线宽0.0501–0.0530nm，0.04nm目标未达标。'+rootref+'为本轮阅读入口；停止自动推进，后续需用户另行授权新版本。')
for p in [ROOT/'wiki/index.md',ROOT/'wiki/01_Projects/Active_Tasks.md',ROOT/'wiki/00_Knowledge_Flow/D_输出成果索引.md']:date(p)
print(json.dumps({'freeze_files':len(rows),'final_existing_manifest_match':len(final['files']),'native_target_catalog':len(ci),'work_mutations':0,'status':'frozen; requirement unmet; no new simulation'},ensure_ascii=False))

```

归档后检查：新增报告/方法/索引共47个Markdown文件链接全部有效；冻结清单61项路径、字节数和SHA256逐项一致。未重新计算科研统计。
