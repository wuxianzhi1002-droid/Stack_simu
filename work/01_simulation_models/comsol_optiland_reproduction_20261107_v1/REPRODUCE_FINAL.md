# 最终复现说明

任务 TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01。环境：Windows、COMSOL Multiphysics 6.3.0.290 与 RAYOPTICS；Python `D:\Users\wuxianzhi\anaconda3\python.exe` 3.12.4，NumPy 1.26.4，SciPy 1.13.1，Matplotlib 3.8.4。具体文件与哈希见 `final_manifest.json`；原始冻结输入见 `frozen_inputs_manifest.json`、`frozen_prescription.json` 与阶段清单。所有结果为确定性期望，无随机噪声、无随机种子。CPU计算最多4核，不依赖GPU。

## 模型查看和单级复现

首选 `stage1/stage1_full_400nm_config_v3.mph` 为完整光路配置，`stage1/stage1_full_400nm_solved_v3.mph` 为400nm m65科学射线单案例；`stage2/stage2_order_88_attempt01_representative_v4.mph` 为m88、297.4727527934664nm、4704科学+480标定的实际代表求解。原始源和缓存绑定见 `native_representatives_index_v1.csv`，数据数与真空波长检查在该级stdout和checkpoint。GUI操作详见 README_FINAL.md。

下面是**另建空目录**中复现m88批处理的示例；它会计算该级18个案例（17基础+1留出），不是仅打开模型，可能运行数分钟。不得在原stage2目录执行，因为Java保存代表模型；只复制单个明确的Java文件。路径中的固定输入须保持可访问。

```powershell
$replayDir = 'D:\COMSOL_replay_m88_new'
New-Item -ItemType Directory -Path $replayDir
Copy-Item -LiteralPath 'D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu\work\01_simulation_models\comsol_optiland_reproduction_20261107_v1\stage2\Stage2Order088A01V4.java' -Destination $replayDir
Set-Location -LiteralPath $replayDir
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolcompile.exe' 'Stage2Order088A01V4.java'
& 'D:\Program Files\COMSOL\COMSOL63\Multiphysics\bin\win64\comsolbatch.exe' -np 4 -inputfile 'Stage2Order088A01V4.class' -batchlog 'replay_m88.log' -batchlogout -nosave
```

完整88级流水线的代码为 `stage2/run_stage2_orders_v1.py`；按每个案例日志 `CASE_COMPLETE` 和带哈希checkpoint续算，串行一次一个COMSOL batch。必须先核对现有进程、日志、源和模型哈希；未变化且已通过的结果不得重算。完整复现需要单独隔离的任务目录及完整上下文，切勿在已完成归档上重启批处理。m44复用阶段1两端点并补充路径状态，m45使用v2p3，其他用v4p3；m48失败尝试保留。原生轨迹事件状态为时间采样转向推断或单独停止诊断，不是完整事件日志。

## 后处理

阶段2：[REPRODUCE_STAGE2_v1.md](stage2/REPRODUCE_STAGE2_v1.md)；阶段3：[REPRODUCE_STAGE3_v1.md](stage3/REPRODUCE_STAGE3_v1.md)；阶段4：[REPRODUCE_STAGE4_v1.md](stage4/REPRODUCE_STAGE4_v1.md)、[局部加密](stage4/REPRODUCE_STAGE4_REFINEMENT_v1.md)。脚本必须在全新隔离输出目录运行；它们中的部分采用显式存在检查，而部分输出会覆盖同名文件。不要对归档原地重跑。分辨原生求解、PCHIP插值、标定和平场；不复用旧Optiland光线或平场作COMSOL科学结果。旧Optiland数据仅用于阶段4使用同一面积算法的独立对照。

阶段4最初64点线积分、0.001/0.0005nm局部提取及补充0.00025/0.000125nm；仅4个敏感窗口加密0.0000625/0.00003125nm。0.04nm双线采用64/128/256/512节点诊断。相邻档稳定是有限抽样比较，不是连续波长误差上界。

旧阶段1近似曲面 v1/v2、阶段2 m44原始v1未含路径状态、m48尝试01–03、旧v2波长标定以及阶段3原始44/45无粗电子数组均作为失败或历史证据保留，不作为最新有效独立交付；按各阶段最终清单与本归档索引选用。
