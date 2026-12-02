# 已保存几何的独立读回

在仓库根目录运行以下命令。使用 Python 3.12.4，NumPy 1.26.4，无随机输入。

```powershell
python -B work/01_simulation_models/michelson_sample_arm_optiland_20261128_v1/review/audit_saved_geometry.py work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1
```

脚本读取正式几何与追迹、原始样品五点配置和折转坐标基。在样品局部面重算物点，在接收侧从三维终点投影并独立查找最近纤芯，以纤芯半径判断命中。扫描 OPD 对两臂返回场取 P1 上同点的近轴相位修正。三波长和五个入瞳方向只作离散几何核对。执行成功，75 个组合均通过，两类样品支路与三种镜位的参考支路共 375 条目标光线。

读回数据和两项输入 SHA-256 见 `work/04_results_and_datasets/michelson_sample_arm_optiland_20261128_v1/independent_review/geometry_readback.json`。脚本默认打印 JSON。初版调试目录 debug2 也曾用于读回；本说明附带的输入哈希对应正式目录。
