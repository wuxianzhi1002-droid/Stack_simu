---
type: experiment
status: draft
created: 2026-09-22
updated: 2026-09-22
sources:
  - Optical_Architecture_Design_20260916.md
  - FreeSpace_CAD_v002_Stage02_Selection_20260922.md
  - ../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/
tags:
  - mechanical-cad
  - cadquery
  - reference-flat
---

# 自由空间机械模型 v003：阶段四交付与复现

## 交付结论

已执行 CadQuery 建模、实体检查、参数回归、STEP 导出/回读及真实 CAD 网格预览。交付的是**可重复生成的名义装配与尺寸驱动代理模型**，不是加工放行图，也不是已经闭合所有商业安装接口的实物总装。没有调用 SolidWorks。

最终交付构建：`20260922T032941Z_f99f41`。目录时间为 UTC，实际本地构建约为 2026-09-22 11:29。

- [完整装配 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/assembly.step)
- [RF 测量头子装配 STEP](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/measurement_head.step)
- [GLB 展示模型](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/assembly.glb)
- [构建入口](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/build_models.py)
- [集中参数](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/src/parameters.py)
- [装配逻辑](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/src/assembly.py)

STEP 实际头信息为 **AP214 / AUTOMOTIVE_DESIGN**，不是阶段二曾建议的 AP242。包含命名零件、层级及装配位姿；没有 SolidWorks 配合树或原生特征树。参数化设计意图保留在 Python 源码与坐标接口文件中。GLB 用于浏览，不替代精确 BRep/STEP。

## 本轮范围与证据

| 类别 | 本轮处理 |
|---|---|
| 用户已确认 | 自由空间方案；300 mm 硅片包络；固定单点；相对 RF 高度；理想名义装配；无 XY、无硅片装夹/装卸设计 |
| 继承设计输入 | 100 μm 腔；近真空 10–100 Pa 目标；低 NA；4 mm 照明；0.25 倍接收与约 200 μm ROI |
| 厂商证据 | 延用阶段二的 `component_sources.csv` 和已保存规格/机械图；没有从照片推尺寸 |
| 工程假设 | 基座、腔体、支承梁、托板、RF 上侧支承及未发布商业包络细节均为明确的设计/代理参数 |
| 当前未知 | 光机基准映射、部分商业安装足迹、光谱仪自由空间输入、CF 密封细节等，未自动升级为确认尺寸 |

商业来源：[阶段二器件表](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v002/stage02/component_sources.csv)。本轮未取得官方 STEP；注册表保持空，不把自行创建的模型标为厂商 CAD。

## 文件结构与职责

```text
free_space_v003/stage04/
  build_models.py                # 新输出目录、测试、检查、STEP/GLB/预览、审计信息
  requirements.txt              # 建模运行时版本
  test_models.py                # 7 项单元/回归测试
  src/
    parameters.py              # 工程参数与输入检查
    core.py                    # Part、右手坐标 Frame、几何基础函数
    layout.py                  # 中心光线反射/折射与装配位姿
    assembly.py                # 分组、命名和基准坐标装配
    validation.py              # 实体/孔系/间隙/名义干涉/回归
    preview.py                 # VTK 离屏渲染实际实体
    parts/
      base_plate.py            # 自定义底板与支座安装孔
      rf_cell.py               # RF 上侧支承环与三吊点
      rf_contact_pad.py        # RF 径向接触垫
      hanger_post.py           # RF 吊杆
      vacuum_body.py           # 概念腔体与端口通孔
      vacuum_lid.py            # 概念盖板与吊点孔
      pedestal.py              # 参数化立柱/脚座设计族
      support_plate.py         # 仪器托板及匹配立柱孔
      cantilever.py            # 光学件支承臂设计族
      entrance_adapter.py      # 待确认光谱入口的占位转接环
    vendor_models/
      official_registry.json   # 官方 STEP 来源/哈希/基准变换注册
      loader.py                # 已注册官方模型优先；否则明确代理
      oap.py                   # 解析 OAP 与 UPA 接口代理
      optics.py                # RF、光阑、窗口、镜座、快门代理
      envelopes.py             # 光源、光谱仪及辅助设备包络
  outputs/<独立构建编号>/
    assembly.step
    measurement_head.step
    assembly.glb
    parts/*.step               # 每个实例的局部坐标 STEP
    assembly_manifest.json
    coordinate_interfaces.json
    parameters_resolved.json
    optical_layout.json
    validation.json
    unit_test_results.txt
    environment.json
    requirements.lock.txt
    source_hashes.json
    unresolved_interfaces.json
    overview.png
    measurement_head.png
```

每种自制零件设计独立模块；立柱、托板、支承臂等同族零件复用模块并赋予不同编号。不为重复实例复制同一建模算法。最终构建另外附有 `unresolved_parameters.csv`：阶段二 21 项历史待确认记录加本轮 18 项明确代理参数，共 39 行。历史记录不因名义模型通过检查而自动关闭。

## 坐标与稳定接口

