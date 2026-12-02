# 实际计算输出

2026-11-10；参数分析，不是原生求解结果。

```json
{
  "scope": "6 mm first-order parameter feasibility; no native solver or hardware-resolution validation",
  "environment": {
    "python": "3.12.4",
    "numpy": "1.26.4"
  },
  "source_hashes": {
    "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\design_model_v3.py": "2dafb9e298217b373f72bcfb9f30615790f7636e4385e57cd8498c260e0c7555",
    "work\\01_simulation_models\\paper_chen2013_echelle_200_600_20261105_v1\\material_caf2_2014.json": "82918a1f7711f9b187d0d85111d8b5a41baaecc93b6697d9fe10a242e9567fe6",
    "work\\01_simulation_models\\comsol_optiland_reproduction_20261107_v1\\frozen_prescription.json": "f317da54cc5247a29029adabb63db090afd0bd0cebac739e00316d1500f8e28a"
  },
  "cases": {
    "fixed_300mm": {
      "angle_deg": 46,
      "sigma_per_mm": 54.49,
      "prism_apex_deg": 55,
      "f_col_mm": 300,
      "f_cam_mm": 300,
      "slit_um": [
        20,
        30
      ],
      "rotation_deg": -15,
      "circular_source": false,
      "orders": [
        44,
        131
      ],
      "order_count": 88,
      "K_nm": 26176.757152777336,
      "N_illuminated": 470.648615065235,
      "grating_footprint_disp_mm": 8.63733923775436,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.028973555216928765,
      "max_rectified_slit_width_nm": 0.019996705935219995,
      "max_two_pixel_gradient_scale_nm": 0.026654840979578927,
      "max_raw_y_slit_width_nm": 0.020106371619216155,
      "cross_span_mm": 23.482028465025543,
      "main_span_mm": 13.881584862774723,
      "min_linear_geometric_edge_gap_mm": 0.07855239442625717,
      "accepted_NA_paraxial": 0.01,
      "uniform_NA022_fraction": 0.002066115702479339,
      "format_fits_27p648": true
    },
    "scaled_72mm": {
      "angle_deg": 46,
      "sigma_per_mm": 54.49,
      "prism_apex_deg": 55,
      "f_col_mm": 72,
      "f_cam_mm": 72,
      "slit_um": [
        20,
        30
      ],
      "rotation_deg": -15,
      "circular_source": false,
      "orders": [
        44,
        131
      ],
      "order_count": 88,
      "K_nm": 26176.757152777336,
      "N_illuminated": 470.648615065235,
      "grating_footprint_disp_mm": 8.63733923775436,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.028973555216928765,
      "max_rectified_slit_width_nm": 0.08331960804940478,
      "max_two_pixel_gradient_scale_nm": 0.1110618374144332,
      "max_raw_y_slit_width_nm": 0.08377654842894411,
      "cross_span_mm": 5.662298173984434,
      "main_span_mm": 3.3474168274161697,
      "min_linear_geometric_edge_gap_mm": -0.00729596247683828,
      "accepted_NA_paraxial": 0.041666666666666664,
      "uniform_NA022_fraction": 0.035870064279155185,
      "format_fits_27p648": true
    },
    "46deg_150mm": {
      "angle_deg": 46,
      "sigma_per_mm": 54.49,
      "prism_apex_deg": 55,
      "f_col_mm": 150,
      "f_cam_mm": 180,
      "slit_um": [
        20,
        30
      ],
      "rotation_deg": 0,
      "circular_source": false,
      "orders": [
        44,
        131
      ],
      "order_count": 88,
      "K_nm": 26176.757152777336,
      "N_illuminated": 470.648615065235,
      "grating_footprint_disp_mm": 8.63733923775436,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.028973555216928765,
      "max_rectified_slit_width_nm": 0.03854849867820857,
      "max_two_pixel_gradient_scale_nm": 0.04560360177150723,
      "max_raw_y_slit_width_nm": 0.054350415150294,
      "cross_span_mm": 14.105176276714374,
      "main_span_mm": 8.350261992494456,
      "min_linear_geometric_edge_gap_mm": 0.031288688253251706,
      "accepted_NA_paraxial": 0.02,
      "uniform_NA022_fraction": 0.008264462809917356,
      "format_fits_27p648": true
    },
    "balanced_63deg": {
      "angle_deg": 63,
      "sigma_per_mm": 79,
      "prism_apex_deg": 65,
      "f_col_mm": 120,
      "f_cam_mm": 150,
      "slit_um": [
        20,
        30
      ],
      "rotation_deg": 0,
      "circular_source": false,
      "orders": [
        37,
        112
      ],
      "order_count": 76,
      "K_nm": 22364.147844483465,
      "N_illuminated": 1044.0747114134163,
      "grating_footprint_disp_mm": 13.2161355875116,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.015531662666423087,
      "max_rectified_slit_width_nm": 0.02580870855612585,
      "max_two_pixel_gradient_scale_nm": 0.032830855073557305,
      "max_raw_y_slit_width_nm": 0.04590422217126137,
      "cross_span_mm": 16.503186797456657,
      "main_span_mm": 15.739154694188509,
      "min_linear_geometric_edge_gap_mm": 0.04994800937845323,
      "accepted_NA_paraxial": 0.025,
      "uniform_NA022_fraction": 0.01291322314049587,
      "format_fits_27p648": true
    },
    "compact_75deg": {
      "angle_deg": 75,
      "sigma_per_mm": 79,
      "prism_apex_deg": 70,
      "f_col_mm": 100,
      "f_cam_mm": 120,
      "slit_um": [
        20,
        30
      ],
      "rotation_deg": 0,
      "circular_source": false,
      "orders": [
        40,
        121
      ],
      "order_count": 82,
      "K_nm": 24244.612580824014,
      "N_illuminated": 1831.3953666440736,
      "grating_footprint_disp_mm": 23.18221983093764,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.008190476110839265,
      "max_rectified_slit_width_nm": 0.016321931221632918,
      "max_two_pixel_gradient_scale_nm": 0.027954306126695895,
      "max_raw_y_slit_width_nm": 0.040516405165345645,
      "cross_span_mm": 16.313722740175834,
      "main_span_mm": 23.86887878962093,
      "min_linear_geometric_edge_gap_mm": 0.025700839042734458,
      "accepted_NA_paraxial": 0.03,
      "uniform_NA022_fraction": 0.018595041322314047,
      "format_fits_27p648": true
    },
    "full_200um_core": {
      "angle_deg": 75,
      "sigma_per_mm": 79,
      "prism_apex_deg": 70,
      "f_col_mm": 300,
      "f_cam_mm": 100,
      "slit_um": [
        200,
        200
      ],
      "rotation_deg": 0,
      "circular_source": true,
      "orders": [
        40,
        121
      ],
      "order_count": 82,
      "K_nm": 24244.612580824014,
      "N_illuminated": 1831.3953666440736,
      "grating_footprint_disp_mm": 23.18221983093764,
      "coverage_gap_nm": 0.0,
      "max_diffraction_scale_nm": 0.008190476110839265,
      "max_rectified_slit_width_nm": 0.054406437483165905,
      "max_two_pixel_gradient_scale_nm": 0.03354516735731135,
      "max_raw_y_slit_width_nm": 0.07653886661852546,
      "cross_span_mm": 13.633870968551904,
      "main_span_mm": 19.948174649339045,
      "min_linear_geometric_edge_gap_mm": -0.02336448053983843,
      "accepted_NA_paraxial": 0.01,
      "uniform_NA022_fraction": 0.002066115702479339,
      "format_fits_27p648": true
    }
  },
  "grid": {
    "tested": 1512,
    "invalid_base_geometries": [],
    "passing_count": 69,
    "best_by_sum_focal_lengths": [
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 65.0,
        "fc": 120.0,
        "fa": 150.0,
        "sum_f_mm": 270.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02580870855612585,
        "two_pix_nm": 0.032830855073557305,
        "cross_span_mm": 16.502454716545483,
        "main_span_mm": 15.739154694188509,
        "gap_mm": 0.05004928926784391
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 70.0,
        "fc": 120.0,
        "fa": 150.0,
        "sum_f_mm": 270.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02579327555547295,
        "two_pix_nm": 0.03266686086834246,
        "cross_span_mm": 20.34317874444497,
        "main_span_mm": 15.750756965834967,
        "gap_mm": 0.0673497619653105
      },
      {
        "angle": 75.0,
        "sigma": 79.0,
        "apex": 70.0,
        "fc": 150.0,
        "fa": 120.0,
        "sum_f_mm": 270.0,
        "diff_nm": 0.008190476110839265,
        "slit_nm": 0.010881287484557248,
        "two_pix_nm": 0.027954306125301524,
        "cross_span_mm": 16.30052074678324,
        "main_span_mm": 23.843069336814985,
        "gap_mm": 0.0449109753467809
      },
      {
        "angle": 63.0,
        "sigma": 54.49,
        "apex": 70.0,
        "fc": 120.0,
        "fa": 180.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.01542894380007024,
        "slit_nm": 0.025623336750515067,
        "two_pix_nm": 0.026727292957848127,
        "cross_span_mm": 24.49675035313417,
        "main_span_mm": 12.97611568767522,
        "gap_mm": 0.04209541982794746
      },
      {
        "angle": 63.0,
        "sigma": 54.49,
        "apex": 70.0,
        "fc": 150.0,
        "fa": 150.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.01542894380007024,
        "slit_nm": 0.020498669400412055,
        "two_pix_nm": 0.03207275154941775,
        "cross_span_mm": 20.405808291015322,
        "main_span_mm": 10.804483317957821,
        "gap_mm": 0.04305209284662581
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 60.0,
        "fc": 120.0,
        "fa": 180.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.025820332223788937,
        "two_pix_nm": 0.027462882462973567,
        "cross_span_mm": 16.567979575181223,
        "main_span_mm": 18.878973429672428,
        "gap_mm": 0.044314463991127796
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 60.0,
        "fc": 150.0,
        "fa": 150.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.020656265779031152,
        "two_pix_nm": 0.03295545895556828,
        "cross_span_mm": 13.798826123002472,
        "main_span_mm": 15.723443575116175,
        "gap_mm": 0.045032521739017284
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 65.0,
        "fc": 120.0,
        "fa": 180.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02580870855612585,
        "two_pix_nm": 0.02735904589463109,
        "cross_span_mm": 19.80294565985458,
        "main_span_mm": 18.88698563302621,
        "gap_mm": 0.06005914712141269
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 65.0,
        "fc": 150.0,
        "fa": 150.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02064696684490068,
        "two_pix_nm": 0.032830855073557305,
        "cross_span_mm": 16.494482045878467,
        "main_span_mm": 15.730117242002537,
        "gap_mm": 0.0582332907125771
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 70.0,
        "fc": 120.0,
        "fa": 180.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02579327555547295,
        "two_pix_nm": 0.02722238405695205,
        "cross_span_mm": 24.411814493333964,
        "main_span_mm": 18.90090835900196,
        "gap_mm": 0.08081971435837261
      },
      {
        "angle": 63.0,
        "sigma": 79.0,
        "apex": 70.0,
        "fc": 150.0,
        "fa": 150.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.015531662666423087,
        "slit_nm": 0.02063462044437836,
        "two_pix_nm": 0.03266686086834246,
        "cross_span_mm": 20.334919381223298,
        "main_span_mm": 15.741713903283419,
        "gap_mm": 0.0756338604888871
      },
      {
        "angle": 75.0,
        "sigma": 79.0,
        "apex": 70.0,
        "fc": 200.0,
        "fa": 100.0,
        "sum_f_mm": 300.0,
        "diff_nm": 0.008190476110839265,
        "slit_nm": 0.008160965613417935,
        "two_pix_nm": 0.03354516735036184,
        "cross_span_mm": 13.578349743823413,
        "main_span_mm": 19.858470508679233,
        "gap_mm": 0.04466867787627985
      }
    ],
    "best_angle_le_65": {
      "angle": 63.0,
      "sigma": 79.0,
      "apex": 65.0,
      "fc": 120.0,
      "fa": 150.0,
      "sum_f_mm": 270.0,
      "diff_nm": 0.015531662666423087,
      "slit_nm": 0.02580870855612585,
      "two_pix_nm": 0.032830855073557305,
      "cross_span_mm": 16.502454716545483,
      "main_span_mm": 15.739154694188509,
      "gap_mm": 0.05004928926784391
    }
  },
  "balanced_129_to_257_delta": {
    "max_rectified_slit_width_nm": 0.0,
    "max_two_pixel_gradient_scale_nm": 0.0,
    "cross_span_mm": 3.0290946142486064e-06,
    "main_span_mm": 0.0,
    "min_linear_geometric_edge_gap_mm": -1.5347971320522902e-06
  },
  "ideal_1d_lsf_fwhm_nm": {
    "fixed_300mm": {
      "200.0": 0.007240674206956287,
      "400.0": 0.017494238317191872,
      "600.0": 0.033056998658413474
    },
    "balanced_63deg": {
      "200.0": 0.008404886137362925,
      "400.0": 0.01786416249769375,
      "600.0": 0.028581757381008602
    },
    "compact_75deg": {
      "200.0": 0.005318113061965017,
      "400.0": 0.011296452825343974,
      "600.0": 0.018503938403238572
    }
  },
  "ideal_1d_lsf_dx_halving_delta_nm": -8.375887927680736e-09
}
```
