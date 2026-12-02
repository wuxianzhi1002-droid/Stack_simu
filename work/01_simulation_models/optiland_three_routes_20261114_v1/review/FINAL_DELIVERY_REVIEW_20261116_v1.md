# 三路线最终交付审查（2026-11-16）

三路线的候选仿真、纠偏、负结果比较与独立审查交付完成。当前三个候选均未通过仪器验收，未得到满足全带Δλ≤0.04nm的可定型系统。这里完成的是允许全部失败的比较研究，不是科学门槛通过。

原始/失败版本均保留；未新增光学追迹、未覆盖冻结母基线。最新母汇总：`work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md`。

## 逐项交付与科学状态

| 要求 | 交付状态 | 证据与限制 |
|---|---|---|
| ORG1 | 交付完成 | 原母线程实际fork三路回执与sourceThreadId已核对，非空白新建。 |
| ORG2 | 交付完成 | 全量prompt、基线及源接口/硬阈值已派发并实际执行；纠偏记录保留。 |
| ORG3 | 交付完成，审计有限 | 分目录独立工作、最终回报母线程；A/C旧M1串线被拒收并纠正。未做操作系统级文件访问隔离或全历史取证，不能保证绝对不可互读。 |
| BASE1 | 交付完成，基线负结果 | 88×17×7680原生人口与4099归档全核验；不具备仪器通过证据。 |
| BASE2 | 交付完成，有限采样 | 布局/落点/正权重同像元见证与源人口证据齐全；不是连续包络收敛。 |
| BASE3 | 交付完成 | f75真实入口冻结，f300仅旧元数据；最终冻结4099项哈希不变。 |
| A_ROUTE | 交付完成，候选未通过 | d25 q0/1/2、d50 q1共5984条件/45957120 histories；75/100线密度仅试点。返程光栅未建模使原单程CCD反事实。 |
| A_ORDERS | 评估交付完成，分拣未解决 | q0/q2对q1碰撞及传播级次范围已分析；无保全带且有效的分拣处方或实际效率，未冒称完成合格分拣。 |
| A_COMPARE | 评估交付完成，受限比较 | 原生方向色散/非线性、几何宽度及UV效率因子说明已交付；不是纯材料dn/dλ或含真实效率的合格比较。 |
| B_ROUTE | 交付完成，候选失败 | 三同步通道1628条件/12503040 histories，真实实体mask后预期CCD全零；替代布局仅试点。 |
| B_UV | 评估交付完成，硬件未证 | 原厂部分带内均值、AOI和缺证区间已列；200–255nm及过渡实际曲线缺失，R+T+A+S=1。 |
| B_STITCH | 评估交付完成，实用拼接未通过 | 理想20/17nm过渡记账及总3511.517184mm² CCD面积已报；无有效CCD输出和真实膜曲线，不能交付无缝实用光谱。 |
| C_ROUTE | 交付完成，候选失败 | 全芯完整光纤重排采用物理路由/端口，1496正式条件加1496实体mask；不人造移动焦面像。 |
| C_GEOM | 交付完成，受限几何 | 132×10×10mm路由、.45mm中心距、包层净空/弯曲界、150mm折镜及级间净空缺口均量化；FRD/导光损耗未证。 |
| A1 | 科学门槛未通过 | A单程存在跨级同像元正权重反例且返程漏交互；B/C有效预期CCD像缺失，无完整像包络通过。 |
| A2 | 科学门槛未通过 | 未证明连续全芯像包络净空≥27µm；反事实有限ray-hull净空不能作通过。 |
| A3 | 科学门槛未通过 | B/C预期路径输出零，A二次光栅支路未解；均无全带连续有效接收通过。 |
| A4 | 科学门槛未验证 | 没有波动PSF、完整源/瞳收敛、像元积分及全场ILS/FWHM证据。R90/有限几何宽度均非实物R。 |
| A5 | 科学门槛未通过/未证 | 元件清口径及候选外形已列；A毛坯/CCD封装未知，C折镜150mm无装调边余且挡上游光；不是已知所有实体超限。 |
| A6 | 科学门槛未验证 | 完整UV材料、镀膜、级次效率、QE缺数据，未知项保持未知；几何入口约53.4–53.8%与真实整机通量明确区分。 |
| A7 | 风险评估交付完成，制造未证 | 三路线供应、UV定制、装调/公差、重排FRD与大CCD风险已列；没有样机/报价/容差通过。 |
| DELIVER | 交付完成 | 三路实际执行代码、模型表示、原始数据、日志、静态/交互布局、落点、门槛表、复现说明与清单均存在。交互HTML存在与哈希已核，未逐浏览器交互测试。 |
| COMPARE | 交付完成 | 母最终v2包含A1–A7、尺寸/面积、复杂度成本定性比较、风险与无可定型路线结论；无采购报价。 |
| FAIL_RELAX | 交付完成，适用范围有限 | 给出具体布局冲突、C净空缺口、A刚移参考预算及受限近Littrow .1353nm/507.5mm/3.38压缩规划；不宣称普遍下界或4切片必通过。 |
| REVIEW | 交付完成，L1与有限L2 | root独立全归档SHA、源人口、原始几何交互/矩阵、图像QA和关键统计；未验证L3整机、连续相空间或实物PSF。 |

