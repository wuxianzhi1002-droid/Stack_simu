# 阶段2B父线程独立焦面诊断

仓库根目录设置OPENBLAS_NUM_THREADS=4，使用work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8运行本目录fit_common_focus_plane_v1.py。读取阶段2A只读single60六原始文件和effective_config_v2，hash记录输出；每纤仅选一个真实core点/24瞳内点，不称零尺寸中央源或全芯模型。lambda偶数索引拟合，奇数索引留出。优化共用平面法向位移及两个倾斜角，不改变OAP/光路；输出JSON和npz。确定性无随机数，NumPy/SciPy环境。已运行成功，局部拟合及独立波长留出结果已输出；自由空间交面后需原生重建验证才能成为新实体CCD方案。

独立实体OAP家族示例：同一环境运行screen_native_camera_family_v1.py，已实际95040条新原生，3组x88级x3波长x5纤中心x24瞳。只建源/光栅/棱镜/OAP，之后是诊断自由空间平面，未加入真实CCD；无遮挡/分离通过声明。build由上一阶段只读构建器剪出并参数化真实offset aperture；各f/offset/dist实际参数与raw哈希保存native_camera_family_screen_v1.json。点源非完整200um圆芯，24瞳点未收敛。所有点组24点均在OAP后仍有效，绝对RMS和归一焦距/纤间距需一起比较，不能因长焦放大就宣布光学改善或因RMS增长就排除长焦。

补充原生例：screen_native_camera_family_v2.py已运行两组(450mm/45mm/180mm及600mm/60mm/180mm)，各31680条；与v1控制同一88级取样比较，最差点RMS25.37/26.16um，对照32.08um；均为诊断面而非实体CCD。总父相机家族原生158400条。
加权调焦权衡：fit_focus_merit_tradeoff_v1.py复用6480旧原生出镜点、无新追迹；固定相机只调平面，训练只用偶数lambda索引，主方向残差权重.3/.1；留出纵向最大宽可降至29.2/26.6um，同时横向最大宽升至118.1/128.2um。没有用此优化宣称分辨率/五谱通过。

回程约束筛查：screen_camera_family_paths.py只读原生至OAP状态，追加拟议矩形面解析交点，检测所有有限棱镜/CCD非预期相交。短距180mm长焦5例有4.7%–23.3%离散点返回棱镜，非连续功率损失；原单镜控制矩形无事件。screen_native_camera_family_v3.py新增450/45/350及600/60/350两例，随后paths_v2仍发现回棱镜；screen_native_camera_family_v4.py再试450/50/350及450/55/350，随后screen_camera_family_paths_v3.py无这些24瞳已采样事件。累计9例共285120新原生；最后两例为候选，未新增实物CCD原生面、未验全芯/guard收敛。off50最差RMS24.708um，建议2048x3136物理面27.648x42.336mm，仅点源包络规划。全部旧例保留，参数非全空间优化。

## 完整圆芯与新姿态独立审计（已实际执行）

同一项目根目录、Python3.12.4 Optiland0.6.2发行版/模块0.6.1，NumPy1.26.4，SciPy1.13.1，OPENBLAS_NUM_THREADS=4；无随机数。
- check_full_core_camera_local.py：未转动450/50/350真实矩形CCD，两中心距、三波长，共376320原生；96core+16边界×96pupil+16边界×五纤。guard条件权重0；内点总权重1。
- audit_full_core_camera_physics.py：读上述六原始文件，复算反射和弧矢，再构建4条原碰撞光线。
- check_tilted_camera_full_core_independent_v1.py：读取executor/actual_config_oap_tilt_m1_v2.json，在−1°候选上独立构建真实CCD；p.8，五单色条件，共313600新原生，原始文件tilt_core_check_*及JSON，未调用科学输入谱真值。
- audit_selected_tilted_camera_v1.py：读取执行端全带上游原生缓存、3个原生完整芯文件、本线程5个完整芯文件；以实际CCD尺寸重新检查所有线段并复算弧矢、反射及分箱；另构建2条源/瞳相同的原见证，输出selected_tilted_camera_independent_audit_v1.json。新原生仅2，不把缓存交面算新追迹。
- plot_camera_direction_review_v1.py：保存camera_direction_review_v1.png，已目视查看。点RMS只比较完全相同网格；右图坐标各属于各自设计CCD，不表示共同世界坐标。

运行示例：`& work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 work/01_simulation_models/optiland_five_fiber_camera_focus_20261109_v1/review/audit_selected_tilted_camera_v1.py`。输入路径在脚本、输出JSON和最终清单记录。脚本顺序按以上依赖，原生结果已有时不必重跑。新姿态guard失光、全带83条原生损失以及条件NA通量预算均保留。没有全带完整芯/PSF/分辨率通过声明。

原生模型重开：reopen_native_snapshot_independent_v1.py尝试未完全成功，错误日志保留；v2保存只在内存中处理项目自定义光栅描述字段与CaF₂逆序列化的兼容加载方法。运行v2后6面模型成功重新打开，增加1条独立原生见证，与既有像元和坐标相符。原JSON未经覆盖，模型SHA和残差见snapshot_reopen_independent_v2.json。父线程本轮原生累计975047。

归档：finish_review_archive_v1.py只读取并散列本线程文件与已消费的执行端证据，核对v2/v3实际相机和CCD几何一致；输出final_manifest_v1.json及final_manifest_verification_v1.json。运行不触发光线追迹。最终清单不涵盖未来才生成的执行端文档。
