# A/B 补充独立审计与 A 效率公式勘误 — 2026-11-16

## A/B supplement 独立审查摘要

协调线程 `review/AB_supplements_independent_audit_20261116_v1.json` 给出并核验以下只读数据：

- A supplement 的6个artifact哈希/字节数均匹配；其1496条q=+1 raw引用与此前母线程独立核验的formal raw表吻合。
- 从实际A raw重新计算3个指定样本的几何Dλ90，均与CSV完全一致（差值0）。最差R90代理为846.649，位于m116/F1/224.693194nm；最大Dλ90为0.688238nm，位于m44/F5/588.976625nm。两者不是同一条件。两项都只是CCD到达射线的90%几何代理，非FWHM/仪器分辨率，不能替代A4验收。
- B supplement列出的输入/输出及原件保护项哈希/字节数均匹配；面积值A=19,591.041024 mm²（16.737×单CCD基线），B三CCD合计3511.517184 mm²（3×基线）。本地A/B补充均已逐项独立复核。
- 原厂Semrock规格为band-average，不能作为逐波长保证；dispatch已有目录摘录记录，本轮web PDF reopen timeout，无新下载逐页复核。

协调独立审计文件：`work/01_simulation_models/optiland_three_routes_20261114_v1/review/AB_supplements_independent_audit_20261116_v1.json`。

## A 的效率公式勘误

另核对新增 `route_A/executor/supplement_v1/efficiency_formula_erratum_v1.md`。该文件明确为公式记账勘误，不更改原 supplement、原 main report、主manifest、原始射线或数值。单射线效率链显式分列：入口几何接受率、入口OAP反射率、echelle特定级效率、CaF2入口界面、体吸收`exp(-alpha L_ray)`、出口界面、交叉光栅q效率、分选端口、相机反射率与CCD QE。文本正确指出吸收的实际长度是玻璃内几何路径`L_ray`而非`nL`，界面/体吸收应分开避免双计；从已含入口与下游几何损失的`CCD/fullNA` ledger直接开始时，不应重复乘入口几何效率或重复应用已编码的遮挡mask。

勘误覆盖此前公式未显式列入口OAP反射与CaF2 bulk attenuation的缺口。未知实测参数保留未知，不默认1。仅修正未来效率账本表达，不新增光学结果，不改变A1失败、A4未验证或路线总体状态。小型erratum manifest声明原supplement哈希未变；本轮读取两文件并比对其声明值一致，未更改任何A executor文件。

## 路径

- A原补充：`work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/supplement_v1/route_A_supplement_v1.md`
- A效率勘误：`.../route_A/executor/supplement_v1/efficiency_formula_erratum_v1.md`
- A/B补充审计：`work/01_simulation_models/optiland_three_routes_20261114_v1/review/AB_supplements_independent_audit_20261116_v1.json`
- B补充审查：`mother/synthesis/route_B_supplement_review_v1.md`
- A几何补充审查：`mother/synthesis/route_A_supplement_review_v1.md`
