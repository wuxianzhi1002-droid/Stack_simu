# Step 1：准直光束直接入射阶梯光栅

## 范围
仅建模平行准直光线束、反射式理想光栅和无光焦度的出射参考面。参考面用于确认出射光线位置，不是探测器。模型不含光纤、棱镜、透镜、探测器、光栅实体槽面或成像。

## 参数和来源
- 光束直径：1.5 mm；代表波长：523、526、529 nm；固定演示级次：m=68；来源为当前项目的 COMSOL Step 1 参数记录。
- 光栅周期：20 μm（50 线/mm）；入射角量级：64.93°。坐标符号映射到 Optiland 光栅坐标系，未声称与 COMSOL 变换完全等价。
- 200–600 nm 解析网格：1 nm 步长，按正整数级次和固定入射角解光栅方程。
- Optiland 包元数据版本 0.6.2，模块报告版本 0.6.1。

## 复现
从仓库根目录运行：

```powershell
& work\06_environment\open_optics_validation_20261001\Scripts\python.exe work\01_simulation_models\optiland_beam_echelle_prism_20261105_v1\step1_collimated_echelle_only\build_step1_echelle.py *> work\01_simulation_models\optiland_beam_echelle_prism_20261105_v1\step1_collimated_echelle_only\build_stdout.log
```

无随机数。脚本重建原生模型、21 条单级次光线追迹、解析波长—级次 CSV 和离线交互 HTML。

## 实际验证
L1：脚本运行成功；21/21 条原生光线到达出射参考面，方向和坐标有限，模型序列仅为输入参考面、光栅和输出参考面；200 nm 与 600 nm 均有传播解。CSV 有 76,190 个波长—级次组合网格单元记录，其中 41,805 个满足传播条件。HTML 静态检查确认内嵌 Plotly 脚本，不依赖 CDN。尚未通过浏览器视觉验收。

## 结果解释与边界
光栅方程：d(sin α + sin β)=mλ。对 d=20 μm、α=64.93°，可传播正整数级次端点范围为 200 nm 的 m=1–190，600 nm 的 m=1–63；Littrow 连续级次约为 181.16 和 60.39。该结果与设计概述写的 m≈2000–6000 不相容，不能将它们当成同一套参数。需先确定实际槽距/刻线密度与工作几何。原生 Optiland 追迹使用固定 m=68，仅做 523/526/529 nm 演示；多级次传播范围来自解析方程网格，并非多级次原生追迹。Optiland 的 PlaneGrating 是理想衍射面，不代表真实阶梯槽的面形、闪耀效率、偏振响应或遮挡。此步骤不评估分辨率、全系统接收、级次重叠、棱镜分离或 200–600 nm 全带验收。
