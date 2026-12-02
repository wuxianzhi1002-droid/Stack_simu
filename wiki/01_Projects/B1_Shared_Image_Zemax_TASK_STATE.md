---
type: project
status: draft
created: 2026-10-28
updated: 2026-11-02
tags: [B1, task-state, P0, P1-history]
sources:
  - wiki/01_Projects/TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01.md
  - wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md
  - work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py
  - work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/delivery_manifest.json
---

# B1共用像面局部验证任务状态

## 当前执行状态（2026-11-02，优先于下方历史记录）

- 当前task_id：`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`；P0通过后，用户本轮明确要求继续P1。P1原生几何工作早在2026-10-28完成；本轮没有重复启动光学计算，而是复核封存结果并补正可追溯标签。
- P1 Research复核：v53交付manifest列出的37项文件当前均存在，大小与SHA256全匹配；研究审查支持P1限定范围的本机名义序列几何实现、真实反射、正向传播、共同像面映射和有限射线口径检查。此为P1审查通过，不是P2、真实装配或全谱资格。
- 本轮发现并修复的记录问题：v53目录内`p1_derived_metrics.json`的内部`version`误标为`v47`，而文件、脚本及清单身份对应v53。未改动v53封存件；新增元数据更正副本v54，内部版号v54、注明源自v53，所有其余内容逐字段相同。未启动OpticStudio、未重算光线。
- v54代码：`work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py`；复现说明：同目录`REPRODUCTION.md`。结果：`work/04_results_and_datasets/b1_shared_image_zemax_20261102_p1_v54/`。
- v54校正输出SHA256=`bbaa406e5b3c4398bb77c44bdf05086fb634d97196f45be25bad93bb43091898`；原v53输入SHA256=`1a95e70420227f5ee7fa3e56055980d27032edb106d8f0a0e0422e0754e0ecad`；程序校验`numerical_content_identical=true`。代码SHA256=`1b72f46eecdde18cf27ee354547da33c7402360908205f62e8ed281a24f5e0b7`。本机命令`python 'work/02_analysis_code/b1_shared_image_zemax_20261102_p1_v54/correct_metadata.py'`，标准库、退出码0。
- P1未覆盖/未通过：实际商用OAP型号/误差/镀膜/支架、涂层和纤端固定/胶层/去涂层长度/扇出及弯曲路由未知；+59.766 μm仅是440 μm裸包层假设下的名义间隙。仿射边界残差最大约0.552 μm已测量，但无用户批准的P1工程误差判据，故不判定该值达标或不达标。没有PSF/POP、有限芯响应、串扰/耦合或全谱验证。
- 当前停止点：P1交付与Research复核完成。P2仍未授权，本轮不进入P2。2026-11-01“停止在P0”的记录仅表示该次复核回合范围，不再作为当前停止阶段。

### 2026-11-01历史执行范围（保留）

