# v57 光学结构示意图复现说明

## 输入与身份

- TASK_ID：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- 输入：`work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx`。
- 输入 SHA-256：`ddcbbed83efc1656b5edc7170bdbbaa61c306c23f2a4b44ac659d04e98f9aeeb`，与任务给定哈希一致。
- 输出：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v57/v57_optical_structure_schematic.svg`。
- 绘图源码：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v57_structure_diagram/draw_v57_optical_structure_svg.py`。

## 绘制与复现

在项目根目录、Python 3 环境运行：

```powershell
python work/02_analysis_code/multifiber_echelle_zemax_20261101_v57_structure_diagram/draw_v57_optical_structure_svg.py
```

仅依赖 Python 标准库；脚本以 UTF-16 读取 ZMX，校验输入 SHA 和所用处方记录，再生成 SVG，并用 XML parser 检查格式。无需随机数。

## 图中顺序与证据边界

物面/场定义 → R1 relay OAP（SURF 3）→ R2 relay OAP（SURF 6）→ C spectrometer OAP（SURF 9）→ Echelle DGRATING（SURF 12；0.079 lines/µm，order 56）→ P1（SURF 15/18）→ P2（SURF 21/24）→ P3（SURF 27/30）→ Camera OAP（SURF 33）→ 固定探测面（SURF 36）。棱镜界面材料由处方中的 `GLAS SUPRASIL_1_2A` 证实；入口、出口曲率为零。OAP为处方命名的反射球锥面。

图采用元件顺序图而非Zemax Layout：坐标断点/反射会改变全局方向，示意图不重建真实全局坐标、光线方向、实体比例或面间隔。`Fixed_8192_detector`是处方注释，面宽由`SQAP 36.864 36.864`读得73.728 mm；注释并未单独证明像元节距。虽然文件有多组XFLN/YFLN field records，但不能仅凭这些记录认定五根物理独立光纤均已建模。波长记录首项0.400 µm，其余为0.550 µm，因此也不应将该模型说成已配置全带。示意图不表达效率、PSF、线宽或系统通过状态。

## 验证状态

静态检查通过：输入SHA一致；代码检查所有画图所依据的SURF注释、DGRATING参数及三组玻璃名；生成SVG可由XML parser解析。此为L1图文件/输入绑定验证，不是光学数值或科学有效性验证。


## 交付哈希

- 绘图脚本 SHA-256：`df190d202cfaae80ece01a0e7710394fb4582b1e0c5ad2a95315437b188eb9bf`。
- SVG SHA-256：`530097509f79c4ddddde36d8e41a7ac913785b124e6c88a6e4b73e42b8273e74`。
