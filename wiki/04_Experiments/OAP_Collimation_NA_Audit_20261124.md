# Zemax OAP 准直与 NA 复核

2026-11-24

## 结论

复核对象是上次全谱工程仿真使用的真实反射修正版 OAP 入射链。按 RF 下表面之后、空气腔入口处的 $NA_{95}$ 计算，200 nm 在 0.001 附近，400 和 600 nm 分别约为 0.00166 和 0.00241。按「95% 前向角功率落入 NA＝0.001」的同一标准，归档模型的三个锚点均未达到。

## 文件与光学处方

- [原始修正 Zemax 工程](../../work/04_results_and_datasets/oap_real_reflection_field_20261021_v1/geometry_05/real_reflection.zmx) 的 SHA256 为 `1f5f50d90fe26dcc90253b4a5b7c08908718891e5a14ca872a1e2d572c08eebc`，与原全谱批次记录一致。直接检查 UTF-16 处方，共 17 面，S3 为离轴抛物反射面，曲率半径 −203.2 mm、圆锥系数 −1。S6 的实际圆孔直径为 1.000 mm。0.901575 mm 是前方参考面定义的几何入瞳直径。
- 上次工程使用名义有效焦距 203.2 mm。使用参考面的位置调整时，ZMX 中 183.2 mm 是源到参考面的距离。
- 原生追迹归档中，49 条轴上点源光线无错误或渐晕，修正后 OAP 至 S5 的主光线前向有向距离为 50 mm。S5 的轴上点源几何半角最大约 7.2e−16 rad，这是理想点源几何的数值闭合。真实扩展源和圆孔衍射在后续 POP/角谱模型中体现。
- 当前自动化会话本机 OpticStudio 2024 R1 的 ZOS-API 许可状态为 `Unknown`、`IsValidLicenseForAPI=False`，`PrimarySystem` 为空，故本次没有在原生软件中重新载入工程或重跑 POP。用户同一时段观察到 `OpticStudio.exe` 的 CLR 异常弹窗 `0xe0434352`。当前可读 Windows Application 日志未找到相应事件，具体异常类型、与许可的关系及弹窗是否来自该实例均未证实。

## 归档角功率重算

从 SHA256 核对通过的 v4 原回收包中读取 3 个空气侧角功率直方图，按从光束自身功率中心方向向外的半角累积，计算 $NA_{95}=\sin\theta_{95}$，同时在 $\theta=\arcsin(0.001)$ 处插值得到功率占比。95% 分位角使用旧报告的同一分箱中心口径。中心角从原记录读回，相对 RF 法线。

| 真空波长 / nm | 入腔空气侧 NA₉₅ | NA＝0.001 圆锥内功率 | 中心 X 倾角 | 理想 1 mm 均匀圆孔 NA₉₅ |
| ---: | ---: | ---: | ---: | ---: |
| 200 | 0.0010665 | 94.17% | -0.00570° | 0.0007832 |
| 400 | 0.0016605 | 89.28% | 0.09999° | 0.0015663 |
| 600 | 0.0024055 | 84.19% | 0.11595° | 0.0023495 |

源尺寸 100 × 180 μm FWHM 除以 203.2 mm 得到 **0.492 × 0.886 mrad 的两轴全角 FWHM**。该量描述焦平面有限源的角宽。1 mm 圆孔在 200、400、600 nm 的第一暗环 NA 约是 0.000244、0.000488、0.000732，而按 Airy 累积功率 $1-J_0(u)^2-J_1(u)^2=0.95$ 得到约 $3.916\lambda/D$。因此即便使用均匀照明的理想圆孔，400、600 nm 的 95% 能量角已经超过 0.001。该圆孔解是独立数量级控制，适用条件为均匀照明、理想圆孔和远场角谱。

## 适用范围

- 同阶 GH5 时，RF 计算窗口由 1.6 mm 扩到 3.2 mm，三波长 NA₉₅ 分别增加 4.24%、22.17%、40.59%。这是数值窗口变化，实际 1 mm 光阑尺寸固定。较小计算窗会低估本模型的部分角谱远翼。
- 200 nm 的 GH15 → GH21 仍改变 NA₉₅ 约 1.72%。受原生 POP 采样与窗口、有限源近似、真实源分布和系统误差限制，本结果为三个波长的工程诊断。归档模型的 100 μm 腔长内束径变化绝对值小于 0.009%，这只说明短程束径近似稳定。
- L2 审计覆盖文件哈希、归档光线、角功率再积分、旧表数值一致及理想圆孔对照。原生 POP、宽带连续采样和实机验收仍需对应证据。

## 独立复现

在仓库根目录执行。使用 Anaconda Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1。两项结果输出到 stdout JSON。确定性计算，无随机种子。

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 -c "from pathlib import Path; p=Path('wiki/04_Experiments/OAP_Collimation_NA_Audit_20261124_Code.md'); f=chr(96)*3; h,b=p.read_text(encoding='utf-8').split(f+'python\n',1); exec(compile('\n'*(h.count('\n')+1)+b.split(f,1)[0],str(p),'exec'))" prescription
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 -c "from pathlib import Path; p=Path('wiki/04_Experiments/OAP_Collimation_NA_Audit_20261124_Code.md'); f=chr(96)*3; h,b=p.read_text(encoding='utf-8').split(f+'python\n',1); exec(compile('\n'*(h.count('\n')+1)+b.split(f,1)[0],str(p),'exec'))" angles
```

原生访问诊断使用本仓库既有的 pythonnet/.NET Framework 环境。2026-11-24 实际尝试得到上文的 API 状态。

```powershell
& 'work/02_analysis_code/virtuallab_python_probe_20260924/env/Scripts/python.exe' -B -X utf8 -c "from pathlib import Path; p=Path('wiki/04_Experiments/OAP_Collimation_NA_Audit_20261124_Code.md'); f=chr(96)*3; h,b=p.read_text(encoding='utf-8').split(f+'python\n',1); exec(compile('\n'*(h.count('\n')+1)+b.split(f,1)[0],str(p),'exec'))" zemax
```

输入除上述 ZMX 外，还有同目录的 `geometry_report.json` 和 `native_rays.npz`，以及 `work/04_results_and_datasets/oap_incident_collimation_20261023_v4/collection.tar.gz` 中三个 `angles_w*_GH*_pad2.npz` 和该批次的 `readback_01/main_metrics.csv`。参数为 200 nm/GH21、400/600 nm/GH15、3.2 mm 计算窗口、1024² 复场及 2 倍补零。见[原准直诊断](OAP_Incident_Collimation_20261023.md)和[本次实际执行代码](OAP_Collimation_NA_Audit_20261124_Code.md)。
