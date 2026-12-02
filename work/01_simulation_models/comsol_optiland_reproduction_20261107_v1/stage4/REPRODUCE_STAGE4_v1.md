# 阶段4复现说明

任务 TASK_COMSOL_OPTILAND_REPRODUCTION_20261107_01。工作目录为本目录；使用 `D:\Users\wuxianzhi\anaconda3\python.exe` 与既有 NumPy/SciPy/Matplotlib；OMP/BLAS/MKL/NUMEXPR各最多4线程。无随机过程。不得在已有输出上重跑或覆盖，应在新目录复现。阶段2、3及旧Optiland资料只读，具体输入及SHA见 `stage4_input_manifest_v1.json`。

执行顺序：
1. `python run_stage4_forward_v1.py`：依次对88级计算冻结背景及21线，0.005nm中点与64点Gauss-Legendre；另对受影响级次计算64和128节点的纯线帧。真实数据位于逐级NPZ和JSON；FSR半开路由。
2. `python prepare_fine_windows_v1.py` 用于准备用户要求的局部窗口；提取器本身不读取线目录或源真值。
3. `python run_stage4_post_v1.py`：合成科学CCD、0.01nm盲提取及独立积分变化；COMSOL和Optiland各自构建像元波长边界和局部0.001/0.0005nm面积transfer，分别以本领域自己的标定、平场、CCD提取。所有transfer及结果单独保存。
4. `python validate_stage4_v1.py`、`python validate_line_quadrature_v1.py`、`python validate_feature_convergence_v1.py`：提取结束后才读取真值评估谱线及收敛。
5. 进一步对级次44、45分别调用 `python forward_stage4_v1.py <order> <256或512> no`，运行 `python doublet_gauss_refinement_v1.py` 与 `python export_stage4_metrics_v1.py`。这些额外节点只用于受影响双线的积分敏感度诊断，并未替换冻结64节点主结果。
6. `python finalize_stage4_v1.py` 生成输入/输出清单和报告。

阶段4沿用几何有效性、PCHIP核插值与最近像元沉积，eta只乘一次，真空波长光子能量、CCD电荷和ADU参数沿用阶段3。局部 transfer 是像元面积重分配，不是0.01nm谱线插值。64与128点的双线窗口FWHM有跳变；256与512点接近，0.001与0.0005nm输出在部分窄线仍有约0.0009nm变化，须审查，不应宣称严格收敛或硬件分辨率。窗口谱线可能耦合，未做去混叠。