## 独立核验边界

A正式5984+B正式1628原始条件SHA全量核对；C1496原始人口和1496实体mask逐份复算；C最终4788登记项和冻结母4099登记项大小/SHA全量匹配。A全部5984条件返程光栅交互独立计算。完整范围和排除项见相应审计JSON。

静态CCD图已查看并修正排版；交互HTML只核验存在/哈希，未把浏览器交互测试写成通过。采样保持完整源人口/NA权重并保留失败光线，但未证明连续源/瞳、全带插值、波动PSF或制造公差收敛。

B/C零值指当前已审计条件下预期路径的CCD权重；未追踪非预期多次反射，不等于实物任意杂散光总功率为零。A图与几何宽度均受第二次光栅交互遗漏限制，不能报告为物理探测结果。

入口几何接受约53.4–53.8%超过40%的角向目标；这不代表CCD收到同样比例，也不代表镀膜/吸收/衍射效率/QE后的绝对通量。

后续建议是先处理全局实体交互，再对存活候选做PSF/采样收敛与真实效率闭环。本轮未执行下一轮重设计。

## 可复核来源

- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/final_C_and_frozen_archive_independent_audit_20261116_v1.json`；SHA256 `af84691cd979de1ea712320803a299a17099e9afe1af46299341b7c1ad489e3c`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_AB_final_manifest_independent_audit_20261116_v1.json`；SHA256 `8662edf34525981661c37baec0f464ac1f7b4c297a358d2ec396532af599df19`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/AB_supplements_independent_audit_20261116_v1.json`；SHA256 `01241863720b8d9c78151df1c3b2aa41faa0e61808d67991a39cb68841d5de88`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_A_return_grating_interaction_audit_20261116_v1.json`；SHA256 `cf55f226f9a9e4d38fbfc9085503d5b47765c2a986202a561e4998add77d0ced`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_C_full_population_independent_audit_20261116_v1.json`；SHA256 `cbca26cb9d03d4f548b6443af17cd67b6349e1b8eeb367ee16ae5ede0cd94994`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_C_overlay_full_readback_20261116_v1.json`；SHA256 `e67ea738ab0e43a414d2e0fd66332cb05bc3e1fb17a49e3c02c699c8cdff8d19`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/route_C_fold_witness_controls_20261116_v1.json`；SHA256 `9414a9cbd248dfa3763266a8cd89de94b35554f7d501c1ce4b71e4c7821768ef`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/review/C_BASELINE_CHANGE_CLARIFICATION_20261116_v1.md`；SHA256 `80114b00190c16a869ef20b5eca6100d709c157def75ef2bf3ad3358003914f7`。
- `work/01_simulation_models/optiland_three_routes_20261114_v1/mother/synthesis/THREE_ROUTE_SYNTHESIS_v2.md`；SHA256 `8e8718d70ec5b4eaad206cd5f6ecb9ee8e7fdbcd9d5f96d13bd57bedb1d846cb`。
