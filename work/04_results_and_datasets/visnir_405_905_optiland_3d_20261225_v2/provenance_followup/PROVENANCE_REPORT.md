# 405–905 nm 光机 v2 生产前取证补遗

三份晚补科研文件通过 2026-12-08 冻结清单建立历史锚点。首轮主清单和报告保持原字节。原包仍有 180 个 Python 环境文件缺首轮生产前封存证明。隔离复现把实际读到的其中 180 项纳入新的生产前快照比对。

[四项阻断压缩核对表](BLOCKER_CHECKS.md) · [三种热机制的正负温差附表](thermal_gate_brackets.csv) · [逐文件复现比较](replay_after.json)

## 三类取证

| 证据 | 范围与时间 |
| --- | --- |
| 首轮直接快照 | 19,760 项。首轮运行锁的前、后和本次现盘哈希均一致。原清单自身 SHA-256 为 ca2e90e129c22db30019f6ac050032759d2ef64263f1687291db1521fe73dbf6。 |
| 旧封存交叉锚定 | 首轮记录的 11 个历史匹配继续保留。另补 3 项 2026-12-08 FTS frozen_inputs 记录。Stage B 在 2026-12-23T05:19:58.762817Z 的前置快照独立登记同一 FTS 清单哈希。 |
| 本次直接前置取证 | 2026-12-27T01:50:55.995611+00:00 完成当前复现前快照。主快照 37,222 个候选文件，另有独立完成的 System32 3,389 个 DLL 预快照。两份快照在复现前均已封存。 |
| 首轮无已知历史记录 | 180 项 Python 环境文件为 178 个 vtkmodules 文件、vtk.py 和 typing_extensions.py。保留原缺口。 |

| 旧封存晚补文件 | FTS SHA-256 | 交叉核对 |
| --- | --- | --- |
| work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/fit_gap_v1.py | 1bcdbd45eb9adc6942dd8faa0e5cc06587de9933d8d51c0f9fa5b1999d19d447 | 当前与首轮补录一致 |
| work/02_analysis_code/michelson_5roi_tilt001_20261129_v1/prepare_run_v1.py | ceb7d1dbdbf77cb24f10797d79d4072eef65afda29e6297edc5111be08740be5 | 当前与首轮补录一致 |
| work/04_results_and_datasets/michelson_rf_wedge_compare_20261201_v1/common_workpoint_summary.json | 043901f29c2f0c20e49d61f11d82fc70a0fd8024a438f4cbb526483585b49d4e | 当前与首轮补录一致 |

FTS 清单 1bf89266f1f2e68890572c93d594fd8ca4f5e5e7aabce7394921a3c368cc5e48 与旧交接及 Stage B 前置快照一致。Stage B 前置快照自身 SHA-256 为 24427df85efad5af18d0a0f691ec954c3c4b912595b8677376a8ec485585f088。

## 独立复现与比较

源码沿用原封存入口，内存仅重定向统一输出根。原指定解释器从戳记的归档路径加载 Optiland 0.6.1。源码树 SHA-256 为 0b2b8efc2e55097ff5209a879246eb6ae2e677f58406d509a5bb581b2f901883。每个子进程以 BLAS 单线程运行。第二层以原始封存的传递 NPZ 固定输入，同时独立重建第一层传递契约并逐数组核对。此安排保留原物理工况。

