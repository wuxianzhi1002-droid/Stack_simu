# Sources

- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/run_model.py` — 本轮 Optiland 顺序模型及追迹实现。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/ray_summary.json` — 当前运行所用版本、参数、折射率和追迹检查值。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/optiland_native_model.json` — Optiland `Optic.to_dict()` 输出。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/ray_paths.csv` — 各射线在源面、光栅、棱镜两面的坐标和方向。
- `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/BuildBeamGratingPrismV3.java` — 只读参数来源；COMSOL 光栅和棱镜几何定义。
- `work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism/REPRODUCE.md` — COMSOL 步骤参数、验证边界。
- Local Optiland package: `work/06_environment/open_optics_validation_20261001/Lib/site-packages/optiland/geometries/standard_grating.py`, `interactions/diffractive_model.py`, `materials/material.py`.
- Local N-BK7 material file: `work/06_environment/open_optics_validation_20261001/Lib/site-packages/optiland/database/data-nk/glass/schott/N-BK7.yml`.
- Official Optiland docs, surface interaction overview: https://optiland.readthedocs.io/en/latest/developers_guide/surface_overview.html
- Official Optiland docs, interaction models: https://optiland.readthedocs.io/en/latest/developers_guide/interaction_models.html
- Official Optiland docs, materials: https://optiland.readthedocs.io/en/latest/api/api_materials.html
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/manifest.json` — 交付代码和结果文件哈希。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/make_interactive_html.py` — 从已保存追迹结果生成独立离线 Plotly HTML 页面。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/optiland_beam_grating_prism_interactive.html` — 交互式 3D 光路查看页。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/build_step1_echelle.py` — Step 1 单独光栅模型、原生固定级次追迹及解析全带级次网格。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/step1_summary.json` — 参数、检查值及当前分析边界。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/REPRODUCE.md` — 命令、输入来源、验证结果和级次参数冲突说明。
- `work/01_simulation_models/optiland_beam_echelle_prism_20261105_v1/step1_collimated_echelle_only/step1_echelle_interactive.html` — Step 1 交互式离线光路与解析波长—级次页。

