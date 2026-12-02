任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4b_ONLY。当前M=3.342262706610598新MAROON-X参考方案，不是旧M1/三路线/COMSOL。B4a的39份正确_v2光线数据及173q有限诊断已审查；名义F2失败、粗λ谱带净空未认证，review/B4A_INDEPENDENT_REVIEW_v1.md。此次是失败后的限定修正，不是启动C。

仅在executor/b4b/新目录写代码/数据/检查点/简短复现说明，所有b2/b3/b3b/b4a及原始源只读。当前授权：固定相机f=275mm（只实施这一次小幅焦距修正，先前270仅预算未执行），lens中心/轴/两grism/上游/源参数不变，lens clear半径沿用B4a含5%余量，CCD仍蓝4096×8192/红4096×6144、pixel15um。实际配置dispatch/stage_B4B_f275_local_refinement_v1.json，85个17-node目标中15已有同m同λ，70缺失；原39主分支也保留用于整体固定CCD排布。每臂CCD允许一次全局roll/平移按全部本批主样本选择，冻结后统一重算，不准逐λ/m/fiber对准。

先核实taskID/cwd和已保存文件/检查点。Windows命令cwd用D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu，执行环境work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8。单进程串行导入已验证native模块一次，复用函数，避免每case重启Python。不要inspect API/读旧任务/输出大矩阵或完整manifest。不要重新创建整套native核。

执行顺序：
1. 先对原39个已审grism q=-1 raw用f275的参考camera作纯后处理；使用review/B4a_reference_camera_geometry_v1.py的camera_frame/map_rays，已通过7项世界坐标/finite-aperture控制，或你的独立同等正确实现。CCD nominal中心须重新由lensC+275*axis计算，不能沿用252mm nominal centre。保留全部23445行/有效/损失原因、源ID和权重。比较F2、CCD和光段body，不能预设成功。
2. 原生λ局部加密只限m=[41,42,55,122,123]，按冻结JSON的FSR与实际λ，做嵌套5→9→17节点。各λ沿用完整15360科学源+8085零权control、每纤1/.4/.6，不缩芯/NA。匹配原case同m同λ则引用已有B2/B3 raw+hash，不重跑。新增case才调用已验证native上游与grism函数。每个case完成立即写不可覆盖raw和小checkpoint。保留共享FSR端点两个m，实际native profile新建指定m，不nearest覆写。
   推荐复用executor/b2/run_b2_upstream_pilot_v5.py的run_case(case_id,lambda,m)，返回(summary,raw,json)；设置该导入模块OUT/LOG到本b4b新路径，绝不写回旧b2。继续用executor/b3b/run_b3b_native_frozen_v1.py的run(caseDict,arm,q=-1,label)，返回(raw,json,summary)，注入locate_input到当前新upstream raw，并将RAW/RES/LOG设为本b4b路径；只改变IO接口，不改已审光学函数和源。保存实际包装器及导入模块hash，调用返回值别混淆。每次λ的CaF2 n正确，两个grism面中心仍按固定参考λ确定。
3. 全部新/旧输入组织为明确index：caseID/m/actualλ/arm、B2_raw/sha、B3_raw/sha、source_code_hash、新算/复用状态、camera_raw/sha。源码/参数/实际命令/环境保存本地，失败记录保留。切勿覆写已执行版本；修复另存新v2等。不要将新增记录数、唯一source identity、surface attempts混为一谈。
4. 对5/9/17各嵌套层，原生输出经同一f275固定camera，计算完整源spot hull以及相邻λ段局部凸并集。检查全部本轮同级纤对、m122/123及其他已有相邻对和非相邻采样别名。采用共同色散坐标上下边界或局部并集；不使用整条弯曲谱迹的一次全局凸包下结论。额外报告原生点云最近点对上界及IDs/λ，区别“保守界<2未认证”与“实际原生点对<2已反例”。绝对不能因该判断缩源/删除不利点。
5. 必须逐层保留gap/CCD/单点pupil workingF/源接受和body统计。通过目标：本批main接受科学源和control全通finite lens/CCD，workingF≥2，净空下界≥2px；10px软目标如实报告；9→17的最坏净空变化≤0.2px。若17层仍因曲率粗界无法认证但实际点对未见<2，最多只对受影响的这些阶次加到33；不能扩展全带C。若查到实际原生点对<2并确认同一固定CCD/身份有效，可保留反例停止；若33仍不收敛或F2/CCD失败，报告失败/未认证，不放宽标准、再调光路或改源。

本阶段不增加寄生q/m扫描（当前173q只有原pilot，FSR外echelle m±1尚未全面诊断），不做真实camera镜片设计、波动PSF、密集λ-power或C。先分清λ采样伪重叠与原生几何问题，再由父决定下一步。不要因f275预算可容纳而自动宣称五路完整光谱达标。

交付尽量简短：B4B_READY或B4B_NEEDS_REPAIR、一个明确索引与数据hash、实际包装代码+复现命令/检查点、每层门槛表、一张必要图即可停止。最终繁杂文字/全局归档由父线程整理，勿用长turn反复写失败的格式脚本。若执行超出本turn预算，先保存已完成case索引并停止于明确checkpoint，不切换旧任务。最终回复首行必须为TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4b。