| 阶段 | 实际打开文件、导入模块和映射 DLL 联合集合 | 首轮 180 项中本阶段出现数 | 退出码 |
| --- | ---: | ---: | ---: |
| 4b_gate | 4501 | 180 | 0 |
| 4b_projection | 4499 | 180 | 0 |
| 4b_thermal | 4502 | 180 | 0 |
| 5a_air_neg | 4502 | 180 | 0 |
| 5a_air_pos | 4502 | 180 | 0 |
| 5a_both_neg | 4502 | 180 | 0 |
| 5a_both_pos | 4502 | 180 | 0 |
| 5a_etalon_neg | 4502 | 180 | 0 |
| 5a_etalon_pos | 4502 | 180 | 0 |
| 5a_gate | 4501 | 180 | 0 |
| 5a_projection | 4499 | 180 | 0 |
| combiner | 4443 | 180 | 0 |
| contract | 4488 | 180 | 0 |
| figures | 4414 | 180 | 0 |
| gates | 4513 | 180 | 0 |
| m1 | 4453 | 180 | 0 |
| m2 | 4461 | 180 | 0 |
| m3 | 4446 | 180 | 0 |
| m4 | 4474 | 180 | 0 |
| m5 | 4460 | 180 | 0 |
| redlines | 1137 | 1 | 0 |
| report | 1135 | 1 | 0 |
| retry | 4500 | 180 | 0 |
| spectral | 4445 | 180 | 0 |

实际输入集合 4,580 项，其中 4,562 项有本次前置快照，且读后与现盘相等。实际输入哈希差异 0 项。未进入预快照的实际路径见下列清单。初始冻结 19,760 项及原封存产物同时复核一致。

- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/BmpImagePlugin.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/GifImagePlugin.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/ImageMath.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/ImageOps.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/JpegImagePlugin.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/JpegPresets.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/PIL/__pycache__/PpmImagePlugin.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-Oblique.ttf
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSansDisplay.ttf
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/numpy/testing/__pycache__/__init__.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/numpy/testing/__pycache__/overrides.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/numpy/testing/_private/__pycache__/__init__.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/numpy/testing/_private/__pycache__/extbuild.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/numpy/testing/_private/__pycache__/utils.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/pandas/core/methods/__pycache__/to_dict.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/pandas/io/formats/__pycache__/csvs.cpython-312.pyc
- D:/Users/wuxianzhi/anaconda3/Lib/site-packages/scipy/stats/_sobol_direction_numbers.npz

预快照候选集合保留原始完整记录。后置核对针对实际读入及映射集合、首轮冻结和 180 项补证目标进行。工作站宿主内核状态、内存页和第三方未读取文件超出数值复现主张。

在可比较产物中，严格字节相同 65 项，非字节相同但按相对/绝对 $10^{-9}$ 规则等效 2 项。复现运行时间字段单独记录。阶段完整退出码见 replay_status.json，真实命令、UTC 和逐阶段依赖见 logs/ 与 reads/。

| 超出默认数值或类别比较容差的产物 | 超限标量或类别计数 | 标量最大绝对差 |
| --- | ---: | ---: |
| layer2_gate_5a.json | 2 | 2.4809099772026058e-08 |
| layer2_injections_5a.csv | 150 | 4 |
| pmma_film_only_redlines_4b.json | 14 | 1.6455281439675673e-06 |
| pmma_thermal_cases_4b.json | 1 | 1.04557648228365e-06 |
| pmma_thermal_redlines_4b.json | 370 | 1 |
| pmma_thermal_sweep_4b.csv | 3107 | 2.0 |

第一层与第二层的工作区和判定范围见 [四项阻断复核](BLOCKER_CHECKS.md)。4b 空间串扰超过 5 nm 的敏感度结果继续保留。台架 L3 待验。

## 双代完整只读验真入口

因在代码与结果目录下新增 `provenance_followup/` 子目录，首轮根目录 `verify_readonly.py` 的全目录等集断言不再适用。双代完整只读验真入口为 `work/02_analysis_code/visnir_405_905_optiland_3d_20261225_v2/provenance_followup/seal_followup.py verify`（需使用指定解释器 `work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B` 及单线程环境变量），该入口在禁用写入的审计钩子下同时核验首轮 `manifest_sha256.json`（逐字节不变）与本补遗 `followup_manifest_sha256.json`、全部冻结与复现输入、零字节码/原生缓存以及双代 5 幅 300 dpi 图件。
