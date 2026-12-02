# B1 P0 local reproduction

Task: `TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`, phase P0 only.

## Scope

These scripts calculate scale-only nominal image-plane center distances and record local OpticStudio/API availability. They do not create a Zemax model, launch OpticStudio, trace rays, calculate PSF/POP, perform cloud/GPU work, generate spectra, or run inversion.

## Run

Working directory: repository root `D:\激光干涉仪\simulation\Lumerical_simulation\STACK_simu`.

```powershell
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_geometry.py
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_environment.py
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/p0_api_probe.py
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/verify_p0_outputs.py
D:\Users\wuxianzhi\anaconda3\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_v1/seal_manifest.py
```

Geometry/environment: `D:\Users\wuxianzhi\anaconda3\python.exe` (Python 3.12.4); only the standard library. API probe: `D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe` (Python 3.11.15; existing `pythonnet`/`clr` modules detected; no package installation). No random seeds, cloud, GPU, or remote host are used.

Outputs are written to `work/04_results_and_datasets/b1_shared_image_zemax_20261028_v1/`. Geometry is a nominal scale-only mapping of the five approved object centers; signed clearance is center spacing minus the projected core diameter or nominal bare-cladding OD. Coating, ferrule/seat, adhesive, stripped length, fanout and bend radius are unknown and excluded. The G0 125 μm cladding OD is an unverified design-note assumption.

The environment script only reads local registry entries, checks named paths/processes/environment variables, and makes a short TCP connection attempt to `127.0.0.1:1055`. The API probe first refuses to launch if an OpticStudio process already exists, then creates its own standalone application, reads API-license status and empty system mode, and closes only that owned application. It creates no model or analysis and runs no trace. API entitlement is established only if `api_license_valid` is true in `p0_api_probe.json`; local port availability alone is not proof.

Observed probe result for this P0 run: OpticStudio 2024 R1.00, ZOSAPI initializer succeeded, standalone API license valid (`PremiumEdition`), owned application created and closed. The API interface did not expose an `app.Version` property; product version is identified by the Windows registered product entry and installation path. The base Python 3.12 initially lacked pythonnet; the probe was rerun successfully using the already-existing `POP_V2` environment. Both initial failures are preserved in the result directory; nothing was installed.

## Verification level

L1: output schema and formulas can be statically reviewed. Local execution is recorded in the output logs and manifest. No optical simulation or optical/numerical qualification is claimed.
