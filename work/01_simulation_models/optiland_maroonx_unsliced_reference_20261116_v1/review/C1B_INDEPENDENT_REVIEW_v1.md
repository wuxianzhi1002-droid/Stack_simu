# C1b全级次17点审查（CCD复核待结束）

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01；2026-11-17。

## 已取得的证据

- 原生1445条件全部完成：蓝54级、红31级，每级17点；共83个不同echelle级次。1106新算，339精确复用。组件日志核对B2/B3各目标各执行一次；中途JSON锁异常只修复元数据writer，无物理或源变更。
- 原始光线stream审查及最终来源/hash闭环通过。检查源身份/完整分母、native反射与Snell/相位、前向传播及已声明实体，不替代真实效率/波动PSF。
- 包络评估使用1445规则网格+11个已审额外波长，共1456条件。对所有有效科学光线及零权几何控制点，采用相邻波长凸片的并集，不截CCD、不按能量百分位缩小包络。
- 17点最小净空：蓝同级4.340867px、蓝邻级2.890117px、红同级2.626383px；红邻级与两臂非邻级在10px截断搜索内未发现更小值（只能写≥10，不能报精确10）。2px硬门槛有限样本通过，10px软目标未达。
- 9→17点净空变化：蓝同级.008041px、蓝邻级.009811px、红同级.006965px，均≤.2px；只是lambda采样层级比较，不是芯面/角向收敛。

## 尚待完成

固定CCD的1445完整坐标、功率、口径、点源瞳及实体独立复核正在运行。完成前不宣布C1b整体审查通过。其后先核验可配置采样器，再独立加密芯面与角向至少两次；不能沿用32/48采样声称分辨率已收敛。

## 边界

几何包络算法复用同一个受控多边形距离内核，未声称第二套完全独立距离实现。光学主体由Optiland原生计算；入口远心中继/末端相机仍为理想参考。FSR标签不是物理滤波器，未证明全波段非选echelle级次和所有寄生q的杂散光隔离。尚未证明真实波动PSF、全带.04nm、制造可行性或绝对通量。

来源：
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_native_closure_v1.json
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_native_stream_audit_v1.json
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/C1b_full17_envelope_levels_v1.json
- work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/dispatch/STAGE_C1B_POST_PROMPT_v1.md

## 最终审查补记：C1b有限门槛通过

producer完成后，父补核此前因reader瞬态锁未登记的目标；最终1445全部通过，其中1106新map做局部标量独立重算，339不变旧map按已审hash继承。manifest1449项由父全部重新核对通过。文件：review/C1b_final_closure_v1.json。

全源CCD接受比例每纤40%；以已入系统原生接受人口为分母的条件CCD接受比例100%。两者均是几何量，不包含反射率/光栅效率/材料吸收/QE。点源瞳最坏working F：蓝2.105506、红2.063929。全场最大lens半径蓝119.5798mm/红172.5568mm，是跨场通光跨度，不是单源点瞳直径。

独立root谱迹图review/C1b_full17_spectral_layout_v1.png/SVG实际生成并目视检查完成，1456个离散native条件；不能当均匀谱连续CCD或lambda-power。

下一步先对红591.891889820279nm的几何参考线验证源角收敛。旧32/48下第1至4纤单峰半高宽约.04638/.04738/.04895/.05001nm；第5纤存在两个半高连通区，外包跨度.05410nm，不能直接称单峰FWHM。9到17条chief标定线的导数敏感性约.1%，尚待源角收敛与独立profile复核。这是风险预检，不是合格分辨率结论，不改变冻结光学结构。

C1b仅有限L2几何一致性/波长采样检查，不是整个阶段C或实际仪器通过。禁止将本通过扩展为全带.04nm或源角已收敛。
