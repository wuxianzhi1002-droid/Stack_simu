# TASK_OAP_TILT_DEFAULT_20261026_01 — 独立复现包

本目录保存实际任务 v1 代码、参数、M0 冻结模块、运行入口及清单。任务只改变生成配置中的腔体楔角：βx=+0.01°、βy=+0.02°；其余使用原GH5工程配置。旧样品观测、Gram/功率、恢复值未复制进本包。

## 路径与输入

- 本地结果：`work/04_results_and_datasets/oap_tilt_default_20261026_v1/run_20261026_01/`
- 原生POP输入（仅作为生成前场读取）：`work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/`，93个波长；逐文件SHA在`data/native_input_manifest.json`。
- 仪器/参考校准：本包`data/instrument.{json,npz}`、`data/reference_calibration.npz`，分别核对来源及SHA；参考校准固定使用本包旧独立参考，不用新生成谱的参考臂替换；其SHA为`3e1870f80456ebb79b8b6b439f4a20eca3ba2126b25ede9f88de53593cd064ca`。
- M0后端：`frozen/`与`code/run_inverse_strategy.py`等，复制自`oap_m0_search_stability_20261026_v3`；S_both使用全新随机DE种群、40代及本任务两个seed。生成真值不会传入拟合器。

## 云端身份与运行

- SSH别名：`GPU-cloud4090`；持久盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`。
- 预检期机器ID `0e62539d025cd1a765069ab2265665d0`、GPU UUID `GPU-dd85ac2f-a438-da86-2f07-8dfa0e37e58d`（launch入口再次验证）。
- 环境：`/mnt/stack_simu_data/system_realism_stage2_cloud_20261020_v1/environment`；预检版本见对应`runtime_versions.txt`。外部仅运行GPU worker，不在Windows本机运行光学模型。
- 每块软预算3300s、硬限3500s；最多两块、单GPU串行。不得平行启动；块2只在块1终止、回执表明可继续、共享锁释放后由操作者明确发起。
- 首块：`bash code/launch_remote.sh run_20261026_01 01`；允许后续块：同命令把`01`改为`02`。每块启动前必须重新检查进程、GPU、盘身份/余量、输出continuation及锁。
- 输出日志/回执保存在远端`runs/run_20261026_01/block_01|02/`；科学结果在`runs/run_20261026_01/output/`。回收到上述本地结果路径后再运行后处理。

## 科学口径与验证

GH5 25源位置、双偏振；五ROI×20001点、200–600nm；原材料/仪器/参考校准、ILS、接收NA和M0参数边界不变。400nm单源位置双偏振CPU/GPU对照是执行/实现检查，不是空间、积分或全谱收敛证明。旧采样/窗口资格失败继续保留。

反演分别使用seed `2026102601`、`2026102602`；未知量为腔长、两个腔体楔角和四层膜厚；固定S_both、完整ILS与float64/complex128。每次均从新bounds-uniform种群启动，不给生成角度、旧结果、sample Gram或旧观测作初值。

交付时区分L1静态、L2执行、L3数值检查与L4科学支持；无噪声工程算例不代表实验精度。所有源SHA、参数、状态与输出回执见`package_manifest.json`及结果`manifest.json`。
