# 几何参考线宽：定义及审查边界

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01。用于固定理想参考相机的单色诊断，不是科学输入盲提取，也不是波动PSF。

1. 标定使用每臂/级次17个已知波长、五纤的芯面中心与角向中心控制光线。将CCD正交像元坐标对波长作PCHIP；局部谱方向为w=d(uv)/dλ，空间方向h由邻纤chief位置差求得。求梯度r满足r·w=1、r·h=0，定义单色光线的局部标定偏移δλ=r·(uv−uv_chief)。不使用科学光线的真实源芯面位置来“扣除”线宽。
2. 科学权重始终以全源为分母；角向入口只接受.4，.6拒绝人口保留在原始数据中；零权control仅验证边界，不进入能量线型。
3. 像元15um正方形沿r投影等价于两个独立均匀分布之和，宽度a=15um|r_u|、b=15um|r_v|。直接密度法卷积及独立CDF有限bin积分分别实现；没有高斯平滑或解卷积。
4. 单个半高连通区报告FWHM；多个半高区保留区数，报告半高外包跨度，不能冒充标准单峰FWHM。局部线坐标可越过200/600边界，不裁剪尾部提高指标。
5. 预检输出步长.00005/.000025nm；这只能检查profile数值积分。chief标定3/5/9/17层级只检查标定导数。两者都不能代替源芯面与角向采样各自至少两次加密。
6. 当前仍是局部线性波长坐标、理想相机、几何光线核。实际非线性二维提取、真实像元分箱相位、波动衍射、效率、容差、寄生级次及仪器全带分辨率未由它证明。

实际代码：review/geometric_reference_profile_v1.py、review/independent_pixel_bin_profile_v1.py、review/run_C2_reference_profile_preflight_v1.py。控制/预检：review/geometric_reference_profile_controls_v3.json、review/C2_red_profile_independent_bin_audit_v1.json、review/C2_red_calibration_gradient_levels_v1.json。执行环境/命令见同目录REPRODUCE.md。
