# 来源

- COMSOL线程local/01a1a58e-314b-7e03-85de-1bb93f8347c2：本轮read_thread读取最近3轮，确认25 mm、300 mm角度入口与缩小到6 mm的讨论。只读，不向线程派发。
- work/01_simulation_models/comsol_optiland_reproduction_20261107_v1/frozen_prescription.json：当前工程源尺寸/坐标/光栅参数；哈希见RESULTS.md。
- wiki/01_Projects/COMSOL_Optiland_Review_20261107/FINAL_REVIEW.md：冻结参数与几何模型验证边界，旧模型长波线宽。
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/sources/Chen2013_1030001.pdf：原始论文；第3、4页已有PNG经视觉核对；提取文本Chen2013_extracted.txt。
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/design_model_v3.py：仅提取纯函数，避免导入模块造成旧输出目录写入；哈希见RESULTS.md。
- work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/material_caf2_2014.json：材料系数、适用波段及来源；哈希见RESULTS.md。
- https://www.researching.cn/ArticlePdf/m00006/2013/33/10/1030001.pdf ：论文原站，2026-11-10直接访问超时，在线检索已返回原文段落。
- https://www.newport.com/t/grating-physics/f/plane-holographic-reflection-gratings/ ：制造商关于光栅理论分辨率、照明宽度与狭缝/像差限制的说明。
- https://www.thorlabs.com/catalogpages/804.pdf ：历史制造商目录，确认79线/mm、63°/75°参数类型有实际先例；不作为当前供货、价格、200 nm效率或新系统性能证明。