- 当前task_id：`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`；当前获准阶段：`P0`。本轮用户明确指定Executor完成尺寸来源、G1/G0五端几何、机械未知项和本机OpticStudio/API许可条件检查，Research审查；本轮不启动P1。下方2026-10-28 P1状态只作为历史，不构成本轮P1执行范围。
- 启动/排队：2026-11-01 14:50:58（北京时间）本机启动一次独立v2 P0复核，14:51:07完成，约9.4秒；不是GPU/集群/云队列作业。未做模型、光线追迹、PSF/POP、全谱或反演。
- 最新代码：`work/02_analysis_code/b1_shared_image_zemax_20261101_p0_v2/p0_recheck.py`；复现说明：同目录`REPRODUCTION.md`。最新结果：`work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/`。
- 最新manifest：`work/04_results_and_datasets/b1_shared_image_zemax_20261101_p0_v2/delivery_manifest.json`，SHA256=`49a468d33227aecbc5c375f49c02307c1599d7ce961c7d3218fe4a392bd3e768`；封存时14项均存在且哈希匹配。之后本状态页按本次交付更新，当前SHA与封存输入SHA不同；这是有记录的交付后状态更新，不回写封存manifest。当前报告记录了最终状态页SHA。
- 几何：G1按用户设计假设400 μm芯/440 μm裸包层、|M|=2；全部10对像面中心距表的最近值500 μm，最近裸包层名义净隙+60 μm，完整五ROI包络1400 μm。G0保留50 μm芯；用于几何对照的125 μm裸包层外径和|M|=0.25是旧笔记假设，不是已确认产品；近邻净隙−62.5 μm、对角净隙−36.612 μm、相对净隙0 μm。对20行数据独立复算，间距及有符号间隙误差均≤1e-8 μm。
- 尺寸和装配：G1的400/440 μm来自用户设计授权，不是厂家产品数据。涂层、端部去涂层长度、胶层、固定槽/座体/端头外形、扇出与最小弯曲半径均未知；+60 μm只代表裸圆柱假设的名义间隙，不代表实体可装配。
- 本机/API：主机`SAGE-PC`；安装目录`D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00`下OpticStudio和ZOSAPI程序集存在。POP_V2 Python 3.11.15的自有standalone无模型/无追迹探针返回initializer成功、`IsValidLicenseForAPI=true`、`PremiumEdition`、空PrimarySystem为Sequential，并关闭自身实例。启动前无OpticStudio样进程；紧接关闭后的环境快照记录PID 11160，随后独立进程查询未发现OpticStudio样进程；未强制结束任何程序。控制台另有`FRU__delta_init(): Attempt to start when running!`提示，未影响探针返回码/许可结果，但提示来源未确定。
- 当前结论：P0文件和算术复核完成，API许可条件本次实测可用，交Research审查。实际产品尺寸、涂层/支架/扇出装配、任何光学性能均未通过。本轮停止在P0，不自动开始P1。

