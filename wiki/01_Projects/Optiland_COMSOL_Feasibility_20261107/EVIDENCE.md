# 可行性分析的实际来源核对

COMSOL线程已通过read_thread读取，仅作为请求上下文，不以其模型作为移植基准。以下只读代码在仓库根目录使用既有项目Python环境执行，无光学仿真或COMSOL运行。

```python
from pathlib import Path
import json,hashlib
repo=Path.cwd();load=lambda rel:json.loads((repo/rel).read_text(encoding='utf-8'));sha=lambda rel:hashlib.sha256((repo/rel).read_bytes()).hexdigest()
geom_path='work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json';cfg_path='work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json';native_path='work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchor_summary.json';budget_path='work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/energy_budget_uniform_step0025.json';base_path='work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json'
g=load(geom_path);cfg=load(cfg_path);a=load(native_path);b=load(budget_path);p=load(base_path)['parameters'];checks={q:sha(q) for q in [geom_path,cfg_path,native_path,budget_path,base_path,'work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_manifest.json','work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/final_manifest.json']}
assert checks[geom_path]=='7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b'
assert checks['work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_manifest.json']=='72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd'
report={'task_id':'TASK_OPTILAND_COMSOL_FEASIBILITY_20261107_01','status':'READ_ONLY_SOURCE_VERIFICATION_FOR_FEASIBILITY','current_optical_sequence':g['sequence'],'grating_and_prism_parameters':{k:p[k] for k in ['line_density_per_mm','blaze_deg','gamma_deg','f_col_mm','prism_apex_deg','prism_entry_distance_mm','prism_internal_reference_path_mm']},'active_slit_um':cfg['optics']['slit_um'],'legacy_first_order_slit_um':[p['slit_width_um'],p['slit_height_um']],'actual_camera':g['camera'],'actual_detector':g['detector'],'native_base_ray_count_arithmetic':a['wavelength_anchor_cases']*a['rays_per_anchor'],'dense_uniform_ray_sample_count_arithmetic':b['sample_count']*a['rays_per_anchor'],'dense_uniform_sample_count':b['sample_count'],'ideal_optical_loss_excluding_synthetic_eta_W':b['optical_loss_W'],'recorded_geometric_clip_W':b['geometric_clip_W'],'uniform_input':cfg['source'],'hashes':checks,'scope':'Read-only parameters/hash checks and arithmetic workload estimates. No COMSOL process, license checkout, model build or simulation; no use of existing COMSOL model geometry/results.'}
print(json.dumps(report,ensure_ascii=False,indent=2))

```

## 实际执行输出

```json
{
  "task_id": "TASK_OPTILAND_COMSOL_FEASIBILITY_20261107_01",
  "status": "READ_ONLY_SOURCE_VERIFICATION_FOR_FEASIBILITY",
  "current_optical_sequence": [
    "25 mm collimated circular pupil object plane",
    "Ideal reflective echelle; retained Step1 interaction",
    "CaF2 prism entrance face; clear 50 x 40 mm",
    "CaF2 prism exit face; clear 50 x 40 mm",
    "Native decentered reflective paraboloid, parent conic k=-1, clear diameter 68 mm",
    "One fixed flat CCD plane, 2048 x 2048, 13.5 um pixels"
  ],
  "grating_and_prism_parameters": {
    "line_density_per_mm": 54.49,
    "blaze_deg": 46.0,
    "gamma_deg": 7.5,
    "f_col_mm": 300.0,
    "prism_apex_deg": 55.0,
    "prism_entry_distance_mm": 80.0,
    "prism_internal_reference_path_mm": 45.0
  },
  "active_slit_um": [
    20,
    30
  ],
  "legacy_first_order_slit_um": [
    30.0,
    50.0
  ],
  "actual_camera": {
    "axis": [
      0.5696208207788382,
      0.6106947182664545,
      0.5500764325225164
    ],
    "ex": [
      -0.43929701670566024,
      0.7918661257317778,
      -0.4242241978388917
    ],
    "ey": [
      -0.6946583704589974,
      -1.1102230246251565e-16,
      0.7193398003386511
    ],
    "f_parent_mm": 298.9756691543958,
    "radius_mm": -597.9513383087916,
    "conic": -1.0,
    "offset_mm": 35.0,
    "sag_at_offset_mm": -1.0243308456041873,
    "patch_center_design_mm": [
      286.4897231187263,
      240.854265693383,
      276.6599097133407
    ],
    "vertex_design_mm": [
      302.4485988804465,
      213.7645047299387,
      292.0712168949746
    ],
    "clear_radius_mm": 34.0,
    "clear_diameter_mm": 68.0
  },
  "actual_detector": {
    "center_design_mm": [
      132.1175633745497,
      31.132110579119583,
      127.46524220686092
    ],
    "normal_design": [
      -0.5079256361388073,
      -0.695019503721045,
      -0.5088805730231215
    ],
    "main_axis_design": [
      0.701436128011282,
      0.009191223781807582,
      -0.7126730524763324
    ],
    "cross_axis_design": [
      0.4999989064723328,
      -0.7189321322995275,
      0.4828433313961438
    ],
    "pixels": [
      2048,
      2048
    ],
    "pixel_um": 13.5,
    "active_side_mm": 27.648
  },
  "native_base_ray_count_arithmetic": 7037184,
  "dense_uniform_ray_sample_count_arithmetic": 752856384,
  "dense_uniform_sample_count": 160046,
  "ideal_optical_loss_excluding_synthetic_eta_W": 0.0,
  "recorded_geometric_clip_W": 0.0,
  "uniform_input": {
    "quantity": "optical power spectral density",
    "lambda_range_nm": [
      200.0,
      600.0
    ],
    "constant_S0_W_per_nm": 1.2018309886183794e-12,
    "total_power_W": 4.807323954473517e-10,
    "additional_line_count": 0,
    "outside_range": "zero"
  },
  "hashes": {
    "work/01_simulation_models/optiland_paper_camera_20261106_v1/optical_geometry.json": "7cb34d35e72a6f6a8e6a85719851b80403bfe5e0bf30049ae4754455533e983b",
    "work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_config.json": "98aa7e06026d2dacbee2f5bde6a1b09a5bf49d9b7990f12f40b207a7bb1ceea8",
    "work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/native_anchor_summary.json": "3e24ff944574cb929f0603783914592e29189d26b3d3020d0875872031920fb1",
    "work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/energy_budget_uniform_step0025.json": "7c1c4c4d6516a7519da674b5b89d3153820e97fe0ac1203faa4ad5f75e2d6f1e",
    "work/01_simulation_models/paper_chen2013_echelle_200_600_20261105_v1/results_v3/system_parameters_v3.json": "7881efc569cdd46e239445ed59cf6804202060df555d8c54ef44bb01811dcb95",
    "work/01_simulation_models/optiland_uniform_spectrum_20261106_v1/final_manifest.json": "72b762bc536fc54d8d87ffd8ba03682ef3098528091e6e1b2e64d489f64f35dd",
    "work/01_simulation_models/optiland_spectrum_closed_loop_20261106_v1/final_manifest.json": "39f30d2993720403be935d1ebf3ab687d9df4bd86be45265e32d9c896a709df6"
  },
  "scope": "Read-only parameters/hash checks and arithmetic workload estimates. No COMSOL process, license checkout, model build or simulation; no use of existing COMSOL model geometry/results."
}
```