- 单位 mm，角度 degree。右手系：原点为 RF 下表面中心/名义 ROI 对应基准点；+Z 从 wafer 指向 RF，+X/+Y 在 RF 平面内。X×Y=Z。
- RF 下表面 `z=0`；wafer 顶面 `z=-gap_mm=-0.100`。本模型只给样品厚度包络，不绘制纳米级多层膜实体。
- 腔内入射角为 `gap_incidence_deg=0.1`；与 RF 上表面的 0.5° 楔角不同。RF 下表面和 wafer 顶面名义平行。
- 主测量光线靠近 Z 轴；三块 OAP 的折转方向由局部坐标变换确定，不把反射镜画成可透射器件。
- 命名接口包含 `top`、`back`、`mount_1..3`、`hanger_1..3`、`radial_clamp_1..3`、`lower` 等。局部及全局 `origin/x/y/z` 输出到 [coordinate_interfaces.json](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/coordinate_interfaces.json)。装配不依赖临时面编号。
- 装配名 `FS-RF-ASM-001__v003`；零件名、独立 STEP 文件名、清单均包含编号/版本，例如 `RF_CELL__FS-RFCELL-001__v003`。没有在光学表面刻字。
- 螺纹以名义圆柱孔和独立螺纹元数据表达，不含螺旋牙形；不能把孔径表示直接当成加工底孔尺寸。

## 几何实现与明确简化

1. **OAP**：不是平面盘。使用解析母抛物面回转/裁切，局部光学中心为零，焦点 `(-EFL,0,0)`，中心法线沿 `(-1,0,1)`。M1/M2 EFL 203.2 mm，M3 EFL 50.8 mm，口径 38.1 mm。3×4-40、PCD 22.225 mm 接口按已知尺寸表达；背面到光学中心偏置与孔系相对离轴方向仍未确认。
2. **RF/BS**：两个独立楔片实例，Ø25.4、名义厚 6.1、楔角 0.5°；6.1 mm 暂作为中心厚度，不能视为厂商厚度基准已确认。BS 负责入返分离，不参与目标腔形成。
3. **RF 支承**：上侧支承环、三吊杆、三个径向接触垫，支架/垫均不越过 RF 下基准面。径向垫是接触几何，不表示已设计预紧、保持力、蠕变或安全防脱。未绘制实物螺钉、垫圈和密封件。
4. **腔体**：内径 340、壁厚 10、底部 z=-55、盖板下表面 z=65 mm；是可参数化的独立近真空包络设计。窗口法兰只保留已知外径与通光尺寸，未知 CF 刀口/孔系不猜画。
5. **外部支承**：支承臂与托板用器件包络接触面定位；托板底部立柱孔相互匹配。托板到真实灯头/光谱仪的安装孔仍待厂家资料，OAP 适配座到自制梁的实际夹紧结构亦未完成。
6. **仪器与附件**：光源/光谱仪以已知外形包络为主；光谱仪橙色大包络不是内部光学结构。CCD 为独立保留空间，监视相机、功率监测、控制器与压力计等停放表示，不声称已接入诊断光路或真空管路。
7. **光线**：中心线穿过 RF 楔片、窗口、BS 时按 Snell 定律计算；使用固定折射率 1.47。M2 共轭使用近轴折合距离，非完整宽带像差计算，尤其没有认证 45° 平板引起的像散、色散或通量。

4 mm 照明、5.08 mm 接收光瞳及 0.05 mm 像方 field stop 仍是设计值；0.25 倍给出 0.20 mm 名义 ROI。它们没有经过本轮完整光线追迹或波动光学验证。预览中的细线是中心线，不是严格光束包络。

## 参数修改与复现

构建逻辑不需要 SolidWorks/FreeCAD GUI。可在 Python 3.12 的独立环境安装 `requirements.txt` 后，在 `stage04` 下运行：

```powershell
python -m pip install -r requirements.txt
python build_models.py
python -m unittest test_models -v
```

每次建立新的时间戳输出目录；显式指定 `--output` 时，非空目录会被拒绝，避免覆盖。可用 JSON 文件覆盖 `Parameters` 字段，例如 `{"gap_mm": 0.15, "field_stop_diameter_mm": 0.04}`，然后：

```powershell
python build_models.py --overrides my_parameters.json
```

上例改变 gap 与 ROI，不会改变原源文件或旧模型。它仅说明参数接口，不证明任意组合都满足装配/光学要求；重建后必须查看 `validation.json` 的干涉和检查结果。`--no-preview` 可跳过离屏渲染；`--skip-collision-screen` 只适合快速迭代，不作为装配检查通过。

本机已验证运行时为 `C:\Users\wuxianzhi\AppData\Local\Temp\.ansys\cq4\env\Scripts\python.exe`，CadQuery 2.6.1、OCP 7.8.1.1.post1、VTK 9.3.1。其位置属于临时目录，可能被系统清理；长期使用应按锁定依赖重建在用户选择的短路径环境。本轮安装没有修改系统 Python 包，也没有调用本机 SolidWorks。完整版本见输出 `environment.json` 和 `requirements.lock.txt`。

