# 阶段4局部提取补充复现

先遵循 `REPRODUCE_STAGE4_v1.md`，保证初版科学CCD、COMSOL与Optiland各自的标定、独立平场和逐窗口面积transfer已存在。本补充不重绘CCD、不修改物理；使用既有Python/NumPy/SciPy环境，最多4个CPU线程，无随机数。请在新目录复现，保留原结果。

1. `python run_stage4_refinement_v1.py`：两种求解器各17个窗口，从原CCD通过面积算法重建0.00025和0.000125nm transfer、独立平场响应和谱。每个JSON保存真实step，stepmicro单位为百万分之一nm。
2. `python analyze_fine_refinement_v1.py`：逐线逐方法报告相邻两档面积、线心与FWHM变化；诊断容差为FWHM变化不超过max(0.0001nm, 细档FWHM的1%)、线心变化不超过0.0001nm且面积变化不超过真值线功率0.1%。该准则是本次数值比较规则，非严格误差界。
3. `python run_stage4_adaptive_v1.py`：对初始未满足容差的窗口4、6、10、14及两种方法，进一步直接计算0.0000625和0.00003125nm。stepnano标签单位为十亿分之一nm，可精确表示步长；`python analyze_fine_adaptive_v1.py` 逐线比较。
4. `python doublet_gauss_peak_valley_v2.py` 比较64/128/256/512点谱线积分下两组双线峰谷，`python export_fine_final_v1.py` 输出各线最终级次的双方法比较及细网格双线峰谷。5%峰值突显度阈值仅作此诊断。
5. `python finalize_stage4_refinement_v1.py` 输出补充报告和新manifest；初版文件与初版manifest均保留。

0.04nm双线组合窗口不是孤立线线扩散函数；临近谱线尾部可能耦合。有限加密中相邻变化满足诊断容差不等于严格误差上界。几何光学模拟与硬件测量、衍射效率和全带0.04nm分辨率有明确区别；阶段5未启动。
