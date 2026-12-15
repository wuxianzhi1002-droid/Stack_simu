# Opt250 双臂 v5 复现说明

在仓库根目录使用 PowerShell。运行前保留本版封存快照，在独立工作区复现，避免覆盖同名结果。依赖 Windows、Python 3.12.4、NumPy、SciPy、pandas、Matplotlib、VTK、Optiland 0.6.1。`base.py` 优先加载外置 FTS 20261208 v2 结果下的 `runtime/site-packages` 并强制核对版本。禁止向冻结输入目录写入字节码。

```powershell
$py='work/06_environment/open_optics_validation_20261001/Scripts/python.exe'
$d='work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5'
$env:PYTHONUTF8='1'
$env:OMP_NUM_THREADS=$env:OPENBLAS_NUM_THREADS=$env:MKL_NUM_THREADS='1'
# 随交付提供 preflight.json 和 inputs_before_run.json，均在结果目录。
foreach ($stage in '0','1','tools','final') {
  & $py -B -u $d/validate.py $stage
  if ($LASTEXITCODE) { throw $stage }
}
foreach ($stage in 'precise','candidate','fold_check','source_check','new_control','plots_final') {
  & $py -B "$d/$stage.py"
  if ($LASTEXITCODE) { throw $stage }
}
& $py -B $d/certify.py seal
```

初次探索通过 `base.py` 打开事件记录输入，`certify.py discover` 使用独立字节码搜索路径重新发现依赖，`validate.py prepare` 汇总已发现的输入。两份预检表一致。正式复核用 `validate.py` 在计算前后逐一验证快照，项目内源码直接编译。`fast.py` 与初算 `nominal.py` 物理模型一致，减少循环内重复统计，已有文件时逐列比对。`validate.py final` 生成初版图，`plots_final.py` 生成交付图。`certify.py seal` 在文档就位后执行，排除清单自身，清单含共享 wiki 当时的版本。

## 输入和参数

- `inputs_before_run.json` 所列源码、场索引、五芯材料数据、拟合基点、EQ-99X、v3 谱功率和 v2 K10 JSON。热光系数取报告中 Corning 产品手册，膨胀系数为模型假设。几何单位 mm，输出表列名含换算单位。
- `trace.py` 与 `fold.py` 分别定义初版和改折返坐标。`illum.py` 使用冻结光源种子 20261204，`trace.py` 的 Sobol 和 `tolerance.py` 的独立均匀装配抽样种子为 1215。名义每芯 20000 条，250、400、600 nm 增至 60000 条。代表波长和 K10 并集 14 点，样品 NA 为 0.0125、0.015。
- `nominal0.csv` 为平板，`nominal1.csv` 为立方体。`point=0` 表示均匀面源，`point=1` 表示点物。`M=0/1/16/24` 对应掩膜、B1、B2 两倍率。轴坐标和点列 RMS 均折算回物方。J 和 P 分别为 joint 和 midpoint 每行的五列。`poses.json` 每行对应 OAP4、OAP5、R1、R2 之一，前三列为全局平移微米，后三列为旋转矢量度。
- `clearance.json` 为球形初筛，`exact.json` 为原布局抛物面复核，`candidate.json` 为改折返，`refocused.json` 额外校正照明。checks 依次是光束间、实体间、镜坯和光束、镜座和光束，条目含距离下界、上界与两端，按下界升序。`candidate_hits.csv` 按节点批次统计，公共段的 ref/M 仅是回调环境值，不可按这些列推算各臂样本数。`source_hits.csv` 是完整光源独立检查。
- 结果目录为 `work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/`。其余输出见正式报告与 `manifest_sha256.json`。已执行原生追迹、局部雅可比、有限瞳卷积、显式分支及装配计算。部分 L2 门禁失败，非硬件验收。无远程计算，无 L3 数据。