Windows 中文路径的 STEP 导出先使用该短路径临时区，再按哈希复制回项目；独立零件都执行 STEP 回读。`review_tools` 只是未知尺寸表的辅助整理工具，不是建模运行时依赖；普通 Python 构建持续输出最新参数和未知接口 JSON，CSV 是本次交付快照，参数变更后需同步复核。

### 以后取得官方 STEP 时

把 STEP 放入 `src/vendor_models/` 或注册表相对路径，使用阶段二 component_id 注册：`file`、`sha256`、`manufacturer_url`、`alignment_verified`、`native_to_part_translation_mm`、`native_to_part_rotation_deg`。

必须先验证原厂单位及原生基准到本项目命名接口的刚体变换，再设置 `alignment_verified=true`。载入器验证哈希并替换代理实体；仍需人工核对保留的命名孔系/基准是否与该型号实际实体相符，不能仅靠布尔标志认证接口。注册项错误会报错，不悄悄降级为代理。测试中的 STEP 是测试夹具，不是获取到的厂商文件。

## 已实际执行的检查

| 检查 | 最终结果 | 限定条件 |
|---|---|---|
| BRep 有效性/正体积 | 62/62 实例有效 | 包括商业代理、包络与保留空间，不是 62 种可采购件 |
| 坐标接口 | 全部正交归一 | 稳定命名接口，不是实物 CMM 认证 |
| RF–wafer gap | 0.09999999999999998 mm | 名义几何，与 0.100 mm 数值一致 |
| RF 支架下侵 | 未发现 | RF 支承环及三个接触垫均在 z>0 |
| OAP 背孔/适配件 | 3 对组件孔系一致 | 未确认的光学—机械基准偏置不因此变成已知 |
| OAP 中心反射方向 | 最大向量误差约 2.54e-14 | 中心反射律，不是全光束追迹 |
| 实体干涉 | 21 对包围盒候选；0 对实体体积干涉；0 个布尔错误 | 体积阈值 1e-5 mm³，不含紧固件/线缆/公差/操作空间 |
| 零件 STEP 回读 | 62/62 有效；最大相对体积差 4.13e-9 | 使用 1e-9 积分容差；不等于几何精度认证 |
| 总装/测量头 STEP 回读 | 分别 62 / 9 个实体 | AP214，层级和命名保留 |
| 单元测试 | 7/7 通过 | 包括坐标、楔片、OAP、参数更新、未知参数拒绝、角度布局、STEP 注册完整性 |
| 参数回归 | RF 口径/内孔、楔角、gap、field stop 修改后通过；错误净空/腔径被拒绝 | 有限代表性变更，不是全参数空间证明 |
| 可视检查 | 总览与测量头预览已打开核对 | 总览为隐藏腔体/盖板/底板等的展示视图，STEP 中仍保留 |

证据：[validation.json](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/validation.json)、[测试日志](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/unit_test_results.txt)、[实例清单](../../work/01_simulation_models/04_Mechanical_CAD/free_space_v003/stage04/outputs/20260922T032941Z_f99f41/assembly_manifest.json)。测试日志中的字体及 ezdxf 缓存目录警告未导致测试或模型失败。

## 风险、限制与保留记录

本轮完成阶段四的脚本和名义实体交付，**未完成**真实安装接口确认、刚度/重力/热漂移、制造公差、真空密封/强度/屈曲、全面光束遮挡、200–600 nm 成像、TMM 与实际系统闭合、抗碰撞装卸或 10–100 Pa 实验认证。特别是没有晶圆支承，wafer 位姿是输入条件，不是可直接搭建的悬浮样品机械方案。

腔盖吊点孔、窗口、泵口和压力口的实际密封方式必须后续设计。真空压差下的盖板厚度不能只根据本次 CAD 名义厚度采购加工。参考面稳定性/应力也未因假设理想装配而获得验证。

初期构建 `20260922T031959Z_268ad4` 保留了默认积分容差导致的 STEP 体积回读门槛失败；`20260922T032207Z_c653e6` 保留辅助控制器包络干涉；中间成功版本 `20260922T032429Z_6c85a3` 不作为最终交付。没有删除历史产物。最终版本补齐托板立柱孔与预览取景，并保存测试日志。

原实验设计报告 SHA256 仍为 `B9D92A92CA77A392501A2AAD153497C34FAF8CDE4BB21F652BAF9E9EA58D606B`；v001、v002 及原仿真资产未覆盖。

## 官方软件文档

建模、装配与导出接口采用 [CadQuery 安装文档](https://cadquery.readthedocs.io/en/latest/installation.html)、[装配文档](https://cadquery.readthedocs.io/en/latest/assy.html) 和 [导入导出文档](https://cadquery.readthedocs.io/en/latest/importexport.html)。版本固定为本机实际验证的 2.6.1；当前在线文档可能对应后续版本，复现时以锁定运行时为准。
