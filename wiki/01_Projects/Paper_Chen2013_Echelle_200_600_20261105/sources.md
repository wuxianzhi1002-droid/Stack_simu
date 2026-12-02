# sources

日期2026-11-05；任务TASK_PAPER_CHEN2013_ECHELLE_200_600_20261105。

## 用户来源与任务边界

用户指定论文链接，并要求计算设计200–600nm、0.04nm光谱仪。用户随后明确允许自由选择入口和探测器。本次不继承其他多光纤/Zemax任务的参数和验收；原COMSOL/Zemax/Optiland文件未改动。

## 原始资料

1. 陈少杰等，2013，《中阶梯光栅光谱仪快速设计与谱图分析的数学模型》，光学学报33(10),1030001。DOI10.3788/AOS201333.1030001。[原始PDF](https://www.researching.cn/ArticlePdf/m00006/2013/33/10/1030001.pdf)。本地：`work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/sources/Chen2013_1030001.pdf`。SHA256424ebde6a036514125c39b7d91143313153ee2d0c49a1524de901b508d470c07。
   - 第2页图1：结构组成；图2：主/交叉色散坐标。
   - 第3页式3–15：Littrow中心、自由光谱区、一阶线色散、探测器和狭缝限制、棱镜出射角。
   - 第4页式16–30：级次、边界谱区与谱图范围。
   - 第5页式31–37及图3：谱图近似坐标及优化点列图。后者缺原始处方，不宣称复现。
   - 第6页表1、图4/5和结论：原参数、模型/实测区分及未考虑像差的边界。
2. Corning Specialty Materials, Calcium Fluoride Code9575，2014-07，厂家原始资料（分销商托管副本）。[PDF](https://www.sydor.com/wp-content/uploads/Corning-Calcium-Fluoride-CaF2.pdf)。本地：`work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/sources/Corning_Code9575_CaF2_2014.pdf`。SHA256ea9206122cae688a5dcd1cc1b4c2f7c38c2e4b013defb0b18a47fc9fba20ed40。
   - 第2页：相对N2指数测量表、真空波长与参考温度。
   - 第3页：四项Sellmeier、20°C系数与185–2326nm适用区间，紫外级别说明。代码输入在material_caf2_2014.json；13点基准检查结果在results_v3/material_check_v1.json。
3. [Corning OptiGrade2024资料](https://www.corning.com/media/worldwide/csm/documents/Corning_AdvancedOptics_OpticalGradeCaF2_DataSheet.pdf)：在线提取的A3等与表内n不一致，约1.2e-3残差；初稿采用后被审计拒绝。未取得可本地检查的PDF，不判断差异源于原文、版本或提取。最终不以此版本提供色散系数；results_v1/v2不作为材料验证通过的结果。
4. [Daimon与Masumura，Applied Optics41,5275–5281,2002](https://opg.optica.org/ao/abstract.cfm?uri=ao-41-25-5275)：核对CaF2覆盖深紫外的原始测量工作身份和氮气参考。未取得全文表格，未从二手数据库复制其系数进入最终计算；最终采用来源2的Corning系数。

## 代码与结果证据

共同前缀：`work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/`。

| 文件 | 用途 |
|---|---|
| extract_paper_v1.py、inspect_material_pdf_v1.py | 已执行原始PDF读取、文本提取和页面渲染 |
| material_caf2_2014.json、material_check_v1.py | 可核对材料输入和13点基准 |
| design_model_v3.py | 最终矢量光栅、Snell双面、局部像面、整数区间、狭缝投影和谱图 |
| validate_model_v3.py | 标量圆瞳LSF、狭缝/像元积分、1848点、有限口径847000条、局部源线性化、气体指数敏感性和数值检查 |
| final_checks_v1.py | 最终同材质模型968→1848点、Jacobian步长减半和阈值检查 |
| results_v3/system_parameters_v3.json | 设计输入、参考坐标、原论文一阶复算与谱图参数 |
| results_v3/validation_v3.json | 模型内性能、有限口径平面位置、全部检查的实际结果 |
| results_v3/final_checks_v1.json | 检查结果和运行环境版本 |
| results_v3/order_intervals_v3.csv、order_traces_v3.csv | 88级次覆盖和原始像面轨迹 |
| results_v3/linewidth_samples_v3.csv | 逐点像元积分LSF及单列像差预算场景 |
| results_v3/spectral_format_v3.png、resolution_and_sampling_v3.png | 本次实际生成并检查的最终图 |
| REPRODUCE.md、manifest_v1.json | 命令、依赖、参数、种子、验证边界及哈希 |

光栅、Snell和圆瞳OTF是本次显式实现的理想理论模型。没有把另一任务中的2°N-BK7结果、论文单条Hg线宽或原生软件求解成功移植成新设计全谱合格结论。
