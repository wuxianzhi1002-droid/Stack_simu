from __future__ import annotations
import json, platform, time
import numpy as np
import scipy
import cupy as cp

print(json.dumps({"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__, "cupy": cp.__version__, "device_count": cp.cuda.runtime.getDeviceCount()}, sort_keys=True))
cp.show_config()
started = time.perf_counter()
x_cpu = np.arange(4096, dtype=np.float64).reshape(64, 64)
ref = np.sum(np.exp(1j * x_cpu / 1000.0), dtype=np.complex128)
x_gpu = cp.asarray(x_cpu, dtype=cp.float64)
y_gpu = cp.exp((1j * x_gpu) / cp.float64(1000.0))
out_gpu = cp.sum(y_gpu, dtype=cp.complex128)
cp.cuda.get_current_stream().synchronize()
got = complex(out_gpu.get())
print(json.dumps({"cpu_dtype": str(x_cpu.dtype), "gpu_input_dtype": str(x_gpu.dtype), "gpu_exp_dtype": str(y_gpu.dtype), "gpu_sum_dtype": str(out_gpu.dtype), "cpu_reference": [ref.real, ref.imag], "gpu_result": [got.real, got.imag], "absolute_error": abs(ref-got), "elapsed_s": time.perf_counter()-started, "gpu_memory_pool_used_bytes": cp.get_default_memory_pool().used_bytes(), "status": "tiny_gpu_kernel_completed"}, sort_keys=True))
