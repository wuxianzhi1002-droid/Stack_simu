# 结构布局图导出复现说明

日期：2026-11-18。任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。

本次仅按用户要求导出当前 MAROON-X 启发的五纤双臂冻结参考结构，不重新追迹、求解、采样光源、映射相机或优化参数。没有修改原始数据和冻结配置。

## 输出与实际代码

本文件同目录：
- `optical_layout_overview.png`、`optical_layout_overview.svg`：中文标注三维总览，包含元件编号、主要口径及光路顺序。
- `optical_layout_orthographic.png`、`optical_layout_orthographic.svg`：X–Y / Y–Z / X–Z 正交视图，各图内坐标轴等比例。
- `optiland_native_3d.png`：Optiland 原生 Surface3D 曲面演员的 VTK 离屏直接渲染，辅助查看。
- `export_layout_no_trace_v1.py`：本次实际执行的完整导出代码。
- `export_manifest.json`：输入 / 图像 / 脚本 SHA256、条件、光线数、版本及追迹禁用记录。

## 环境与执行命令

工作目录为仓库根目录。Python 3.12.4，Optiland 0.6.2，NumPy、SciPy、Matplotlib、VTK；中文字体使用 Windows 微软雅黑。没有安装或修改依赖。

```powershell
work/06_environment/open_optics_validation_20261001/Scripts/python.exe -u -B -X utf8 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/layout_export_20261118_v1/export_layout_no_trace_v1.py
```

脚本仅写本独立导出目录。重复执行会更新本目录导出图和清单，不覆盖 executor、dispatch 或历史仿真结果。无需随机种子；没有随机操作。

## 读取的模型与数据

目录均相对任务根目录：

- `executor/b2/stageB_b2_parameters_v1.json` 和 `review/native_relay_cross_smoke_v1.json`：仅取已冻结的上游曲面构造、折转镜及中继镜坐标；该历史 smoke 文件的早期棱栅/瞳参考不用于下游布局。
- `executor/b2/run_b2_upstream_pilot_v5.py`：只调用原生曲面构造函数，不调用 run_case / sample_case。
- `dispatch/stage_B3_fixed_routing_candidate_v1.json`、`executor/caf2_source_reference.json`、`executor/b3b/run_b3b_native_frozen_v1.py`：只构造冻结分色面、棱栅曲面；固定出口面位置按原构造计算，不传播光线。
- `executor/b4b/results/B4b_fixed_camera_frame_f275_v1.json`：相机参考口径、中心与轴；实际焦距仍为 275 mm，不使用旧参数文件中的 252.5866 mm。
- `executor/b4c/results/B4c_final_pose_v3.json`：核对固定最终参考面约定；CCD 绘图直接读取现存 mapped NPZ 中最终中心 / 像元轴 / 法线，不重新映射。
- `executor/c1b_post/results/C1b_post_case_index_v1.json`：选择 6 个已有条件，读取其 native_B2_raw、native_B3_raw、mapped_raw 并核对清单哈希。具体波长和文件详见 export_manifest.json。

每个已有条件显示五根光纤芯中心上已保存的 5 个角度控制：中心与 4 个边界方向，共 150 条已存历史。按 ray_id 连接上游、棱栅、相机和 CCD；不是新生成的光线，也不是全光束包络。

## 禁止重新追迹的实现与验证边界

未调用默认 Optic.draw / draw3D / Viewer.view，因为这些入口会重新追迹。调用底层 Optiland `Surface3D.get_surface`，然后用 VTK 渲染并从同一原生演员提取全局曲面网格，用 Matplotlib 叠加中文标注和已存路径。33×33 网格仅用于曲面显示细分，与光源 / 狭缝 / 瞳面采样无关。

运行期间通过 sys.setprofile 对 Optiland 的 trace / trace_* 函数设置阻断。实际执行成功，新增追迹调用 0，结束时重新核对全部登记输入哈希未改变。输出已打开目视检查，修正了数字重叠、缺字及图例间距。

本次为 L1 导图验证，不新增 L2 / L3 证据，也不改变原分辨率审查结论。入口中继尚无实体镜片处方，故只标伪狭缝像面；理想相机只画参考口径和最终 CCD，不虚构真实透镜。分色为理想薄面；棱栅为既有有限曲面。图中仅为光学面位置及口径，未包含镜架 / 外壳 / 装调空间；不得视为整机机械尺寸。
