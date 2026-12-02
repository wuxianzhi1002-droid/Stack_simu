# v77 serial 最终运行补充记录

本文件是运行后附记。原 `REPRODUCTION.md`、执行代码、continuation、原 `delivery_manifest.json` 和原 `complete_run_manifest.json` 均保持不变。

- TASK_ID / REPORT_ID：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- 结果目录：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v77_serial/`。运行进程：Python 9416；OpticStudio 20740。
- 实际场点：5/5，均为400 nm、order 56的五路中心场Huygens；errors=0；像元积分及局部色散/初步LSF各5路。不是181节点全芯面、不是波段扫描，也不是全任务验收。
- 记录墙钟时间：337.2秒（5.62分钟），吞吐约0.890场点/分钟。
- CPU证据：约710.875 CPU秒（09:08:27活动快照；不是进程退出终值）。不是退出时最终CPU累计值，故不报告精确CPU秒/场。
- 资源阶段：单进程初期不受限，09:05:50后限制2逻辑核；场点输出间隔约38/43/41/76/130秒，末场点显著较慢。
- 非致命警告：stdout在退出时追加 FRU__delta_init(): Attempt to start when running!；continuation errors=[]、completed、owned_application_closed=true。原因未知；视为非致命运行警告，不代表数值资格。
- 复核：continuation有5个场点且errors为空；5个Huygens NPZ为256×256有限非零数组；五路pixel NPZ为54×41有限非零数组；五路色散/LSF行存在。`complete_run_manifest_final.json`保存本附记和核验文件哈希。

## 吞吐比较解释

序列运行5场/337.2秒，约0.889场/分钟。A+B并发共10场/637.6秒（以较晚结束者计），合计约0.941场/分钟；表观比值约1.06×。资源阶段不匹配：序列开始阶段最多使用8逻辑核，之后限2核；并发开始阶段各限1核，之后各2核，期间有其它Python任务。不能据此认定双实例获得1.06×加速。可以确认两个独立OpticStudio进程同时获得API并发运行、各自产生隔离输出。公平加速比需在相同单实例2核设置下测量；本次未测。

执行代码及本附记哈希记录在continuation与最终清单中。原始manifest中stdout哈希在OpticStudio关闭时FRU警告追加前生成；原文件保留，后退出清单记录最终stdout。
