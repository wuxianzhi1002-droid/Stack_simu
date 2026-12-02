# v75: independent audit and postprocessing recovery (corrected recovery-note provenance)

Task: `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`.

This version does not rerun Huygens. It verifies the complete 905-field v72 continuation, all referenced CFG/TXT/NPZ files, imported v71 hashes, v72 frozen input hashes, finite 256×256 PSF arrays, and five existing non-normalized 9 µm pixel-response files. It then opens the saved v72 native model for chief-ray traces only at 400 nm/order 56, using ±0.005 nm and ±0.0025 nm steps. No PSF analysis is run. The resulting dispersion vectors are used to reconstruct five local pixel-integrated LSF profiles and compare 181-node outputs to the existing 91-node v68 anchor.

The v72 process ended after completing all 905 PSFs and five pixel NPZ files, but before final report/manifest persistence. The captured console error was a missing-source-filename reference in the final SHA collection; v72 outputs remain unchanged. The earlier v71 process exit cause remains unknown.

## Environment and command

- Ansys Zemax OpticStudio 2024 R1, existing local ZOS-API license (dispersion-only trace).
- Python `D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe`, NumPy, SciPy, pythonnet.
- From repository root:

```powershell
& 'D:/Users/wuxianzhi/anaconda3/envs/POP_V2/python.exe' 'work/02_analysis_code/multifiber_echelle_zemax_20261101_v75/audit_and_rebuild.py' 2>&1 | Tee-Object 'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75_console.log'
```

Outputs are new v75 JSON/continuation/manifest files under `work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75/`; no v71/v72 files are changed. The manifest records SHA256/size for all 905 PSF triplets and five pixel-response arrays.

## Qualification boundary

This is a 400 nm/order56 anchor only. A ≤0.020 nm local projected FWHM, if observed, is not full-band resolution qualification. The 37/91/181 node sets are nonnested; sensitivity comparisons do not prove source-area convergence. The wavelength-step comparison checks local geometric dispersion, not complete PSF wavelength interpolation or final extracted spectra.


## 实际运行与独立终验（2026-11-03）

- 执行状态：报告为 `905/905 Huygens inputs verified; dispersion-only checks, pixel-LSF reconstruction, and manifest completed`，errors=0；本版只运行色散主光线差分与离线数组处理，没有再次计算Huygens。OpticStudio自有API实例已关闭。
- 终验逐项复核manifest全部3800条输入/输出记录的路径、大小和SHA256，均匹配；解码905个唯一PSF NPZ，均为有限正积分的256×256阵列。
- 五路局部LSF FWHM 0.007861–0.008082 nm。相对v68 91节点锚点，最大功率变化0.00207%，最大FWHM绝对变化0.0000860 nm、相对变化1.067%。同一模型的±0.005与±0.0025 nm色散幅值最大相对差1.80e-8。
- 控制台保留 `FRU__delta_init(): Attempt to start when running!`；报告仍为errors=0且自有API实例已关闭。提示原因不明，不据此推断结果有效或无效。
- 严格限定400 nm、56级和五路各181节点；37/91/181节点集非嵌套，面积积分收敛未证明。此报告不等于独立Python全带验收或最终全带结论。
