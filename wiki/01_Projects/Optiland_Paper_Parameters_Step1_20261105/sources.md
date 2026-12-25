# sources

目标对话hostId=local，threadId=01a1a760-57c7-7fd3-9af7-a5c64904f62b，本次已读最新5轮；latest用户轮01a1a996-6b82-7973-904e-9fb5fd78b87e决定Step1仅准直束→阶梯光栅。

参数来源及文件指纹见下方“单阶梯光栅原生复现的输入与判定”，实际源为work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json；代码design_model_v3.py、区间order_intervals_v3.csv。原manifest20/20当前匹配。

目标旧Step1源码和REPRODUCE.md已实际只读查阅，位于work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/，其旧参数只用于查明待替换部分，不作本次新参数结果。

目标执行方在当前轮明确建立的新目录为`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/`；此为Optiland接入任务版本号，与论文被淘汰的results_v2不是同一目录。当前仍待执行完成，不提前引用其输出为结果。

# Sources — Optiland paper parameters Step 1

- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json — V3 parameters; SHA-256 7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95.
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv — assigned intervals; SHA-256 f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf.
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py — vector frame and grating equation; SHA-256 2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555.
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/build_step1.py — model construction, sampling and reports.
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py — project-local direction extension.
- Local API source inspected: work/06_environment/open_optics_validation_20261001/Lib/site-packages/optiland/geometries/plane_grating.py; interactions/diffractive_model.py; rays/real_rays.py; surfaces/standard_surface.py; coordinate_system.py.

## 来源聊天最终独立复核

- wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/INDEPENDENT_REVIEW.md：实际使用的只读核验代码、复现命令和JSON结果；独立验证轨迹、全圆瞳包络、网格和15项交付哈希。
- 目标同目录REPRODUCE.md、step1_validation_summary.json、manifest.json、builtin_interaction_control.json：执行方复现和验收依据；上述文件均已实际读取。
- wait_threads revision61：目标轮completed且thread idle；此前“待执行”叙述为过程记录，最终状态见TASK_STATE.md。

## 2026-11-06 单光栅级次重叠诊断

- 同目录ORDER_OVERLAP_DIAGNOSIS_20261106.md：只读诊断代码、输入CSV哈希、执行输出和绘图解释。
- build_step1.py 的plots()、native_ray_traces.csv、order_intervals_used.csv和model_coordinate_mapping.json：本次实际重读，模型未改动。
- https://www.newport.com.cn/n/diffraction-orders ：不同级次满足相同mλ时的衍射方向重叠。
- https://subarutelescope.org/Instruments/HDS/ume/node6.html ：宽带阶梯光栅重叠及交叉色散的物理作用。


## 单阶梯光栅原生复现的输入与判定

Step 1 只实例化准直束与阶梯光栅。参数取论文复现 V3，200–600 nm，54.49 线/mm，入射角 46°，离面角 7.5°，名义闪耀 46°，25 mm 圆瞳及 50 mm 周期向×40 mm 沟槽向有效口径。工作级次 44–131 按 $K/(m\pm0.5)$ 连续分配，其中 $K=2d\sin46^\circ\cos7.5^\circ$、$d=1000/54.49\,\mathrm{\mu m}$。法向、周期和沟槽沿全局 $z,x,y$，入射方向为 $(-\sin46^\circ\cos7.5^\circ,\sin7.5^\circ,-\cos46^\circ\cos7.5^\circ)$。V3 的 20 项来源清单保留。其 55° CaF₂、300 mm 准直/相机焦长、30×50 µm 旋转狭缝和 2048²/13.5 µm 探测器是后续处方来源。

实查 Optiland 版本、坐标映射、波长 nm 到原生 µm 的转换、反射半空间、切向波矢增量与独立含 $\cos\gamma$ 标量式。分别核验级次网格覆盖及原生有限口径光线，保留原生默认交互失败基准、显式修复及复现代码。名义闪耀角不提供效率、系统 FWHM 或硬件资格；离线 HTML 运行时另需浏览器验收。执行端最终状态、实际原生点数和独立核验见同目录 [INDEPENDENT_REVIEW.md](INDEPENDENT_REVIEW.md)。

补充 V3 原文件指纹，目录 `work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/`。

- `material_caf2_2014.json` SHA-256 `82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6`。
- `REPRODUCE.md` SHA-256 `1e9fdd76aef93c41decf9b70db6c28ea957fa851ab8173d78846e82f7e881aca`。
