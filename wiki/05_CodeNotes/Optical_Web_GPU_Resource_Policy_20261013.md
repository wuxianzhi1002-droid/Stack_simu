---
type: code_note
status: reviewed
created: 2026-10-13
updated: 2026-10-13
tags: [gpu, web, scheduling]
---

# 8768／8769 GPU 可用资源优先策略

## 一句话结论

新提交任务默认优先可用 GPU，5090 有空闲则优先5090，否则使用空闲4090；两者均忙时先排5090，再检查4090空闲资源。CPU／GPU执行位置仍遵循网页选择，不自动改为CPU。此改动是资源调度与设备适配，不改变物理模型或反演范围。

## 网页与接口

- 两页新增独立于光学参数的 `gpuPolicy` 选择：`available_first`、`only_5090`、`only_4090`。
- 光谱生成、当前光谱反演、NPZ上传反演和8769七参数入口均传递 `gpu_policy`，旧客户端不传时默认可用优先。
- `GET /api/gpu/resource-policy` 返回版本 `20261013-available-first-v1`、默认策略与执行边界。
- 此策略应用于新提交任务；此前已经提交的作业保持原配置，不擅自取消或改写。

## 调度与安全

1. 提交前读取实际 `sinfo` 可用GPU数量；两者都空闲优先5090，都忙先排5090。空闲数量是快照，不保证提交时资源仍在，也不绕过Slurm优先级。
2. 5090作业仍为PENDING时，每30秒检查一次资源；发现4090可用，以 `scancel --state=PENDING` 原子状态过滤取消原等待作业。
3. 必须核对原作业确实CANCELLED，才提交4090版本。若已进入RUNNING，则不创建第二份、不换卡。
4. 4090提交回执保存在独立 `slurm_id_4090.txt`，丢失SSH响应时读同一回执重试；job.json保存原／新作业编号和转交原因。
5. 5090请求8核；4090请求6核。每次仍仅申请一张GPU。错误明确报出，不回退CPU。

## 设备检查边界

原资格1686832含5090设备身份；不能仅替换设备名称冒用。每作业上传独立 `web_device_gate.py`，核对冻结CPU/GPU源哈希。相同运行时复用存档；不同设备／运行时先在计算节点执行缩减波段迁移闭合（400–402 nm、N256、pupil16×64、ROI12×48），包括空间节点、NUFFT、连续光谱、ILS响应、批量proxy、局部Jacobian、候选排序与局部端点。

只有GPU与inverse检查均通过才写本作业的device_qualification.json；原存档不改。结果带实际GPU runtime及device_transfer范围。缩减波段迁移通过**不是**4090全波段、当前配置收敛或实验精度认证；探索配置仍保持未验证。

## 实际验证与限制

### 2026-10-14：网页运行时限缩短

8768／8769所有新GPU任务（生成、TMM反演、探索反演、七参数与完整空间分支）统一申请 `01:00:00`，不再固定4小时；API版本为 `20261014-walltime60-v1`，返回 `walltime_minutes=60`。该上限包括设备检查、初始化与计算，不包括排队。任务超时保留已写出的原始产物和日志，不自动延长，也尚未承诺所有入口自动断点续跑。

当前已提交且确认PENDING的网页任务1701027通过 `scontrol update` 原位缩短为1小时，实际 `scontrol show job` 已核实 `TimeLimit=01:00:00`；不取消、不重复提交，原提交脚本保留原4小时历史内容，实际调度时限以控制器记录为准。没有更改原12小时第三阶段批次1700973，本次范围仅为网页任务。

两页合同测试分别10／16次路由通过，测试同时检查60分钟脚本及无4小时字段；不改光学内核、bounds、ILS或优化器设置。减少申请时限不等于已经获得资源，也不保证排队更短。

- 两页离线接口测试分别捕获10／16次请求，覆盖生成、反演、上传、默认值及非法策略拒绝；通过。
- 资源选择三种组合（两卡均空闲、仅4090空闲、都忙）及取消竞态（CANCELLED／RUNNING／PENDING）模拟测试通过。只有确认取消的情况产生第二次提交。
- Python导入／编译、三份JS语法检查通过。
- 集群实查两种公共分区均存在，检查时两者可用数量均为0；这不是未来资源预测。
- `sbatch --test-only` 实查确认4090的8核请求被每卡6核限制拒绝；6核单4090与6核双分区请求均通过资源提交预检查。最早双分区8核失败不能归因于“不支持双分区”。当前显式资源策略不依赖双分区提交。
- **尚未进行真实4090数值实跑／完整网页回收认证。** 预检查和接口测试不能代替CUDA实跑，也不能宣称已有4090速度或精度结果。

## 来源路径

- `../../work/02_analysis_code/optical_spectrum_web_gpu_20261011/{app.py,remote_tasks.py,static/}`
- `../../work/02_analysis_code/optical_spectrum_web_unknown_film_20261011/{app.py,remote_tasks.py,static/}`
- `../../work/02_analysis_code/multi_roi_gpu_20261010/web_gpu_policy.py`
- `../../work/02_analysis_code/multi_roi_gpu_20261010/web_device_gate.py`
- `../../work/02_analysis_code/multi_roi_gpu_20261010/test_web_resource_policy.py`
