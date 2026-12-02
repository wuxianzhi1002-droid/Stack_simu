# 本机复现

在仓库根目录执行，`--output` 需使用一个尚不存在的路径。

```powershell
& '.\work\06_environment\open_optics_validation_20261001\Scripts\python.exe' -B -X utf8 work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/model.py --output work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_replay
```

本次环境为 Windows Python 3.12.4、Optiland 0.6.2、NumPy 1.26.4、SciPy 1.13.1、Matplotlib 3.8.4。使用 CPU 和 NumPy 后端，无随机数。中文图在 Windows 使用微软雅黑，其他系统需可用的 Noto Sans CJK SC。源码包含用于选取名义新几何的小规模确定性求解。其后所有波长、物点和镜位共用该几何。

运行读取阶段一保存的几何与芯位、冻结样品配置和三波长折射率元数据。完整依赖路径及实际输入文件 SHA-256 写在 `geometry.json`。参照 ZMX、概念图、冻结 TMM 和 wiki 内容作为参数证据。入口直接构造并追迹 Optiland 表面，在每一支的 P1 终点沿相应方向进入同一共用中继。几何计算使用 mm，Optiland 波长输入使用 µm。

运行生成 `geometry.json`、`validation.json`、逐面 `ray_traces.json`、`roi_hits.csv`、`scan_opd.csv`、400 nm 原生模型及两张光路图（PNG/PDF）。原生模型用 `optiland.fileio.load_optiland_file` 读回并重追中心线。Optiland 其原生 JSON 对平面曲率使用 `Infinity`，请使用其原生读取器。完整三波长重跑应使用 `model.py`，而各独立序列的组合和 P1 坐标变换见同一入口。

本次验证执行了保存旧中继五个中心交点的复演、中心与四个离轴点各五个独立入瞳方向、200/400/600 nm 的 −4/0/+4 mm 几何扫描、原生文件读回、折镜入射遮挡、五芯命中和两类扫描 OPD 增量。输出用于名义几何初筛。详细数值、依据和限制见 `wiki/01_Projects/Michelson_Sample_Arm_Optiland_20261128/报告.md`。
