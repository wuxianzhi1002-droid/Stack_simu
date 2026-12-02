from pathlib import Path
import sys,json,csv,hashlib,platform,py_compile
import numpy as np
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import prism_model_v2 as M
import scan_vector_v1 as S
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
T=M.TASK;OUT=M.OUT;W=M.ROOT/'wiki/01_Projects/Cross_Prism_Five_Fiber_Angle_20261113'
raw=json.loads((OUT/'refinement_validation_v1.json').read_text())
for r in raw['cases']:
 r['method']='65 wavelength samples/order; center plus 16 core-rim points and center plus 16 pupil-rim points; 129 pairwise common-X checks and 601 global-X checks. Local linear finite-envelope diagnostic; negative means sampled geometric overlap. Not a PSF or throughput computation.'
raw['metadata_correction']='The original v1 per-case method string was inherited from the coarse helper and said 33; actual array dimensions, support counts and the top-level metadata were 65/16/16. Original v1 is preserved.'
(OUT/'refinement_validation_v2.json').write_text(json.dumps(raw,indent=2),encoding='utf8')
coarse=json.loads((OUT/'vector_angle_scan_v1.json').read_text());val=json.loads((OUT/'native_interaction_validation_v1.json').read_text());pre=json.loads((OUT/'paraxial_preflight_v1.json').read_text())
manifest=json.loads((T/'frozen_inputs_v1.json').read_text())
for x in manifest['inputs']:
 p=M.ROOT/x['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
for rel in ['executor/raw/entrance_scene_core32_mirror48_v1.npz','executor/raw/downstream_order_m065_3wl_v1.npz']:
 p=M.BASE/rel;manifest['inputs'].append({'path':p.relative_to(M.ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(T/'frozen_inputs_v2.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
# Compact scientific figure. Chief rays alone are explicitly distinguished from finite source support.
k,w,npt=S.prep(33,8)
fig,axs=plt.subplots(1,3,figsize=(13,5),sharex=True)
colors=['#0072B2','#E69F00','#009E73','#CC79A7','#D55E00']
for ax,angles,title in zip(axs,[[60],[75],[40,40]],['One 60 deg prism','One 75 deg prism','Two 40 deg prisms']):
 o,ok,ch,q=M.stack(k,w,angles);xy,fw=M.image(o,ch);c=xy[:,:,:,0,:]
 for oi in range(88):
  for fi in range(5):ax.plot(c[oi,:,fi,0],c[oi,:,fi,1],color=colors[fi],lw=.3,alpha=.65)
 ymin=float(np.nanmin(xy[...,1]));ymax=float(np.nanmax(xy[...,1]));yc=(ymin+ymax)/2
 from matplotlib.patches import Rectangle
 ax.add_patch(Rectangle((-24.192/2,yc-48.384/2),24.192,48.384,fill=False,edgecolor='black',lw=1.3,linestyle='--'))
 ax.set_title(title);ax.set_xlabel('Ideal focal-plane x (mm)');ax.grid(alpha=.15)
axs[0].set_ylabel('Ideal focal-plane y (mm)')
fig.suptitle('Five-fiber chief traces, 88 orders; dashed box = existing CCD size\nChief traces are not full-core widths. One common 400 nm camera axis per candidate.',fontsize=11)
fig.tight_layout();fig.savefig(OUT/'five_fiber_prism_chief_traces_v1.png',dpi=180);plt.close(fig)
rows=[]
for name in ['single60','single75','single80','two40','two60','three60']:
 r=next((z for z in raw['cases'] if z['name']==name),None) or next(z for z in coarse['cases'] if z['name']==name)
 rows.append(f"| {r['apices_deg']} | {r['ideal_f450_uncut_span_xy_mm'][1]:.2f} | {r['single_fiber_adjacent_order_gap_mm']:.3f} | {r['same_order_different_fibers_gap_mm']:.3f} |")
report='''# 五纤交叉色散棱镜顶角与多棱镜计算审查

任务：TASK_CROSS_PRISM_FIVE_FIBER_ANGLE_20261113_01；日期：2026-11-13。

## 结论

在本轮测试的同向CaF2棱镜、每块固定在400 nm中心光线最小偏向姿态的设计族内，没有找到同时实现全带相邻级次分离、五纤谱迹分离并容纳于现有CCD的方案。不能给出已经可行的单棱镜顶角。多块棱镜能够提高色散，但不是单独解决当前五纤全芯重叠的办法。

## 冻结基线与计算边界

五纤200 µm全芯、400 µm外径、NA0.22、0.8 mm中心距、M1及−15°入口旋转；真实入口OAP母面f75、投影瞳25 mm；54.49线/mm阶梯光栅；200–600 nm、44–131级；CaF2；用f450理想角度成像比较；CCD24.192×48.384 mm。

计算复用了冻结的几何和材料，重新建立源点到实际抛物面、原生等价反射光栅动量关系和逐面矢量Snell关系。每个候选仅允许一次公共400 nm相机指向，不能逐级次/逐波长重新对准。该理想相机是角度能力诊断，不是原有OAP/CCD实际姿态的整机仿真。所有结果未以CCD裁切来掩盖重叠。

此处口径界面视为无限大；不包括新增棱镜的有限口径、实体间距、入口镜遮挡、镀膜/吸收、衍射PSF或波前误差。未验证新增结构满足200 mm尺寸边界、≥40%全系统功率或全带0.04 nm分辨率。本轮没有向Optiland线程派发新任务。

## 顶角为何不能直接增加

一阶量级：全芯像径约 d_img=(450/75)×0.2=1.2 mm。相邻级次自由光谱范围约 λ²/K，K=26176.7571528 nm。600 nm处约13.75 nm。

对固定400 nm最小偏向入射姿态，i=asin[n(400)sin(A/2)]，r(λ)=asin[sin(i)/n(λ)]，δ(λ)=i+asin[n(λ)sin(A−r)]−A。必须同时检查反正弦实数域、有限光束及轨迹宽度，不能对每个波长都重新假设处于最小偏向。

600 nm附近，相邻级次中心角差折算至f450焦面：60°约0.203 mm、75°约0.349 mm、80°约0.458 mm，仍小于1.2 mm的全芯像量级。这些是中心线量级估计，正式判断采用下面的共同x处谱迹包络。

仅按600 nm最小偏向、忽略源像变形求解，单芯像径对应形式顶角约87.07°；若要求固定横向排列的五芯组整体不交错，形式顶角约88.41°。它们不是可制造的宽带方案，也不是严格的排布下界。200 nm在任意入射下透过单块CaF2的顶角上限趋近83.94°；固定400 nm最小偏向姿态时，200 nm参考中心光线在80.5103°达到全反射临界。本轮实际五纤/瞳边界方向在约80.2484°出现首个200 nm无透射样本。因此87–88°的形式数值不能作为设计推荐。

## 三维有限源/瞳结果

表中“间隙”是在共同x位置计算的局部线性谱迹包络间距。负值表示该方法检测到几何重叠，不能当成PSF串扰百分比。顶角单位°。

| 棱镜组合 | 全光束y跨度/mm | 同纤相邻级次最小间隙/mm | 同级不同纤最小间隙/mm |
|---|---:|---:|---:|
'''+ '\n'.join(rows)+'''

60°、75°、40°+40°采用加密结果；其余为基础扫描。所有候选的理想焦面x跨度也约39 mm，超过现有CCD24.192 mm边长；此比较固定本计算的交叉色散坐标轴，仅允许公共重指向/平移，没有穷举探测器旋转或光学重排。

基础扫描19个候选：单块40/55/60/62/65/70/75/78/80°；40+40、55+40、55+55、60+60；3×40、3×60；4/6/8/12×30°。每个候选88级、每级33波长、每根纤维全芯圆周8点+中心、瞳圆周8点+中心，共1176120条边界/支撑条件；这是计算样本，不是新增原生Optiland光线数量，也不能按有效样本比例计算通量。

加密60°、75°和40+40°至每级65波长、芯/瞳各16边界点+中心，共8265400条条件/候选。最小间隙较基础结果变化最大约0.049 mm，y跨度变化最大约0.058 mm；重叠判定不变。本轮不声称严格求出了连续全域的最小间隙或完成PSF/源积分收敛，只确认大幅负间隙对这次加密稳定。

同向多棱镜的色散能叠加，但同时扩大200–600 nm总谱图、改变角放大率和谱迹斜率。2×40°不是80°单棱镜的等效替代。棱镜不能按光纤编号另行产生独立色散通道；同波长的纤维分离仍来自入口场角、像宽和二维排布。棱镜可能改变其像间距/像宽，不能假设增加块数必然改善分离。

## 一致性检查与验证等级

与冻结的真实Optiland光线数据对照：入口OAP反射方向最大分量差9.99e−16；60°棱镜面法向差1.78e−16；m65三个波长的光栅和双面棱镜出射方向最大分量差1.78e−15。只证明该方向模型与这些原生交互一致，不证明新棱镜整机已运行。

L1：已保存并运行全部有效计算代码并产出数据。有限L2：已有原生交互一致性及三候选采样加密复核，支持所测试设计族存在重叠的判断。未达到新整机原生验证或硬件L3；未穷举偏离最小偏向、棱镜绕轴旋转、多材料组合及其他像面重排设计，不能据此宣布任意交叉色散方案都不可能。

## 下一步设计含义

应联合调整有限芯像宽、五纤排列在色散/交叉色散方向的投影、相邻级次间距及CCD布局，再把棱镜顶角作为联动变量。像切分/入口重排也应纳入候选。单纯减小入口像同时会改变角度/口径需求，必须保留全NA接受率预算；不能靠缩小芯或丢弃光线制造分离。需先得到可行的二维包络，再运行新原生Optiland整机，验证实体口径、遮挡、CCD及功率，最后再补波动PSF和分辨率。

## 证据与文献

- 数据：`work/01_simulation_models/cross_prism_five_fiber_angle_20261113_v1/results/`。
- 代码及复现：同任务`calculation/REPRODUCE.md`；来源冻结`frozen_inputs_v2.json`。
- CaF2：[Corning Code9575材料表](https://www.sydor.com/wp-content/uploads/Corning-Calcium-Fluoride-CaF2.pdf)，使用冻结四项Sellmeier系数，不将材料表当成整机性能证据。
- 棱镜关系：[University of Arizona, Dispersing Prisms](https://wp.optics.arizona.edu/jgreivenkamp/wp-content/uploads/sites/11/2019/08/502-18-Dispersing-Prisms.pdf)。具体数值为本轮计算。
'''
(W/'FINAL_REVIEW.md').write_text(report,encoding='utf8')
readme='''# 复现说明

任务：TASK_CROSS_PRISM_FIVE_FIBER_ANGLE_20261113_01。
工作目录：仓库根目录。Python3.12.4，NumPy1.26.4；另需SciPy和matplotlib。无随机采样，全部固定网格。

PowerShell环境：`$env:OPENBLAS_NUM_THREADS='1'`。
解释器：`work/06_environment/open_optics_validation_20261001/Scripts/python.exe`，参数`-B -X utf8`。
按以下顺序以该解释器运行本目录文件：

1. `prism_model_v2.py`：材料、固定姿态Snell和一阶预算。
2. `scan_vector_v1.py`：19候选88级扫描、原生交互一致性。
3. `refine_validation_v1.py`：三候选65波长/16边界加密及200 nm有限场临界。
4. `finalize_report_v1.py`：元数据更正副本v2、报告、图、输入核验、清单。

输出位于同任务`results/`及wiki项目目录。参数来自`frozen_inputs_v2.json`列举的本地文件及其SHA256；源文件只读。

`prism_model_v1.py`是保留的失败初稿，存在未匹配括号，未产生有效科学结果；不得作为执行入口。v2修复并实际执行。
`refinement_validation_v1.json`中每例method字符串沿用基础扫描33点，顶层正确记录65点；实际support count8265400与代码一致。finalizer保留原始v1，生成明确标注65点的v2。
本模型使用无限口径棱镜界面和统一理想f450相机；不是新增原生Optiland整机，不计算光学效率、衍射PSF或绝对分辨率。有效代码执行及有限一致性复核完成；详细边界见FINAL_REVIEW.md。
'''
(HERE/'REPRODUCE.md').write_text(readme,encoding='utf8')
(W/'sources.md').write_text('# 来源\n\n冻结输入及原生射线：`work/01_simulation_models/cross_prism_five_fiber_angle_20261113_v1/frozen_inputs_v2.json`，含用途相关处方、材料、级次表及两个原生对照NPZ的哈希。\n\n有效计算及复现：同任务`calculation/REPRODUCE.md`。结果和扫描条件见`results/vector_angle_scan_v1.json`、`refinement_validation_v2.json`、`native_interaction_validation_v1.json`。\n\n文献链接及适用范围见FINAL_REVIEW.md。\n',encoding='utf8')
(W/'log.md').write_text('# 2026-11-13\n\n仅当前五纤交叉色散角度计算，未修改原工程或派发线程。完成19候选方向扫描、3候选加密及临界角计算；保存初稿错误和更正元数据版本。冻结文件哈希复核通过。原生对照方向差<2e−15。未找到同时满足分离与当前CCD包络的候选，不放宽源芯/NA/带宽来消除失败。验证边界和剩余设计工作见FINAL_REVIEW.md。\n',encoding='utf8')
(W/'TASK_STATE.md').write_text('# 五纤交叉色散角度计算\n\n任务：TASK_CROSS_PRISM_FIVE_FIBER_ANGLE_20261113_01。\n\n状态：本轮计算与审查完成。19候选均未通过两类分离和当前CCD边界。有效代码、冻结输入、数据及复现说明已保存；旧工程只读；本轮未派发Optiland新任务。\n\nL1执行完成；有限L2原生交互一致性与加密复核完成。不能视为新整机原生验证、PSF/分辨率或≥40%总通量证明。\n\n关键路径：`work/01_simulation_models/cross_prism_five_fiber_angle_20261113_v1/`；结论：本目录FINAL_REVIEW.md。\n\n剩余：若继续设计，需联合入口有限芯像宽、五纤排布、交叉色散与CCD布局；不同材料/非最小偏向/绕轴布局未穷举。没有后台计算或待自动派发阶段。\n',encoding='utf8')
for file in ['prism_model_v2.py','scan_vector_v1.py','refine_validation_v1.py','finalize_report_v1.py']:compile((HERE/file).read_text(encoding='utf8'),str(HERE/file),'exec')
files=[]
for base in [T,W]:
 for p in sorted(base.rglob('*')):
  if p.is_file() and p.name!='final_manifest_v1.json':files.append({'path':p.relative_to(M.ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(T/'final_manifest_v1.json').write_text(json.dumps({'task_id':manifest['task_id'],'files':files,'valid_code_syntax_check':'pass; excluded preserved failed draft prism_model_v1.py','frozen_source_hash_check':'pass','validation':'L1 and limited L2 direction agreement / overlap sign under refinement only'},indent=2),encoding='utf8')
print(json.dumps({'report':str(W/'FINAL_REVIEW.md'),'files':len(files),'refined_cases':len(raw['cases']),'coarse_cases':len(coarse['cases']),'finite_200nm_apex_threshold':raw['finite_200nm_m131_apex_transmission_threshold_deg_bracket']}))
