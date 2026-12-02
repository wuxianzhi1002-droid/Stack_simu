# 来源

- `work/01_simulation_models/optiland_five_fiber_redesign_20261109_v1/stage2a/effective_config_v2.json`：本次完整源和光栅参数来源；旧任务只读。
- `wiki/01_Projects/Optiland_Five_Fiber_Camera_Focus_Review_20261109/FINAL_REVIEW.md`：上一阶段范围与未验收条件。
- `work/01_simulation_models/optiland_five_fiber_high_throughput_20261109_v1/review/`：本线程实际代码、JSON、NPZ、日志、图；各JSON与归档清单记录哈希。
- 同任务`executor/calculate_throughput_geometry_v2.py`、`throughput_geometry_v2.json`、`throughput_native_grating_rays_v2.npz`：已消费并独立审查的协同结果。v1在中途被执行端修改，不能作为最初不可变版本。
- [Newport Optics Fundamentals](https://www.newport.com/n/optics-fundamentals/)：光学不变量的一般说明；高NA投影展量由本次积分推导。
- [Newport Resolving Power](https://www.newport.com/n/resolving-power)：实际系统分辨率受入口宽度、像差、衍射和探测器共同影响。
- [ESO CES image slicers](https://www.ls.eso.org/sci/facilities/lasilla/instruments/ces/newhtml/slicers.html)：像切分方法实际使用，未将其效率/波段套用到本任务。
