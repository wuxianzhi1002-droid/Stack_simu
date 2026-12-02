# OAP 联合 Fisher 信息分析复现说明

## 执行

从 STACK_simu 仓库根目录运行。已验证环境为 Windows CPU、Anaconda Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1。

```powershell
& 'D:/Users/wuxianzhi/anaconda3/python.exe' -B -X utf8 -c "from pathlib import Path; p=Path('wiki/04_Experiments/OAP_Fisher_20261122_Code.md'); fence=chr(96)*3; header, code=p.read_text(encoding='utf-8').split(fence+'python\n',1); exec(compile('\n'*(header.count('\n')+1)+code.split(fence,1)[0],str(p),'exec'))"
```

完整数值输出为标准输出上的 JSON。如需另存，可将命令输出重定向到新的路径。报告包含 Fisher 矩阵和主要结果。代码从 [OAP_Fisher_20261122_Code.md](OAP_Fisher_20261122_Code.md) 的 Python 代码块加载。计算是确定性的，未使用随机种子。

## 输入与参数

输入根目录为 `work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/`。

- `bundle/code/inverse_backend_v2.py` 和 `bundle/frozen/` 提供原反演模型及回调。
- `bundle/data/instrument.json`、`bundle/data/instrument.npz`、`collection_20261021_111120/data/known.json` 和同目录的 `reference_calibration.npz` 提供仪器、波长、ROI 和参考光谱校准。模型的配置取自原反演 manifest。
- `collection_20261021_111120/data/observations.npz`、`output/fullband_job_stream01/fullband_GH5.npz` 和 `output/inverse_run01/joint_spectra.npz` 用于确认三份观测一致。这里的 `output/` 位于同一 collection 目录内。
- `output/inverse_run01/summary.json` 给出七参数展开点和原 Jacobian 奇异值。使用原中心差分步长 `[1e-6 µm, 1e-7°, 1e-7°, 1e-4 nm, 1e-4 nm, 1e-4 nm, 1e-4 nm]`，另用半步长复核。
- 基线为各点等方差、相互独立。AR(1) 复核使用相邻波长相关系数 0.5 和 0.9，各 ROI 独立且保持相同单点边际方差。波段、ROI 和理想已知约束比较均在本次原反演最优点计算。

验证结果及适用范围见 [OAP_Fisher_20261122.md](OAP_Fisher_20261122.md)。
