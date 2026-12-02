---
type: experiment
status: draft
created: 2026-10-20
updated: 2026-10-20
sources:
  - ../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/
  - ../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/
  - ../../work/05_reference_materials/commercial_optical_train_20261020_v1/collection_01/
tags: [commercial-optics, OAP, RF, POP, nominal-model, partial-validation]
---

# 新商用照明光路：实际连接与三波长复场检查

## 当前结论

后续状态（2026-10-20）：用户已批准普通铝镜、尺寸约束高斯源和理想接收端的工程参考，并明确之后不再等待真实参数。[有限源工程全谱版本与实际进度](Commercial_Engineering_Fullband_20261020.md)独立记录；下文三波长结果仍按原资格边界保留，不自动升级为全谱或实机验证。

按用户“第一种”选择，不恢复旧实机，独立建立了新的商用元件名义光路，使用 ZOS-API 实际追迹和 POP，再将 RF 入射复场送入二维腔、薄膜 TMM 和固定五 ROI 接收计算。**当前只完成 200/400/600 nm 的中心相干点模式控制，没有生成 200–600 nm 连续全谱，也没有完成 EQ99X 有限源模式积分。** 文件夹中的 fullband 是任务目标，不是完成状态。

现有网页、原 CPU/GPU 科学文件及其他远程任务未改；本轮没有提交远程作业，没有删除文件。没有使用 Stack_Final.zmx / Stack_Final_2.zmx。

当前边界：原厂 OAP 文件没有实际 DUV 多层镀膜的复数 Jones 参数；局部控制显式使用软件普通铝镜默认模型。已向用户确认：是否允许普通铝镜近似、厂家尺寸约束的非相干高斯源假设和原理想接收端，先形成**工程参考全谱**。确认前不把局部计算扩充成“真实商用品全谱”。本页不把缺失数据解释为厂家永久无法提供。

## 名义设计

```text
EQ99X 有效发光面（名义 OAP 焦面，内部窗/灯泡相位未知）
  → Edmund #25-469 OAP，EFL203.2mm，真实名义有效边界
  → 距 OAP 中心50mm处 D1mm 光阑
  → 30mm → 45°未镀膜楔形取光片 #34-242，厚3mm，楔角0.5°
  → 100mm → 同型号 RF 窗上表面 → 3mm玻璃传播
  → RF 下表面内侧的复场（玻璃侧）
  → Python RF下界面/气隙/四层薄膜/13路径
  → 原固定NA0.0125理想接收模型、五ROI
```

