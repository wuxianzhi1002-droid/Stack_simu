任务TASK_OPTILAND_MAROONX_UNSLICED_20261116_01 / B4a_ONLY，当前M=3.342262706610598新方案，严禁恢复旧M1等任务。只有父线程完成B3b审查并实际发送此提示后才启动。本轮只用已审native grism输出建立一个明确理想参考相机/固定CCD，诊断当前候选F数和排布，不启动C/密集光谱/波动PSF/校正镜片设计。

输入B3b完整case-arm-q索引及已审39主分支、173传播分支raw；不重复native上游或grism。全部完整输入身份/权重/死光线保留，未知分色器和grating效率不取1作为实际功率。理想相机公式是明确的几何参考，不能冒称优化真实多透镜相机。新代码/结果只放executor/b4a/，保留旧原始数据。

固定参考相机：每臂以原固定grism参考lambda（蓝276/红474nm）、轴向入射到两面并经q=-1的解析出射主方向确定一个cam_axis；固定roll初值将臂u投影到法平面。cam_center=该臂固定exit_center+150mm*cam_axis，lens为该中心法向cam_axis的固定平面。初始fcam=252.58660602613182mm。每个native出射ray必须正向相交lens平面，保留真实p/d；不能重置成准直束。使用统一理想映射x=f*(d·cam_x)/(d·cam_axis), y=f*(d·cam_y)/(d·cam_axis)，所有lambda/m/core/NA使用相同模型。CCD为lens中心前方f的固定平面，可每臂仅一次全局roll/平移，所有lambda/order共享；将公式/假设/坐标转换保存，不能逐谱线对齐、减像差或用科学真值修复图像。

首先执行名义fcam和原seed CCD蓝4096×8192/red4096×6144、15um pixel的参考结果。相机lens通光口径按主分支全部场点在lens平面足迹的固定中心最小圆包络，再加明确5%几何余量选定，报告需要的直径；不剪角度/芯径或每波长另移相机。

F数诊断：按每个lambda/m/fiber/固定core点分别求其完整接受NA束在固定lens面上的二维pupil footprint，报告两主轴与最宽Feret直径，实际working F最小值=f/该单点束最宽直径；NA边缘control用于极值，区分科学32core×48角采样与几何33core×49角控制。不能把不同core、fiber、lambda的联合field footprint当成单点pupil，也不能只用90.21mm输入束径。另报告全场联合lens口径及f/Dclear，明确这与单点workingF含义不同。F>=2按全pilot最坏单点束判定，源/角收敛仍留C。

主分支每fiber从完整分母1→入口.4→lens→CCD的几何账目，以及所有control存活、全CCD范围、每臂最优一次固定roll/平移（可按全部主分支包络联合选择，必须固定后重算）。图中显示5fiber不同色，不把中心线分开当完整包络分开。pilot同级光纤/相邻级次完整采样包络净空和非相邻别名：清楚标注实际测试的m/FSR范围和相邻对，仅少数pair时不能称全带87对/全部order都已验证。初始准Littrow新模型的order数须实际重算，不套旧88级。

将173分支传播到同一固定lens/CCD，检查非q=-1能否进入有效CCD和与目标样本包络潜在相交；逐分支列几何可达性、损失/背侧/反向原因。q分支之间不求和当实际能量，效率unknown，存在潜在混叠即如实记录。检查lens前和理想成像后的固定CCD光段与已有两个玻璃和上游背板，保存实际空间路径；不能仅二维图中看起来分开就说无遮挡。

本B4a先诊断，不擅自调上游参数。若nominal workingF<2，给出需要f_min=2*最大单点pupil直径以及固定f变化后CCD跨度的纯参考预算，并与允许CCD轴4096/6144/8192、pixel13.5/15um比较；列提案不称已验证，不在本轮自动换fcam/镜片/增臂。若净空为负或字段重叠，保留真实失败。父线程决定最多一次固定相机/焦面修正及是否扩展C。

交付B4A_READY或B4A_NEEDS_REPAIR、固定相机/CCD JSON、所有case/q的ray-ID坐标/有效/原因表或NPZ、CCD图/空间布局、F数/尺寸/像面/净空/寄生级次表、actual代码/环境/命令/hash/REPRO/检查点后停止。验证结论限于本pilot和理想相机几何；不声明实际仪器0.04nm或真实PSF合格。


补充执行约束：不再inspect已验证Optiland API，本阶段参考相机为纯后处理，不需要新native交互。只打印紧凑状态/统计，禁止把完整数组、checkpoint和数百项manifest灌入上下文。用正斜杠cwd D:/激光干涉仪/simulation/Lumerical_simulation/STACK_simu；每次恢复先检查本任务ID，不读旧M1。

固定core分组务必区分科学与control：B2科学core_id=0..31与control core_id=-1..31并非同一组物理位置，不能仅按core_id合并。按(is_geometry_control, core_id)或B2原始源真坐标+fiber识别同一源点，独立计算其角向束。NA边界控制33×49单独报告，与32×48科学角求积分别比较。

净空不能用整条弯曲谱迹的一次全局凸包作唯一判据（会填充非物理空白）。采用局部波长段包络并集/共同色散坐标的上下边界，计算实际测试范围内图像边缘间隔；若保守凸包出现重叠，须区别“保守界未能认证”与“已采样光斑实际相交”。λ采样3点附近FSR和少数anchor仅pilot，不是已收敛连续光谱。所有全局roll/平移/样本遮罩清楚保存，不能用逐级修正消除重叠。
