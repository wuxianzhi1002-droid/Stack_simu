# Route A reproduction notes

## Scope

Reproduce post-processing and figures from preserved native raw/checkpoint outputs for `TASK_OPTILAND_THREE_ROUTES_20261114_01_A`. No trace is needed to regenerate the report metrics or plots. Formal outputs are retained under this executor.

## Environment

- Windows PowerShell; Python 3.12.4 (Anaconda)
- numpy 1.26.4; scipy 1.13.1; threadpoolctl used by native scripts; matplotlib 3.8.4; plotly 5.22.0
- Existing Optiland dependency was used for v6 native formal traces; the current standalone Python environment does not import Optiland. No dependency was installed in this continuation.
- CPU only; route trace scripts were designed for one BLAS thread. No remote machine used.

## Rebuild from existing raw files

From repository root:

```powershell
python work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/routeA_postprocess_native_v2.py
python work/01_simulation_models/optiland_three_routes_20261114_v1/route_A/executor/routeA_create_figures_v1.py
```

The postprocessor SHA-checks every raw file against its summary and checkpoint before writing `routeA_native_postprocess_v2.json`, the per-fiber band power ledger CSV, and same-order sampled point-spacing CSV. The figure script reads the existing d25 q=+1 full summary/raws and creates the sparse CCD PNG and interactive ray-path HTML.

## Original native formal commands

The original `route_A_native_v6.py` CLI accepts `--full-density` and `--full-q`; the formal branches were d25 q=0,+1,+2 and d50 q=+1. Each branch has 88 orders x17 FSR nodes and 7,680 histories per condition. The original CPU runs and logs are retained in `logs/` and raw/checkpoints are retained. A rerun is unnecessary for this handoff.

One earlier invocation mistakenly combined `--pilot` with `--full-density 50`; the v6 CLI independently runs both requested pilot anchors and the formal branch when `--full-density` is set. Thus d50 q=+1 was fully traced, but d50 q=0/+2 were not. This branch is explicitly a sensitivity case, not a complete d50 system.

## Inputs and key hashes

- Candidate model: `models/routeA_candidate_d25_v6.json` (SHA-256: `e46e52707cb6398892155002d48f139f3d1f7373cb9c20eb63d7324638a1f6f6`)
- Native postprocess script: `routeA_postprocess_native_v2.py` (SHA-256: `63bb02883e9ba46a719cbf8ac153c6afb2949e90167acbc2878fdc5da9fffef5`)
- Figure script: `routeA_create_figures_v1.py` (SHA-256: `468600fbf16be32ad917c60d68b61215ed9b0b7649691e090381f718a20e25e4`)
- Full raw/checkpoint SHA results: `results/routeA_native_postprocess_v2.json` and manifest.

## Validation state

The report is geometry-only for efficiency and resolution. The 17-node/order grid is not a continuous spectral convergence proof. No PSF, pixel-area line-spread, real coating/grating efficiency or detector QE qualification was performed. A1 has positive same-pixel counterexamples. Preserve all failure and pilot outputs; do not use geometry weights as measured spectral power.