- task_id：`TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`。
- 更新：2026-10-28；P0已完成；获批P1的本地原生模型、三波长全场追迹及布局已执行并交Research审查。P2未授权。
- 目标：G1主方案真实反射接收光路与五位置共同坐标映射，完成后交Research审查。
- 用户确认：400 μm芯/440 μm裸包层、|M|≈2为主方案；50 μm纤芯保留备用。最新“P0通过了，继续下一步任务提交”授权P1；P2—P4未授权。
- 输入及执行条件：见任务书第3、9节；本地Zemax原生几何建模/追迹，无云/GPU、PSF/POP、全谱/反演、安装/删除/网页变更。现有工作不打断、不热改。
- 已完成：本地核查G1/G0来源类别；计算两候选五处端中心的全部10对距离、芯径/名义裸包层净间隙、名义包络与近轴像方NA；登记未知涂层、固定座、胶层、去涂层长度、扇出和弯曲空间。检查本机OpticStudio安装、注册版本、API程序集、当前进程及许可；自有无追迹ZOS-API探针通过并关闭自身实例。
- P0 Research复核：manifest SHA=`06991a9eacb6de0fdb4e77c48fd038deb444a4373029434076d50750fc4b4fe0`；改wiki前6代码+12结果+5来源+5知识页共28项SHA全部一致。20行表的三类距离250、250√2、500 μm及其倍率映射/芯径/包层间隙与公式一致；许可探针valid/自身创建关闭为true。未重启API或重跑原仿真。复现说明开头“do not launch OpticStudio”与后文实际API探针启动有文字冲突，P1复现说明需准确写出会创建自有实例；不覆盖封存P0文件。
- P1执行完成（Research审查待办）：v44原生模型可重开；v45在200/400/600 nm对110个场点×9条瞳光线追迹，反射/正向传播/固定像面映射和名义口径核验通过；v46原生布局图导出；v53更正NA/ROI单位后处理及manifest。商品型号、涂层/支架/安装/扇出尺寸仍无来源，因此实际装配未确认；P2衍射/串扰/有限芯响应未做。
- 实际代码：`work/02_analysis_code/b1_shared_image_zemax_20261028_v1/`。
- 实际结果：`work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/`，包括`p0_inputs.json`、`dimension_sources.csv`、`geometry_and_clearance.csv`、`p0_environment.json`、`p0_api_probe.json`、`p0_summary.json`、`p0_validation.json`、失败日志及`delivery_manifest.json`。
- 实际报告：`wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`；复现说明位于代码目录`REPRODUCTION.md`。
- 验证等级：几何脚本L2本地执行；CSV输出结构/行数与已知几何关系通过简单复核；API初始化/许可L2通过。未进行光学/装配科学验证，不能据此声称P1、数值资格或实物安装通过。
- 结论：G1按批准假设的最近裸包层净距+60 μm；不能判定涂层或支架净距。G0采用未核实125 μm包层名义值时有负间隙或相切；只否定该五端共面裸纤排布，不否定其他结构。
- 阻塞/禁止：产品型号、涂层、固定结构、公差与扇出/弯曲资料缺失；以条件/未知交付，不编造，不阻止已授权名义P1。不得进入P2及多模光纤内部传播任务。裸纤正间隙不等于实物资格。
- 当前停止点：等待Research核验P1交付。不得自动进入P2。复核入口见`wiki/04_Experiments/B1_Shared_Image_Zemax_20261028.md`及P1结果目录`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/`。
- P1派发回执：2026-10-28 14:19:55 +08前已向原Executor发送一次P1请求，工具返回同一threadId；派发前其P0 turn `01a18102-ff7a-7963-873c-34d38e4328e9` completed且会话idle。消息送达不是P1执行或通过证据，等待新turn回读。未建新会话、定时或远程任务。
- P1接收回读：新turn `01a1812a-4d93-70f2-a635-845a1dce899c` active/inProgress且已识别P1新请求；首次回应混淆自身执行角色，Research补发一次角色澄清（非重复启动），明确接收会话就是Executor、直接执行本地第9节，不再查找/派发“原Executor”。目前仅确认任务接收，尚无原生模型启动/结果证据。
- 执行确认：2026-10-28约13:41–13:46 +08在本机执行；没有任何GPU/远程任务排队或运行。API探针的首个base Python尝试因缺pythonnet在启动前退出，使用既有`POP_V2` Python后通过；两次本地工具/脚本接口问题均记录在结果目录。未中断任何既有进程。

## P1结果摘要（2026-10-28，等待Research审查）

- 最终模型：`work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v44/b1_shared_image_nominal_two_oap_v44.zmx`，SHA256 `e39dbf1aff03fe3cc09974c367bf66bcf7bf0bce1dc16c57da2e3064c937d88`；M1/M2均为原生OACF曲面且材质字段为`MIRROR`。v44保存并重新打开回读通过。
- v45追迹文件：`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v45/native_segmented_ray_data.csv`与`native_segmented_trace_summary.json`；三波长共2,970个场—瞳—波长光线组合、14,850条端点记录；反射定律最大闭合误差<`1.2e-15`，三段正向传播/横向闭合通过，最大仿射边界残差`0.552 μm`。
- v53后处理：`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/p1_derived_metrics.json`；|M|约`2.00044`，物方NA`0.0125`、像方有限射线采样NA约`0.006277`，最近中心距`499.766 μm`，400/440 μm裸纤假设的最小名义裸包层净距`+59.766 μm`。现实涂层/夹具空间未知，不等于装配认证。
- 原生布局：`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v46/`；v44 `.zmx`及源模型哈希未变。
- P1交付清单：`work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v53/delivery_manifest.json`，37项、缺项0；manifest SHA256 `cabc014debcb303201f6fea9d0dac674951449437e73040b96cc14b91b16535b`。流程版本和后处理失败/修正见P1报告`diagnostic_failures.md`及代码索引。
- 有一个已纠正的派生单位错误：v45摘要的方便字段`roi_200um_projected_axis_lengths_um`不得使用；v53从原生映射矩阵直接算得约`400.088×400.087 μm`。原生CSV和像点未受影响。
