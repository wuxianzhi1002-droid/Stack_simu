任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4c_ONLY。仅当前MAROON-X五纤未切片新结构，非旧M1/三路线/COMSOL。本轮仅在executor/b4c/建立有界的全局CCD平面姿态后处理测试；b2/b3/b3b/b4a/b4b原始与既有代码全部只读。用户已明确继续设计/仿真，父线程已审B4b实际反例，现在增加这一单独有界诊断；并不把原B最多两次结构修正悄然变为无限优化，不允许改上游或增加光学元件。冻结配置 dispatch/stage_B4C_global_CCD_pose_v1.json。

先核实task/cwd/配置哈希；沿用环境work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8；Windows路径用正斜线或省略cwd，不恢复旧任务。仅saved native p/d的参考相机后处理，不启动任何原生追迹、不33、不C、不PSF/实际镜片。

父审结果：B4b红臂实际光线小于2px已确认。单纯CCD轴移或LS小倾斜没认证通过。父独立诊断给出唯一红起点(delta,tx,ty)=(0.29055556169366625mm,-0.0044889806624700615,-0.00024821860012580585)。这是采用一个共同倾斜平面、最小化本批最坏点源几何RMS的初值，绝非每波长调焦。该起点同lambda全hull最小2.25105px，但完整相邻lambda局部并集下界仍1.76337px，尚无native点对<2的反例，不能宣布通过。证据 review/B4c_global_focus_diagnostic_v3.json / B4c_fixed_tilt_local_gap_independent_v1.json。蓝臂原f275固定后焦面局部17节点同级4.38969px/相邻3.48283px，蓝姿态不改。

物理映射必须明确：保持f275镜面位置、轴、clear口径，先用native出口p/d求镜平面Q_lens。既有理想相机射线方向是 Q_f-Q_lens，其中Q_f为共同轴的f275 gnomonic后焦点；将这些同一post-lens直线与一个共同CCD平面精确求交。镜局部正交系中平面为 z=275+delta+tx*x+ty*y。可用局部n=(-tx,-ty,1)归一化，ex=(1,0,tx)归一化、ey=n叉ex建立正交像元坐标；再一次全局roll/平移安排CCD，不能把非正交局部xy直接当15um像元。固定检测面世界中心/法向/像素两轴全保存。所有lambda/order/fiber/control共享每臂同一平面。原本f275平行面映射须回归，死光线不复活、finite lens/CCD不省略；加已知倾斜平面/平行移位的解析几何控。

输入是B4b索引v3的85加fixed_camera_frame的base39，去重109 case-arm，引用不可变original_B3_native_raw/native_B3_raw及hash；禁止使用camera-ready副本冒充原始native，更不得沿用旧f252的unprefixed CCD字段。保存统一输入索引与原始hash，不复制大批native输入。

有界尝试：红只允许delta[.15,.45]mm、tx[-.008,-.001]、ty[-.003,.003]，最多40个试探平面（包含起点），以现有完整case谱迹净空下界为目标。可用明确披露的快速代理选优，最终冻结候选必须用全部已保存科学源及control重新计算，不能删除不利点；若用代理，不能把代理通过当最终通过。不按每case RMS各自对焦；不更改f、源NA/core、M、grism、lens位置/口径、detector大小、阈值。优化history应保存每次参数及目标和是否代理，有限搜索不代表全局最优。

先实现控+初点，保存小JSON checkpoint；随后执行最多40次有界搜索，选一个共同红平面。所有case在最后这一姿态重算finite镜面/CCD、源每纤全分母账目、分离5/9/17层局部相邻lambda并集（含同级纤对、已有相邻级对、非相邻别名），并对<2的保守界做实际点对距离/IDs诊断。保持科学源和几何控制采样分开、零权边界不得当功率混叠数值。最终逐ray映射可压缩NPZ保存全部23445行，避免重复旧输入。工作F沿用单source点科学/控制分组各自完整瞳测量，不能以全field union D或忽略芯边判F。最后光段检查声明实体；CCD拟合只能每臂一次global roll/平移按本批全集选择，不能逐case。

交付简短：B4C_READY/NEEDS_REPAIR/UNRESOLVED，唯一冻结pose/坐标JSON、试探history、109输入与最终映射hash、5/9/17门槛表、最坏case、实际代码和独立REPRODUCE。结果是参考相机模型的有限几何诊断，非实际镜片/波动PSF/绝对效率或0.04nm科学通过。任何不满足或上界耗尽均记录停止，不自行新增lambda、不C、不扩展参数。最终回复首行写taskID/B4c。文案不要反复长格式化，最小可审交付即可。

追加父审必要修复：review/B4b_camera109_independent_audit_v1.json 已独立核对109例，native/mapped hash、source身份、finite lens/CCD、世界/uv位置、body、F2全部正确（蓝最坏2.10551/红2.06393，每纤CCD权重均.4）。但是B4b最终mapped保存的camera_post_direction被制作脚本填成全NaN，且camera_post_valid却true，故B4b完整数据接口审查不通过；不能读取该字段延长传播。B4c必须从不可变B3 native p/d重新计算 Q_lens、Q_f、post_dir=unit(Q_f-Q_lens)，有效行非NaN、unit范数与射线交点关系控制必须通过。B4b反例的CCD位置/ID已独立复核有效，NaN方向字段不改变间距结论，但旧文件均保留，不覆盖修修补补。所有本次实际执行的代码必须保存本地可运行文件，不再只通过临时内联脚本生成权威结果。最终版本与每次尝试都保留。
