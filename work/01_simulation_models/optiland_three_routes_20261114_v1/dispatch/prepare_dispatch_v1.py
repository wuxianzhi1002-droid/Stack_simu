from pathlib import Path
import json,hashlib,shutil
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';D=T/'dispatch';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
for p in [D,D/'baseline_snapshot',T/'mother',T/'route_A',T/'route_B',T/'route_C',T/'review',W]:p.mkdir(parents=True,exist_ok=True)
old=R/'work/01_simulation_models/optiland_five_fiber_entrance40_200mm_20261112_v1'
inputs=[old/'dispatch/candidate_entrance75_v1.json',old/'executor/models/optiland_entrance75_model_v1.json',old/'executor/build_entrance_native_v1.py',old/'executor/run_spectral_coarse_v1.py',old/'executor/run_spectral_refinement_v2.py',old/'executor/REPRODUCE.md',R/'work/01_simulation_models/optiland_paper_camera_20261106_v1/build_camera_model.py',R/'work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/executor/run_camera_focus_screen_v5.py',R/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json',R/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json',R/'work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv']
rows=[]
for p in inputs:
 assert p.is_file(),p
 dst=D/'baseline_snapshot'/p.name
 assert not dst.exists(),dst
 shutil.copyfile(p,dst)
 rows.append({'source':p.relative_to(R).as_posix(),'snapshot':dst.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(D/'input_manifest_v1.json').write_text(json.dumps({'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','inputs':rows},ensure_ascii=False,indent=2),encoding='utf8')
common='''# 三路线统一任务合同 v1

任务ID：TASK_OPTILAND_THREE_ROUTES_20261114_01。当前根目录STACK_simu。母线程01a1a760-57c7-7fd3-9af7-a5c64904f62b；协调审查线程01a1dab9-87b3-7c73-a882-d7d59311c9d6。

## 用户授权与线程组织

从既有Optiland母线程fork A/B/C，继承历史、模型和脚本，不创建空白线程。母线程先基线确认，随后冻结同一基线给三fork。子线程只读统一基线，仅写本路线目录及本路线wiki，不读取其他子线程中间状态，不相互发送信息。用户授权母线程和协调审查线程进行本任务派发、接收最终结果、审查及必要范围修正；子线程最终只回传母线程。用户要求以实际Optiland追迹为准，不用解析理想相机冒充原生整机。

## 冻结硬约束及允许设计范围

- 五根光纤同时工作，每根200µm完整圆芯，外径400µm，NA0.22，均匀辐亮度；必须保留全芯与全NA权重分母，不能用裁小光源、降低NA或剔除无效光线重新归一制造通过。
- 200–600nm连续全带，全五纤/全视场；echelle基线54.49线/mm、blaze46°、gamma7.5°，44–131级。若提出改变主光栅的混合方案，必须明确与共同基线差别并重新完整验收，不能默默修改。
- 基线入口是真实OAP f75、投影瞳25mm、离轴25mm，M1；五芯中心[-1.6,-0.8,0,0.8,1.6]mm，源坐标仅一次−15°旋转。下游单CaF2 60°，OAP相机f450/直径68mm/离轴50mm，CCD1792×3584、13.5µm、24.192×48.384mm。JSON中的旧collimator_f=300仅历史元数据，不是本入口。
- 新候选允许调焦距、重排入口、增加光学元件/通道/探测器。每个元件最大实体尺寸≤150mm，替代旧200mm尺寸上限；150mm不是焦距上限。必须报告实体外形或有依据的实体外形下界/保守尺寸，不能只以通光口径冒充整个元件尺寸。机械未知项明确未验证。
- 入口全NA几何接受率仍逐纤报告，保留此前≥40%入口目标；它与CCD几何接收及含材料/镀膜/QE后的效率分别列出。A6整机效率没有用户指定数值门槛，不能自行将40%改成整机效率要求。
- 基线CCD大小是对照，不禁止候选采用多个或更大探测器，但每个元件≤150mm，实际有效面积、像元、数量和代价必须计入。首选保留13.5µm像元；如改变像元，物理净空不得少于27µm，同时报告自身像元单位，避免通过减小像元弱化标准。
- 实体元件不得互相穿透；按实际先后交互验证遮挡、折返及有限口径。不允许每个级次/波长/光纤单独再聚焦、再对准来构造结果。
- 旧模型、代码与原始数据只读；不终止其他进程。仅本机CPU有界追迹，每路线最多1个工作进程、BLAS/OMP各1线程，分级检查点。没有远程运行授权。

## 用户已确认的A1–A7（2026-11-14）

A1：相邻级次横向共同坐标处的中心间距≥完整光纤像高（包含实际像差展宽）+2像元；不等宽像采用两侧完整包络边缘净空≥27µm。全带/全纤，报告最差波长、级次、光纤与场点；同时检查所有跨级次不同光纤的混叠，不能仅查同纤相邻级次。
A2：同级任意两纤完整像包络之间净空≥2像元，即基线27µm，全带无几何重叠。几何通过不等于波动PSF零串扰；另报告PSF尾部/提取串扰定义和验证边界。
A3：200–600nm连续覆盖；保存半开FSR分配与所有级次拼接处重叠/缺口。分通道同时工作，不能靠时间切换或滤掉科学波段通过。离探测器/被挡/无效光线不能删后重归一。
A4：用户确认Δλ≤0.04nm，等价R(λ)≥λ/0.04nm，200nm需5000、600nm需15000。报告最差全芯/场点/波长。应包含源与瞳积分、真实像差、像元积分及适当波动衍射PSF；固定几何采样、理想高斯或0.001nm输出格点均不能证明通过。若只能完成几何线宽，明确A4尚未通过，提供证据/限制，不能冒称仪器分辨率。
A5：每个元件最大实体尺寸≤150mm，给元件与实体尺寸清单、路径长度及布局边界，区分机械尺寸与焦距。路线C切分/重排器自身也≤150mm。
A6：估计级效率显式计入UV材料透过、反射/分束镀膜、光栅各级效率、滤光片、遮挡和CCD/QE。数据须有原厂/原始文献或公开模型来源、AOI/偏振条件；未知用有依据区间并标记不确定，不能默认100%或捏造产品曲线。无统一吞吐门槛，报告相对基线并说明功率账目及光源归一。
A7：标注非球面/自由曲面/UV特殊镀膜/切分器装调等制造风险，来源及假设明确。

逐项PASS/FAIL并给数据证据；证据缺失项标FAIL（未验证），不是降阈值。允许整条路线最终FAIL，但必须做实际追迹并给出量化瓶颈、需放宽多少，不能只写概念可行性。不得声称理论上排除了未经搜索的所有设计。

## 统一工作流程与交付

母线程先核实实际输入哈希、活动参数、依赖和运行状态，完成真实Optiland全带基线追迹，保存完整有效/失效状态、源权重、逐面位置方向、CCD落点、覆盖和重叠。旧277文件可作源证据，已有无变化的验证不盲目重跑；但本轮明确要求的全带统一基线追迹需实际执行并标注新的执行证据。先生成可只读复用的母线程COMMON_BASELINE_READY.md、参数表、统一源节点/ID/权重、接口和基线指标。冻结依赖，不在fork过程中变更基线。

每路线交付：实际可运行Optiland脚本及辅助依赖、实际配置、REPRODUCE、输入代码哈希、原始射线（含失效原因）/检查点/日志、三维光路布局图、全带全部光纤二维落点/谱迹图、A1–A7指标表、尺寸与效率来源表。应做适用采样加密和对照校验；宽带插值须留出验证，插值样本不能称原生追迹数量。科学负结果必须保留。

母线程最后横向汇总A1–A7、复杂度/成本定性、推荐/组合、剩余风险；全部失败时定量说明主要瓶颈与放宽量。此协调线程独立读实际文件审查，不凭最终回复自报通过。
'''
(D/'COMMON_CONTRACT_v1.md').write_text(common,encoding='utf8')
routes={
'A':'''# 路线A：反射光栅交叉色散
替代现有棱镜或采用棱镜+反射光栅串联。冻结五纤全芯/NA/宽带和共同基线，优化交叉光栅线密度、入射姿态、各元件位置/相机/CCD布局。必须实际追迹全带全五纤全场，评估交叉光栅自身0/±1/±2等所有可能级次的落点与效率。200–600nm跨度3倍，若宣称只用单级，给出其他级次不能污染科学图像的几何/效率证据；否则给出可同时保留全带的级次分拣滤光片或分通道方案、切换禁用、效率代价。与CaF2棱镜基线比较色散非线性、UV损耗和探测器占用。必要可提出混合路线，但不能只得到单中心光线。输出A1–A7逐项PASS/FAIL与瓶颈量，完整交付按COMMON_CONTRACT。只写route_A和对应wiki；不读取B/C中间状态。''',
'B':'''# 路线B：dichroic并行分通道
将200–600nm分为2–3个同时工作的通道，例如200–300/300–450/450–600，切点可以优化，每通道五纤完整、独立交叉色散和探测器区域。实际建模分束面及固定路径，全带原生追迹，尤其边缘切点及最差场点。<300nm镀膜可行性、AOI/偏振、反射透过吸收模型必须有原厂/原始文献来源；不能用理想开关或100%假设冒充真实镀膜通过，数据不足标明估计范围及FAIL未验证。通道应有过渡重叠并可无缝标定拼接，不能靠非同时切换。报告总探测器数量/有效面积/每个实体≤150mm、UV效率、全NA入口和全链功率、A1–A7及定量瓶颈。完整交付按COMMON_CONTRACT。只写route_B和对应wiki；不读取A/C中间状态。''',
'C':'''# 路线C：像切分/光纤重排
保留echelle+CaF2棱镜主体，以真实反射像切分器或光纤重排器形成伪狭缝，优化五纤有限芯像宽、排列方向与谱迹投影，增加交叉色散方向级次间距预算。不能把完整200µm圆芯直接替换成窄狭缝并忽略损失；切分各片必须全口径、全NA、保留ID与功率地真实传递，报告所有切片/纤维之间和相邻级次的混叠。说明是否改变f75入口/倍率以及etendue、实体口径和损耗。给出明确切分数、每片源坐标映射、镜片位置/法向/曲率/口径、伪狭缝几何、所需最小级次间距、切分/重排器实体外形≤150mm的尺寸证明。必须运行原生全场全带全纤追迹，不把按纤维编号人为平移CCD像作为硬件。输出A1–A7、尺寸、效率及瓶颈量，完整交付按COMMON_CONTRACT。只写route_C和对应wiki；不读取A/B中间状态。'''}
for key,text in routes.items():(D/f'ROUTE_{key}_v1.md').write_text(text,encoding='utf8')
(W/'TASK_STATE.md').write_text('''# 三路线Optiland对比审查

任务ID：TASK_OPTILAND_THREE_ROUTES_20261114_01；状态：active。
目标：以既有Optiland母线程为源fork A/B/C，实际全带全纤追迹并横向审查。A2已确认完整像包络净空≥2像元；A4已确认Δλ≤0.04nm。每元件实体最大尺寸≤150mm。
当前阶段：合同与基线来源冻结完成，准备派发母线程统一原生基线确认。尚未fork子线程；尚未得到本轮追迹结果。
源：work/01_simulation_models/optiland_three_routes_20261114_v1/dispatch/COMMON_CONTRACT_v1.md、input_manifest_v1.json及只读baseline_snapshot。
母线程：01a1a760-57c7-7fd3-9af7-a5c64904f62b；协调：01a1dab9-87b3-7c73-a882-d7d59311c9d6。
已查：母线程最新turn completed/notLoaded，最近结果为旧入口任务，不能当本轮已运行。旧f75入口及真实相机参数已读；原生入口接受约52%，后级失败项需保留。
待办：母线程全带统一基线与READY → fork三路线 → 原生追迹/逐项评估 → 母线程汇总 → 本线程独立复核。
验证：仅任务准备和来源文件存在性，未新宣称L1/L2/L3。没有自动完成判定。
''',encoding='utf8')
(W/'sources.md').write_text('# 来源\n\n当前用户目标、已确认A2/A4及150mm尺寸上限是本轮规则。旧Optiland母线程最近回合已读取；本地输入/脚本及哈希见dispatch/input_manifest_v1.json。昨日棱镜解析计算仅背景，不作为新原生基线追迹。\n',encoding='utf8')
(W/'log.md').write_text('# 2026-11-14\n\n已读取AGENTS.md和母线程最近完成状态，保存只读基线文件副本、统一合同与三路线描述。尚未执行新的原生追迹或创建fork。\n',encoding='utf8')
print(json.dumps({'task':str(T),'snapshots':len(rows),'contract':str(D/'COMMON_CONTRACT_v1.md')},ensure_ascii=False))