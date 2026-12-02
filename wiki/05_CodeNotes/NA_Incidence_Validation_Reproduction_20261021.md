---
type: code_note
status: draft
created: 2026-10-21
updated: 2026-10-21
sources:
  - ../../work/02_analysis_code/na_incidence_validation_20261021_v2/
  - ../../work/04_results_and_datasets/na_incidence_validation_20261021_v2/
tags: [NA, incidence, independent, GPU, reproduction]
---

# 独立NA—中心角验证复现

## 边界

本次新增独立均匀平行样品筛查，不修改既有空间系统、旧任务或已冻结反演。实际采用硬截止、单位立体角等入射功率的圆锥分布，空气NA=sin(alpha_max)，用精确三维旋转生成方向并与样品法线点乘。s/p等入射功率，模式内12次腔返回相干，模式间原始反射功率求和。不是高斯RMS NA、接收NA或最大求积点NA。

1mm均匀硬光斑与中心200µm ROI仅给出同一空间面积因子，均匀样品参考归一化后抵消。本轮固定理想全角收集，不模拟实际NA=.0125接收截断、空间楔角、衍射、OAP或真实Jones；不能由此签署整机精度。

## 代码、输入与复现入口

本地代码：`work/02_analysis_code/na_incidence_validation_20261021_v2/`。初版v1、其部署权限失败、错误单位导致的非有限数失败及归档全部保留。v2只修复原输入margin已为nm却又乘1000的接口错误，并增加波长范围与有限性断言；原TMM/材料代码未修改。

云端：`/mnt/stack_simu_data/na_incidence_validation_20261021_v2/`，仅通过`GPU-cloud4090`，GPU UUID `GPU-02ebce16-ed3c-d8c7-f158-7ba133a7b389`；数据盘UUID `f6a39a1f-2c71-43c1-af42-23c865183f5d`。共享锁`.stack_simu_gpu.lock`，不取消其他任务，不重建锁inode，不格式化盘。沿用旧云环境Python3.11/CuPy13.6.0，环境只读复用，依赖版本以实际output/environment.json为准。

新数值入口`run_cloud.sh`先核设备/盘/无GPU进程并取得共享锁，3540秒硬运行限制。只有部署版本与目录全新且无未知回执时，允许本地执行：

```powershell
$env:PYTHONUTF8='1'
$py='D:/Users/wuxianzhi/anaconda3/python.exe'
$code='work/02_analysis_code/na_incidence_validation_20261021_v2'
& $py "$code/cloud_ops.py" deploy
& $py "$code/cloud_ops.py" launch
```

上述新任务本轮已执行，不应再次执行deploy/launch。已存在回执仅查询；终态后只执行一次回收及本地读回：

```powershell
& $py "$code/cloud_ops.py" status
& $py "$code/cloud_ops.py" collect
& $py "$code/readback.py"
```

`bundle/manifest.json`逐文件冻结SHA，`launch_receipt.json`记录唯一PID；所有SSH请求/原始stdout/stderr/返回码本地保存。云端output/environment.json登记实际执行源SHA及环境。冻结原接口仅选取AST定义，不执行其模块顶层，不替换原代码。

## 数值定义与验收

- 原名义硅石/空气/四膜/吸收基底；材料改进用户豁免，不称身份或实验色散已验证。
- 同一腔长100.24µm、四膜[23,17,47,33]nm，扫描NA0/.001/.002/.003/.005/.01/.02/.05/.1及中心角0/.01/.05/.1°。
- 原EQ99X源谱/QE/通量/光子权重；高斯ILS FWHM=.1nm为名义设置；严格内部.002nm，输出200–600nm/.02nm共20001点；样品/单位参考分别乘权、卷积、采样后作比值。
- 径向GL阶4/8/16/32/64/128，方位16→32独立加密；谱比绝对差门2e-5，不是参数精度门。未收敛点必须标记，不强行签通过。
- CPU/GPU全严格波长轴、法向s/p、原12路径有限和及原仪器合成谱闭合门1e-9，通过才继续扫描。
- 本轮反演仅腔长未知，四膜与中心方向已知；有限NA生成分别用NA0单角失配和已知NA匹配模型反演。独立bounds[100,100.5]µm，seed20261021+case编号，新DE总体popsize8/16代、严格完整ILS目标，GPU局部中心差分B=3，局部50nfev。生成真值不传给inverse.py，不以旧恢复或真值作初值。
- 无噪声；不等于有噪声精度。尚不包括四膜未知/中心角未知联合反演、噪声重复传播、实测角分布或工程可接受NA认证。

## 输出

本地同名results保存完整bundle、运行日志、回收tar、逐数组读回、forward.csv、各20001点NPZ、gap_bias.csv与图。实际完成数量、失败和参数差以读回结果报告为准，不以代码存在或进程启动称通过。

v2已实际完成：退出0，总240.9698秒；36谱/12拟合全部回收和逐数组验证。结果见[[../04_Experiments/NA_Incidence_Validation_Results_20261021]]。谱/数值通过不改变理想模型与名义材料的适用边界。

## 腔长与四膜未知的独立补验

代码`work/02_analysis_code/na_incidence_joint_inverse_20261021_v1/`，同名results保存**实际部署完整bundle**（包含继承angular_model、原接口/namespace、仪器数组、四个原始观测、实际config及guard）；不向云端提供generator_truth或旧拟合。run_joint.py不读取真值。readback_joint.py只在本地对已回收解做后验评分。

四固定对照：(NA,chief)=(0,0),(.005,0),(0,.1),(.005,.1)，各做单角失配/匹配两个模型。未知L/HSQ/PSS/SOC/TiO2，bounds分别[100,100.5]µm/[20,40]/[1,20]/[30,50]/[30,50]nm；NA与chief仍为已知。每组新seed2026102100+编号，GPU-DE popsize8/16代，两个局部初始盆地（新总体最优、bounds中点），50nfev；GPU中心差分B=11，步长L1e−6µm/膜1e−4nm。保存所有局部候选与奇异值；有限搜索不等于全局或唯一认证。

先在非生成参数点用完整严格波长轴核CPU/GPU总体与Jacobian、退化至已知膜模型；q4/phi8仅在3个独立bounds点与q8/phi16全轴核对通过2e−5后采用。不是未经验证的减少积分点。仅在本独立小NA=.005、chief≤.1°控制范围验证，不推广大NA未知膜模型。

实际已部署并唯一启动，不得重复deploy。终态后本地入口：

```powershell
$joint='work/02_analysis_code/na_incidence_joint_inverse_20261021_v1'
& $py "$joint/prepare_joint.py" status
& $py "$joint/prepare_joint.py" collect
& $py "$joint/readback_joint.py"
```

`prepare_joint.py deploy`仅用于没有既有输出/部署/回执的全新版本。运行guard共享锁、前驱退出核对、2800秒硬限，2400秒后不发新fit；不重置本轮总连续等待上限，不创建周期任务。

最终已完成8/8联合拟合并回收，退出0/240.8502秒。`joint_parameter_errors.csv`为后验真值评分，原拟合完整候选、初始点与残差NPZ保留。`seal_delivery.py`核两个bundle/全部NPZ有限性/CSV/源与文档SHA，并保存末次只读GPU/退出状态；不触发新的数值计算。源码及本地复现路径已实际封存，不把匹配模型舍入误差当实验精度。
