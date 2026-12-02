# B1 shared-image Zemax P1 v1 reproduction

Task: `TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01`, phase P1. Local OpticStudio only.

Interpreter: `D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe` (existing Python 3.11/pythonnet environment; no package installation). Installation: `D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00`.

From repository root, after confirming there is no other OpticStudio process:

```powershell
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v1/inspect_zosapi.py
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v1/build_and_trace.py
D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe work/02_analysis_code/b1_shared_image_zemax_20261028_p1_v1/audit_p1.py
```

The script creates only its own standalone application, builds a new model in the sibling P1 model directory, traces geometric rays at 200/400/600 nm, saves native ray arrays and model readback, closes only its owned application, and reopens the saved model for readback. It does not use cloud/GPU or run PSF/Huygens/POP, non-sequential stray light, fiber propagation/FRD, spectrum generation, inversion, or web changes. All optical dimensions are nominal engineering assumptions unless identified otherwise in `p1_config.json` and the result manifest. Actual holder/coating/fiber assembly feasibility is not inferred from the bare-cladding envelope.

Status: scripts/config are saved before execution. Validation remains pending until command logs, native ZMX, model readback, ray arrays, and manifest are present and audited.
