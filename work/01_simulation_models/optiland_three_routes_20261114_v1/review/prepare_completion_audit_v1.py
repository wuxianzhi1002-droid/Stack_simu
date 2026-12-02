from pathlib import Path
import json
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';O=T/'review';W=R/'wiki/01_Projects/Optiland_Three_Routes_Review_20261114'
requirements=[
('ORG1','母线程01a1a760...fork三条A/B/C，不create空白线程','fork工具原始返回、parentId、三child ID、派发成功返回','pending'),
('ORG2','各fork带基线脚本、参数、硬约束、A1–A7及路线任务','实际发送prompt及冻结文件SHA、child读入/执行代码','pending'),
('ORG3','子路线独立中间状态，只向母线程最终回传','各路线目录隔离、脚本/消息/读取记录抽查、母线程收到最终回复','pending'),
('BASE1','母线程真实200–600nm、88级、5纤全芯场的统一基线','1496原生raw、源ID/权重、正式/guard/加密、代码与日志','main native audit passed; final packet pending'),
('BASE2','基线全带落点/布局与重叠位置程度','图与原生数据对应，有限重叠反例、最差位置及限制','figures observed; selected witnesses verified; final packet pending'),
('BASE3','冻结并能复用相同基线，旧M1不能替代新f75','COMMON_BASELINE_READY、实际模型/参数/统一源接口、输入代码哈希','pending'),
('A_ROUTE','反射交叉光栅/棱镜串联的实际候选优化与全场追迹','Optiland模型、搜索记录、全带全纤真实数据、光路图','pending'),
('A_ORDERS','交叉光栅寄生级次、单级证据或同时保全带的分拣方案','其他传播级次追迹、效率/滤光片曲线、残余混叠及功率账目','pending'),
('A_COMPARE','对比棱镜非线性色散和紫外损耗','同输入量化色散/探测器/效率对照及来源','pending'),
('B_ROUTE','2–3波段同时通道、切点可优化、各通道交叉色散/探测器','分束面的实际Optiland分支模型及全波段全5纤追迹','pending'),
('B_UV','<300nm分束膜可行性/效率','原厂或镀膜计算、AOI/偏振、200nm覆盖；不得由R=1−T忽略吸收','pending'),
('B_STITCH','通道过渡无缝拼接与总探测器面积','切点密集检验、重叠/缺口、同时科学输入、CCD数量/总面积','pending'),
('C_ROUTE','保留主echelle+棱镜并做物理切分/重排','真实元件追迹，完整200µm/.22相空间/源ID/切片ID/损失，不人造焦面平移','pending'),
('C_GEOM','重排几何、最小级次间距和≤150mm切分器','切片位置/大小/面法向/曲率、伪狭缝、级次间隙、组件整体尺寸表','pending'),
('A1','全带相邻级次完整像包络净空≥2像元且检查其他跨纤跨级混叠','全场包络/真实像差与采样加密，最差波长/级次/场点、数据算法','pending'),
('A2','同级不同纤完整像包络净空≥2像元/27µm','全带所有纤维对/切片对，几何与PSF串扰边界；不能只看同波长主光线','pending'),
('A3','每纤200–600nm连续接收覆盖，无缺口','FSR拼接表、通道拼接表、失效/离CCD人口保留、留出波长检查','pending'),
('A4','Δλ≤0.04nm即R≥λ/.04，全场最差R','全芯/瞳积分、真实像差、像元与适用波动PSF/ILS，收敛，最差位置；缺证据FAIL','pending'),
('A5','每光学元件最大实体尺寸≤150mm','元件清单/实体尺寸/口径/光程区分，C装置≤150mm，未知项未验证','pending'),
('A6','显式计入UV材料/镀膜/光栅/滤片/探测器效率','来源/角度/偏振，整机相对吞吐/不确定区间，Σ级次功率不重复，≥40%入口单列','pending'),
('A7','可制造性风险','非球面/自由曲面/特殊UV膜/装调风险与可依据工艺说明','pending'),
('DELIVER','每路线可运行脚本、布局、落点、A1–A7表','实际脚本/依赖/环境/输入/日志/hash/模型/数据/图/REPRODUCE，逐项对应','pending'),
('COMPARE','母线程横向A1–A7+复杂度/成本+推荐/风险','母线程最终表和报告，读实际三路线文件，不以自报PASS为唯一证据','pending'),
('FAIL_RELAX','全部不达标时定量瓶颈与放宽量','绑定具体候选/适用范围的参数敏感度/追迹或有依据下界；不宣称排除所有设计','pending'),
('REVIEW','本线程独立核对全部显式交付及门槛','可复算指标、模型/原始数据抽查、适用收敛与图表QA，版本/来源齐全','pending')]
obj={'task_id':'TASK_OPTILAND_THREE_ROUTES_20261114_01','objective_complete':False,'requirements':[dict(zip(['id','requirement','required_evidence','current_evidence_status'],r)) for r in requirements],'note':'FAIL can be a legitimate optical result after actual route execution and quantified evidence, but missing named deliverables remain incomplete. A green verifier is not sufficient without checking its scope. Parent READY freezes a valid comparison baseline, not a claim baseline optics pass.'}
(O/'completion_requirements_v1.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf8')
s='# 全目标交付与审查清单\n\n当前完整目标未完成。本表对应用户原始线程组织、三路线、流程、A1–A7和交付，不将目标缩小为基线或几何L1。三路线最终允许FAIL，但仍须实际原生执行并交付量化结果与瓶颈。\n\n| ID | 要求 | 验证证据 | 当前状态 |\n|---|---|---|---|\n'
for r in requirements:s+='| '+' | '.join(r)+' |\n'
(W/'COMPLETION_AUDIT_v1.md').write_text(s,encoding='utf8')
with (O/'REPRODUCE.md').open('a',encoding='utf8') as f:f.write('\n阶段0追加审查：audit_guard_refinement_inventory_v1.py实际核对首版264份guard SHA/零统计权重及圆周位置，发现3709/7680精确rim误拒；probe_native_front_inner_guard_v1.py实际原生追迹同一7680源ID在ε=0、1e−6、1e−7mm三种入口守卫，后两者全部接受。该探针仅原生入口，f450角度换算不是完整CCD；依赖SHA和源码前后不变检查已保存于native_front_inner_guard_probe_v1.json。guard最终修正版由母线程生成并另存，尚需核验。上述代码同环境NumPy/SciPy/Optiland/threadpoolctl，命令同上。completion_requirements_v1.json是要求/证据清单，不是通过证明。\n')
print(json.dumps({'requirements':len(requirements),'objective_complete':False}))
