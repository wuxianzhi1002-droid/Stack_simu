# B2_READY — TASK_OPTILAND_MAROONX_UNSLICED_20261116_01

本阶段 B2_ONLY 多波长/多级次上游几何 pilot 已完成，等待父线程独立审查；按授权范围在此停止。

## 执行结果

- 复用已审查 B1，不重跑 B1。B2 仅追 source → 有限主 OAP → native echelle → 同镜返回 → 固定 fold → native relay OAP；未新增 grism/camera/CCD。
- 33 个固定 pilot case（200–600 nm锚点及指定 m=41,42,55,70,71,90,122,123 的 FSR lo/mid/hi）全部运行成功。采用固定全局 Rx=0.5° 的准 Littrow 常数 K=24563.51342754 mm·nm，FSR边界的相邻 m 分开保留。
- 每 case 23,445 条记录：15,360物理源（每纤完整权重1、接受0.4、拒绝0.6）加8,085个零物理权重几何control（每纤33×49）。所有 case 拒绝源保持无效；接受科学源与几何control通过至 relay 出射。
- 逐级最小正 t、局部足迹和失光原因保存在每case NPZ/JSON；原始 p/d 数组在NPZ，不在汇总 JSON 重复。ray_id唯一且m/λ标签通过父线程 catalog audit。
- 固定 fold clear half=(180,10)mm、背板30mm；中心/法线/focus不变。主/relay OAP clear radius=300mm保留为保守口径，不宣称最小需求。

## 尺寸 sampled support

父线程对全部33个原始NPZ的独立native/body audit确认声明的30mm实体路径无碰撞，最大几何残差约1.06e-12。其采样包络显示：主 OAP 第一次入射所需半径约49.290mm；同主镜回程约104.746mm；relay OAP约249.130mm；echelle最大局部半宽约191.489×47.783mm；fold约151.230×6.929mm。当前口径分别300mm、echelle半宽250×100mm、fold半宽180×10mm，采样余量为正；最小余量是fold v方向约3.071mm。以上是有限离散 pilot 的 sampled support，不是连续场严格边界或加工规格。

共同观察平面 pilot 结果：中心[-299.627864,-615.319112,1082.514025]mm，法线(0,-1,0)，距 relay patch 沿轴1696.314mm；165个case×fiber质心span约6.333×3.516mm，bundle包络约130.218×96.678mm。它是跨pilot的一处固定候选观察面，**不是收敛的全带 true-white-pupil 证明**。

## 验证边界

B2提供L1 native执行和父线程独立有限几何L2子集检查。33个离散case与边界control不能证明200–600nm连续全带、不连续级次及所有场点收敛。未运行grism、camera、CCD、PSF/F2或分辨率验收，物理光栅/镀膜效率未知；Optiland phase efficiency=1仅用于选定native分支，不是物理透过率。整体B尚未通过。本文件交付后停止，不启动B3。

代码、几何、逐case raw、日志、checkpoint、复现说明及SHA256清单见本 `executor/b2/`。v1/v2探索输出和编译/运行失败记录均保留，不作为正式v5结果。


## 实体方向元数据更正

使用 `fixed_geometry_entities_v2.json` 作为当前实体定义。保留 `fixed_geometry_entities_v1.json` 原样；v1中两个OAP背板曾误写为沿+local axis，v2按独立shell审计明确为 `z_sag(x,y)-30 mm <= z <= z_sag(x,y)`，位于反射面的−local-z侧。Echelle与fold平面背板仍为 `0 <= local normal depth <= 30 mm`。这是元数据一致性更正，不改变B2参数、代码、raw或追迹结果。最终SHA256清单为 `manifest_B2_v2.json`。
