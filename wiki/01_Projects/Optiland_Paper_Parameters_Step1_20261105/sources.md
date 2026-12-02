# sources

目标对话hostId=local，threadId=01a1a760-57c7-7fd3-9af7-a5c64904f62b，本次已读最新5轮；latest用户轮01a1a996-6b82-7973-904e-9fb5fd78b87e决定Step1仅准直束→阶梯光栅。

参数来源和文件哈希见HANDOFF.md，实际源为work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json；代码design_model_v3.py、区间order_intervals_v3.csv。原manifest20/20当前匹配。

目标旧Step1源码和REPRODUCE.md已实际只读查阅，位于work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/，其旧参数只用于查明待替换部分，不作本次新参数结果。

目标执行方在当前轮明确建立的新目录为`work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/`；此为Optiland接入任务版本号，与论文被淘汰的results_v2不是同一目录。当前仍待执行完成，不提前引用其输出为结果。

# Sources — Optiland paper parameters Step 1

- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json — V3 parameters; SHA-256 7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95.
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/order_intervals_v3.csv — assigned intervals; SHA-256 f8fe0c6030a0a1e8939b8549e9f01e3dc5a24a9849d90fb691f540814dd51bcf.
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py — vector frame and grating equation; SHA-256 2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555.
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/build_step1.py — model construction, sampling and reports.
- work/01_simulation_models/optiland_beam_echelle_prism_20261105_v2_paperparams_step1/project_grating_interaction.py — project-local direction extension.
- Local API source inspected: work/06_environment/open_optics_validation_20261001/Lib/site-packages/optiland/geometries/plane_grating.py; interactions/diffractive_model.py; rays/real_rays.py; surfaces/standard_surface.py; coordinate_system.py.
- wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/HANDOFF.md — parameter freeze and handoff.

## 来源聊天最终独立复核

- wiki/01_Projects/Optiland_Paper_Parameters_Step1_20261105/INDEPENDENT_REVIEW.md：实际使用的只读核验代码、复现命令和JSON结果；独立验证轨迹、全圆瞳包络、网格和15项交付哈希。
- 目标同目录REPRODUCE.md、step1_validation_summary.json、manifest.json、builtin_interaction_control.json：执行方复现和验收依据；上述文件均已实际读取。
- wait_threads revision61：目标轮completed且thread idle；此前“待执行”叙述为过程记录，最终状态见TASK_STATE.md。

## 2026-11-06 单光栅级次重叠诊断

- 同目录ORDER_OVERLAP_DIAGNOSIS_20261106.md：只读诊断代码、输入CSV哈希、执行输出和绘图解释。
- build_step1.py 的plots()、native_ray_traces.csv、order_intervals_used.csv和model_coordinate_mapping.json：本次实际重读，模型未改动。
- https://www.newport.com.cn/n/diffraction-orders ：不同级次满足相同mλ时的衍射方向重叠。
- https://subarutelescope.org/Instruments/HDS/ume/node6.html ：宽带阶梯光栅重叠及交叉色散的物理作用。