- OAP 名义 D25.4mm、90°偏轴、R203.2mm、conic=-1；按图纸90%有效直径22.86mm。母抛物面的圆形有效区域在切平面表示中使用对应偏心椭圆，不再用旧100mm计算口径冒充实物口径。原厂下载与反向坐标重表达见[前序报告](Commercial_OAP_EQ99X_Validation_20261019.md)。[厂家页面](https://www.edmundoptics.com/p/254mm-dia-x-2032mm-efl-enhanced-deep-uv-duv-90-off-axis-mirror/51231/)。
- #34-242 为D25mm、有效口径22.5mm、3mm厚、0.5°楔角、未镀膜 Corning7980 窗；这里只采用厂家名义尺寸，不含装调误差或批次实测。[厂家参数](https://www.edmundoptics.com/p/25mm-dia-uncoated-fused-silica-wedged-window/3629/)。
- 400nm 一次性机械对准：RF安装角Y=-1.25164957129937°，局部偏心X=-1.8479084340351568mm；之后不随波长重新瞄准。RF法向坐标中的出射空气等效中心角目标为0.1°。保留色散导致的走离与倾角变化，不额外添加人工转向相位。
- 源控制是中心高斯相干模式，OAP束径参数为半径8mm；每个确定偏振在上游配置1W，仅为**相对标定**，不是 EQ99X 的实际输出瓦数。厂家给出的100×180µm FWHM 约束尚未转换为本次完整的非相干模式积分；灯泡、源窗、光谱与空间统计也不是实测输入。[厂家FAQ](https://www.energetiq.com/faq)。

## 已实际发现并修复的问题

1. **输出面方向**：旧OAP控制最后坐标面的法向与光传播相反；新的输出坐标转为沿实际全局+Y方向，后续表面均沿正传播方向。旧文件保留。
2. **200nm材料范围**：安装的通用F_SILICA目录只允许210nm起，第一轮200nm追迹失败，不强行忽略。改为CORNING目录C79-80（7980 KrF，目录185–1120nm）；199/200/400/600/601nm追迹均有效、正向、状态无警告。
3. **介质一致性**：C79-80不是旧Malitson石英的数值同义词。400nm分别为1.470127387399971和1.4701161185594052。`c79_cavity.py`独立构造新RF介质版本，使用同一个C79折射率；仅复制构造函数命名空间，不改原`indices`对象、原公式和文件。此变化是明确的新材料模型，不宣称与旧模型数值恒等。
4. **缩窗保功率**：直接让POP把大光束窗口缩至1.6mm，会保留原总功率；不能据此作为真实截光光量。改为先导出光滑OAP场、按样本面积做复数插值，在细网格只应用一次D1mm光阑；截掉的光量不重归一化。
5. **输入文件功率**：POP读取原ZBF头效率时不等于读取原始场的积分功率。现在显式指定独立积分得到的截光后功率，并逐输入面读回。
6. **重复截光**：起始文件已有亚像素孔径，再让POP表面二次截边会改变场形。严格保持相同上游coarse1024/fine2048/W6.4mm及RF512/W1.6mm后，400nm五ROI最大比值改变7.058812807014814e-5，超过2e-5。新v3在下游计算起点不再重复裁边；真实D1mm已在输入文件应用一次。上下游实际ZMX均保存，旧失败不覆盖。早期audit_01/02的7.06018e-5还混合了上游512→1024变化，不能作为单因素归因；audit_03已明确纠正。

## 实际数值结果

所有检查保持float64/complex128、原13路径、固定接收轴、pupil128×512、ROI24×96，气隙100µm、薄膜30/10/40/40nm、β=(0.0008°,0.0006°)。本节都是指定点的检查，**不是全波段收敛结论**。

| 检查 | 实际最大差/结果 | 状态 |
|---|---|---|
| 199/200/400/600/601nm正向几何/材料范围 | 五波长全部有效，无状态警告 | 通过局部追迹 |
| 解析倾斜平面波→RF映射 | 复场最大绝对差1.2892842549786736e-11 | 通过实现控制；非原生POP三维轴验证 |
| 单次光阑输入功率读回 | 相对差≤1.2656542480726785e-14 | 通过 |
| RF网格512→1024，W1.6mm，三个波长x偏振 | 五ROI比值最大2.3721398185738707e-6 | 低于2e-5 |
| 上游窗口3.2mm/1024→6.4mm/2048，同dx，三个波长x偏振 | 五ROI比值最大1.0735920931148613e-6 | 低于2e-5 |
| 实际24份腔NPZ读回 | 形状、有限性、Gram重建比值闭合 | 通过 |
| 相同网格下重复光阑与单次光阑差 | 最大7.058812807014814e-5 | 旧结果不放行 |
| 200–600nm全谱/独立谱留出/完整ILS | 未执行 | 不赋予资格 |
| EQ99X非相干有限源与积分收敛 | 未执行 | 不赋予资格 |

v3单次光阑、x偏振、1W上游相对标定：200/400/600nm截光后功率分别约7.46939/7.46957/7.46983mW，RF内侧约6.97746/7.10217/7.11994mW。它们使用普通铝镜、透明C79体材料假设和指定主传播分支，不是商品整机通量实测；目录C79记录没有IT体吸收表，不能把默认透明当实物吸收已验证。`raw_sample/reference`中未除电磁常数的通量单位也不应误写为W。

![三个波长的名义RF入射复场](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/audit_03/nominal_RF_fields.png)

## 相位与坐标合同

原生ZBF仍使用已控制过的近束腰相位口径，转换至exp(-iωt)；本次RF端均处于pilot Rayleigh范围内，拒绝未知参考球恢复。新映射使用实际主光线、实际POP阵列中心、平面波波矢旋转、纵向电场和NUFFT投影；不沿用旧理想中继/人为相位坡度/零距离空气→玻璃接口。

当前`rf_map.py`仅支持中心子午平面链，明确拒绝非子午面。解析映射误差小不等于原生POP三维轴已验证；离轴源点、双轴坐标和源模式还需实际控制。[POP官方说明](https://ansyshelp.ansys.com/public/Views/Secured/Zemax/v251/en/OpticStudio_User_Guide/OpticStudio_Help/topics/Physical_Optics_Propagation_POP_Results.html)明确阵列XY轴不必与终面局部XY同向，不能据中心模式通过就扩充到所有源点。

## 本地代码、证据和复现

- 代码：[commercial_optical_train_fullband_20261020_v1](../../work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/)。逐文件功能/验证状态见[代码索引](../05_CodeNotes/Analysis_Code_Function_Index.md)。
- 主要报告：[audit_03/delivery_audit.json](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/audit_03/delivery_audit.json)，含源码哈希、环境、各输入报告哈希、24份NPZ读回、严格同条件失败对照，以及独立组合复现的6份额外NPZ读回。
- 几何：`ray_audit_01`为200nm范围失败；`ray_audit_02`通过五波长实际追迹，保存逐λZMX/原始光线和全局矩阵。
- POP：`pop_smoke_01`接口枚举失败，`pop_smoke_02`为缩窗保功率诊断；`split_smoke_01`输入功率错误，`split_smoke_02/split_sampling_03`含重复截边；这些全部保留，不作为最终光场。
- 当前光场：`split_single_stop_04`为1024/3.2mm，`split_single_stop_05`为2048/6.4mm；各含实际使用的上下游ZMX、CFG、原生OAP和RF ZBF、实际光阑输入文件及SHA256。
- 当前腔结果：`cavity_single_stop_04/05/06`，分别为基线、上游扩大窗、RF网格加密。只有三个波长、不是连续光谱。此前`cavity_smoke_01/02`与`cavity_sampling_03`仅用于诊断。
- 官方HTML及实际使用材料记录：[collection_01](../../work/05_reference_materials/commercial_optical_train_20261020_v1/collection_01/)。`catalog_sources.json`含URL/本地路径/hash/目录行号。早期`nominal_train.py`元数据中OAP页面slug误写；没有使用那个URL下载模型，审计已更正为本页厂家链接，几何与原厂下载模型不受影响。
- [source_freeze_05/source_environment_manifest.json](../../work/04_results_and_datasets/commercial_optical_train_fullband_20261020_v1/source_freeze_05/source_environment_manifest.json)：26个本次本地文件及19个实际引用的小型源码/原厂模型，共45份副本逐文件hash；外部安装DLL/玻璃/镀膜目录仅hash不复制，不复制环境。前两版深路径复制/读回失败，原目录和源码保留，由扩展Windows路径v3修复；这个源码快照不冒充便携软件安装包。

在仓库根目录执行：

```powershell
powershell -NoProfile -File work/02_analysis_code/commercial_optical_train_fullband_20261020_v1/reproduce_controls.ps1 -OutputRoot D:/temp/new_nominal_controls_run01
```

这是三波长控制复现入口，不是全谱入口；必须使用未存在的输出目录，逐阶段stdout/stderr保留。**本轮已经实际执行完整组合入口**，结果在`reproduction_01/`：重新打开独立Zemax实例、三波长双偏振原生导出、光阑输入、RF/腔、解析测试全部完成；6份腔NPZ均有限，其中三个x偏振RF复数组与独立基线逐值全等、五ROI比值最大差0。y偏振本轮完成实际新导出与有限性检查，不冒称有第二份独立y基线。Zemax用项目现有pythonnet环境/安装软件，自建并关闭独立API实例；腔计算用项目原科学Python环境，NumPy1.26.4/SciPy1.13.1/finufft2.4.1。没有复制环境、安装包、保存密码或重启网页。

## 完成工程全谱前的剩余条件

1. 用户接受显式标注的名义近似，或补充实际DUV复数镀膜/源输入资料；不从反射率强度曲线凭空推导相位。
2. 实际离轴源点、原生POP三维坐标/偏振控制；有限源各模式独立传播并按功率相加，不相加复场。
3. 全波段原生场的波长插值及独立留出、模式积分和空间检查，仍用2e-5，不从三点画连线冒充全谱。
4. 五ROI完整200–600nm/0.02nm样品与参考功率分别通过原源/QE/完整ILS后相除，再读回验证。
5. 接收端仍为原理想模型；RF上表面反馈、多余反射和取光回程尚未完整建模。即使名义全谱生成完成，也不称“真实整机已验证”或实验精度。
