---
type: code_note
status: reviewed
created: 2026-10-13
updated: 2026-10-13
sources:
  - ../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/
  - ../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/
  - ../../work/02_analysis_code/multi_roi_gpu_20261010/run_gpu_explore.py
  - ../../work/04_results_and_datasets/optical_spectrum_web_unknown_film_20261011/gpu_088bf3b86b424ac0bf48b8de8f58b533/
tags: [web, GPU, tilt, execution-backend]
---

# 8768/8769执行位置选择与GPU大倾角生成修复

用户要求：选CPU则CPU生成，选GPU则GPU生成；不得因倾角超过±0.005°自动切换CPU。βx/βy输入各允许±0.2°。探索结果继续标未验证。

## 原因与修复

原失败任务1695917、1695950采用βx=0.02°、βy=0.05°，调用共享远程旧`run_gpu_explore.py`；冻结远程validator仍限制±0.005°，在启动阶段失败。8769磁盘上的独立新版上传链路尚未被运行中的服务加载。8768还保留按角度强制改CPU的前端分支。

两页前端现按`backend`选择提交到`/api/jobs`或`/api/gpu/jobs`。大倾角GPU请求选探索生成入口；后端也将旧浏览器提交的`simulate`大倾角请求规范为`simulate_explore`，执行位置仍为GPU。每次探索任务上传独立`run_gpu_explore.py`和`explore_contract.py`，sbatch调用作业目录入口。

独立入口用中性角度校验其余设置并初始化冻结后端，再由`ExplorationSpatialBackend.configuration`接收真实±0.2°几何参数进行空间传播。原冻结共享GPU源及资格哈希不改。保留有限性、资源、角谱覆盖检查。选择不支持的配置时明确报错，不隐藏切换后端。

2026-10-13确认两服务无活跃计算后重启；页面JS版本更新为`20261013-backend-choice`。实际HTTP静态文件检查两页都保留GPU选择，均无强制CPU分支。未修改用户新增的高倾角反演功能。

## 实跑记录

通过8769真实API复跑失败任务的相同配置：L100.1 μm、βx0.02°、βy0.05°、膜厚30/10/40/40 nm、五ROI、200–600 nm、0.02 nm输出、N512/W1.6 mm、pupil128×512、ROI24×96、节点0.625 nm。

新网页任务`gpu_088bf3b86b424ac0bf48b8de8f58b533`，Slurm1696589。新上传入口SHA256为`3645e103ac5477919b19674985e590181d87ce7e350268f08bcf94f8cb3480c5`，已核对远程同值。原失败文件保留。

2026-10-13最终核对：1696589在16:50:05开始、16:52:20结束，Slurm为COMPLETED、退出码0，墙钟2分15秒。manifest记录NVIDIA GeForce RTX5090，网页结果API返回`backend=remote_gpu`。sbatch实际调用独立作业目录内的入口，入口SHA256与manifest及本地一致；此次未切换CPU。

`spectrum.npz`已回收：`spectra`形状(5,20001)，波长轴200–600 nm、步长0.02 nm，参数[100.1 μm,0.02°,0.05°]，所有光谱值有限，反射谱数值范围0.2290230161–0.6374246447。光谱计算118.3336秒，初始化1.7529秒，入口总耗时120.1403秒；上述耗时不包含排队。validation仍为unverified，未执行该高倾角配置CPU/GPU配对或extended收敛抽查。

结果、manifest、summary与原始stdout/stderr保留于本页来源所列任务目录；本次生成链路实跑成功，原±0.005°validator失败已经消除。

GPU探索仍不执行页面所选extended数值加密检查，结果标未验证；实跑通过只说明该配置生成链路正常，不构成大倾角物理准确度或反演认证。
