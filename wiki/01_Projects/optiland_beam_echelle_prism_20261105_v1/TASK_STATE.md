# Optiland 光束—阶梯光栅—棱镜阶段状态

## 目标

在本地 Optiland 新建单独模型，仅表达准直光束、反射阶梯光栅和交叉色散棱镜，不加入透镜、探测器或整机验收。

## 阶段与进度

- 阶段：Step 1 几何光线模型已生成，L1 运行与路径检查通过。
- 已完成：读取 Optiland 本地版本、原生 grating 表面和材料 API；读取 COMSOL Step 1 的必要参数；创建顺序光学系统；完成 21 条光线的三波长追迹；导出原生模型字典、CSV、JSON、静态三维图和复现说明；另新增离线交互式 HTML 光路查看器。
- 通过的检查：21/21 到达棱镜出射界面；无非有限位置/方向；顺序为光栅、棱镜入射面、棱镜出射面；入射光束未提前进入棱镜；N-BK7 折射率 523 nm 为 1.5199836、529 nm 为 1.5196401；棱镜之后增加横向 y 色散。
- 版本注意：本地发行包元数据是 0.6.2，但 `optiland.__version__` 显示 0.6.1；两个值均已保存，需视为环境版本标识不一致。

## 关键文件

- 模型代码：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/run_model.py`
- Optiland 原生对象序列化：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/optiland_native_model.json`
- 结果摘要：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/ray_summary.json`
- 追迹记录：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/ray_paths.csv`
- 静态图：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/optiland_beam_grating_prism_3d.png`
- 交互 HTML：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/optiland_beam_grating_prism_interactive.html`
- HTML 生成代码：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/make_interactive_html.py`
- 复现：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/REPRODUCE.md`
- SHA-256 清单：`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/manifest.json`

## 参数来源与边界

COMSOL 父步骤仅作为只读参数来源：`work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/BuildBeamGratingPrismV3.java` 与 `REPRODUCE.md`。主要复用 1.5 mm 光束、523/526/529 nm、68 级、20 um 周期、64.93 度倾角量级、N-BK7、约 2 度棱镜楔角、6 mm 宽度和 5 mm 量级厚度。Optiland 的坐标符号和沟槽方向是兼容追迹所作的映射假设，未证明与 COMSOL 工作平面变换完全相同。

棱镜在 Optiland 中由两个原生平面折射界面及 6 x 6 mm 矩形孔径表示。三维图的棱镜块是绘图外形，不是原生实体体积；侧面几何与遮挡未求解。Optiland 阶梯光栅是理想光栅相位/衍射面，不是实际台阶刻槽实体。

当前为 L1 几何追迹验证。没有计算效率、PSF/FWHM、分辨率、连续波段、级次交接或 200–600 nm 验收。


## 用户指定的新阶段：Step 1 光栅单元（2026-11-05）

当前优先目标调整为：只建立“准直平行光束 → 反射阶梯光栅”的可运行步骤，不加入多光纤、棱镜、成像镜或探测器。隔离模型与产物位于 `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/`。运行及 L1 检查通过：21/21 条原生代表光线到达参考面；解析 200–600 nm 波长—级次网格包含 76,190 个组合，其中 41,805 个传播解。交互 HTML 已生成并通过静态资源检查，未做浏览器视觉验收。

参数警示：沿用项目来源的 d=20 μm（50 线/mm）、α=64.93° 时，传播级次端点范围为 200 nm：1–190，600 nm：1–63，Littrow 连续级次约 181.16 和 60.39。这与系统概述的 m≈2000–6000 不一致，当前模型不满足该高阶参数目标。Optiland 原生追迹固定 m=68，仅是单级次代表光线演示；其余多级次范围由解析方程生成。该结果为 L1 几何/方程验证，不代表分辨率或全带接收验收。
