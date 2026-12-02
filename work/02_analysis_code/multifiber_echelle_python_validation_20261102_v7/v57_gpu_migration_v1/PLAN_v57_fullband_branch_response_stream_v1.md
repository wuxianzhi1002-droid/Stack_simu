# v57 全带 branch response/calibration/holdout 计算方案与资源估算

## 目的

在全部 375 个 `(fiber, order)` 分支上执行独立 Python/CuPy 2D 响应计算，用 branch calibration 冻结 `W_branch=max_i W90_i` 和 branch PCHIP 色散映射，再使用未参与调参的 holdout 验证。chief-ray 几何审计只用于风险排序和色散映射采样设计；它不能替代全芯响应、有效面阵损失、固定提取或FWHM判定。

## 输入规模与已知边界

- 固定operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`：1519 calibration responses、794 independent holdouts、375 branches；1519校准行中1478为handoff-side branch响应。25个nominal fiber/wavelength points及所有schedule handoffs/holdouts均在清单内。
- 响应规模为2313个波长/级次/纤芯键 × 37个芯节点 = **85,581个有限芯节点响应**。所有37芯应按原面积权重非相干合成，再做像元面积积分。单阶branch分别保留；几何相邻order不作未经定义的合并。
- 已有1nm扫描仅供覆盖边缘/余量/候选order筛选。其accepted-ray边缘余量375支最小0.0002399px，24支低于0.05px；要对这些分支补直接active-array能量与全芯PSF检查。几何中心线插值当前已对全375支两级验证，62高风险支三级验证；heldout误差仅为经验样本最大值，不能作为连续误差严界。
- 现有固定提取calibration plan的branch宽度规则为 `W_branch=max_i W90_i`，holdout不得用于选择W。W90必须从校准响应二维功率、独立的branch PCHIP centerline和cross-dispersion法线算出；ROI外损失和有效阵列裁切不重归一。

## 分批策略

### A. 全部必需校准响应

- 按`(fiber, order)`串行，branch内波长排序；执行全部1519条calibration记录，不以端点或稀疏抽样代替。
- 每条响应逐个运行37个core nodes；保留节点确定性hash，GPU仅同时跑一个node/response producer，进行37芯面积权重非相干累计。
- 对有限ROI逐层增长，当前p1601 anchor仍显示窗口/固定条带未闭合。推荐支持可选矩形像素窗口：cross-dispersion方向按ROI闭合增长，dispersion方向单独增长并通过外沿功率与profile变化确认；需保证与同一方格像素、pixel-area积分和active-mask定义等价。未验证矩形producer前，继续使用现有方形ROI，不得因节省计算裁小信号区。
- 每个branch完成全部校准response后，取所有W90_i最大值并冻结W_branch；将每个cal response统一用W_branch形成compact profile。只保存profile、标量、37节点hash及输入/代码hash；每个map scratch在确认固定profile/哈希落盘后逐条删除。保留一个branch当前calibration scratch窗口，不保留全计划所有2D maps。

### B. 所有holdout

- W_branch和centerline/map冻结后，运行全部794条holdout；不得用holdout更新W、切线、centerline或像素到波长映射。
- 记录holdout的`W90_i`/EE90、固定profile捕获率、ROI/有效阵列外能量、FWHM和节点hash。holdout未通过时需回到独立校准点重设并重跑受影响branch，不能用holdout调参后再报它通过。

### C. 自适应补点与收敛

- **覆盖边缘：** 优先24支1nm accepted-ray余量<0.05px，特别余量最低的(f4,m61)、(f1,m40)、(f1,m79)、(f4,m50)、(f5,m72)、(f2,m61)、(f1,m62)、(f4,m47)、(f3,m63)等。对其分段边界两侧和最小余量波长附近独立追迹/响应；报告传感器内功率、面阵外功率、遮挡和order分支。
- **handoff：** manifest的handoff左右校准点和midpoint holdout全部执行。handoff两侧保持order-separated结果；除非有任务书规定的效率权重/分区组合，不根据几何近邻自行blend。对边缘失配、branch变更或快速响应变化处加独立midpoint。
- **映射曲率：** 375支已完成0.25nm采样、62支对高曲率/边界风险进一步0.125nm采样。将中心线残差与响应profile对应，若映射残差相对固定0.020nm门限过大则在相邻calibration点间继续细化；验收映射精度需预先给出门限并做holdout。
- **最差FWHM候选：** 完成A/B后按每个fiber/order branch profile排序；对局部最大值、最近邻变化异常和handoff邻域增加独立波长点。只在候选最坏点做更高ROI、NR/Nphi、GL子像元积分两级以上收敛及再独立点确认。全带粗扫结果不得当最终最差值，最差值本身需要收敛。

## 计算资源与存储估算

### GPU时间（估算，不是实测全带时间）

唯一实测锚点是当前f5/200nm/m110 p1601 nested ROI中node35：约128.97秒。该节点复用经像素重叠验证的p1201中心块，只新算1601²−1201²=1,120,800个环带像素。按同一查询吞吐对每个response满patch像素数线性缩放，估算1个37芯response及2313条全计划如下：

| ROI patch | 像素/response | 估算秒/单芯节点 | 估算秒/37芯response | 全2313 responses GPU小时 |
|---:|---:|---:|---:|---:|
| p201 | 40,401 | 4.65 | 172 | 110.5 h |
| p401 | 160,801 | 18.50 | 685 | 439.9 h |
| p601 | 361,201 | 41.56 | 1,538 | 988.1 h |
| p801 | 641,601 | 73.83 | 2,733 | 1,755.1 h |
| p1601 full from empty | 2,563,201 | 294.95 | 10,913 | 7,011.6 h |

这是按像素数缩放的单GPU基础值，不包括启动、几何context、分支校准、IO、GPU非线性和失败重试。实际规划至少按基础值×1.5留时间（p201约166 GPU-h、p401约660 GPU-h）；最大风险branch可能需要超过p1601，不能拿这个表保证窗口闭合。p1601的全patch估算明显高于当前nested环带实测，所以必须针对性评估矩形窗口和branch自适应ROI，而不是立即把所有响应跑到p801/p1601。

### 存储

- 旧的逐响应保存37张p201 node maps规模约616MB/13 responses，即47.38MB/response；全2313条约**109.6GB**，已经超过目前50GiB数据盘可用容量。按像素数估算p401约436GB，p601约980GB，p801约1.74TB。此种落盘方案不可采用。
- 已实现的branch-stream producer逐节点仅保留有界weighted-map accumulator，正式完成后默认移除该临时累计图；校准阶段只暂存当前branch的2D response maps，以冻结W_branch，随后转为compact profile并逐条移除map。holdout不保留响应2D图。单response结果保留compact profile、response scalar、37个节点map hash、run/operator/context/input hashes与checkpoint。CPU p21 smoke实际小patch输出response JSON 11,366B、profile 647B、retained map 3,679B；这不是full-size压缩率预测。
- 以保守每个compact response 50KB估算全2313行约116MB；加上375 branches、上下文、日志和checkpoint按1GB预算仍低于当前远端约31GB余量。应在每批10–25条之后复核实际平均输出/最大branch calibration scratch和`df`，保留至少2GB余量。
- 最大scratch估算按同一branch最多5条校准响应同时存图：p201原始float64图上界约1.6MB，p401约6.4MB，p801约25.7MB，p1601约102.5MB（压缩前；再加一个活动producer accumulator与安全余量）。实际schedule目前各branch `expected_calibration_rows`为3–5，运行器应按manifest精确计算，而非固定猜测。

## 开始前门禁与执行顺序

1. 先实现新的dense context producer：从全375分支已验证chief-ray样点/每支0.25nm曲线（高风险62支用0.125nm）生成独立centerline、tangent、s→lambda表；对manifest calibration/holdout直接point test并绑定全部hash。不要沿用有395nm误差0.123nm的稀疏5点branch mapping。
2. 将dense context送入branch-stream producer；GPU full-map producer还须与同输入CPU独立map/profile/W90闭合，现有CPU小patch闭合不能冒充full-p201/p401闭合。报告像元、profile逐bin、EE90、W90、FWHM和误差门限。
3. 先启动一条representative low-margin/handoff branch的完整calibration branch pilot，检查ROI闭合、全芯、profile、固定W、resume、输出大小和真实每响应耗时；通过后分片串行运行其余branch。所有calibration rows先于该branch holdouts。
4. 按每25条response checkpoint/哈希/空间/吞吐更新计划；任何runner修改都保留版本并更新复现/代码索引。GPU实例不停止、不重复提交现有p1601；只有原作业完成且资源空闲后，按新的明确批次从检查点运行。
5. 最终full-band report仍要做全部coverage boundary/order-handoff/heldout/最坏FWHM自适应加密及误差界。chief-ray三层经验采样结果不是最终接收/分辨率结论。
