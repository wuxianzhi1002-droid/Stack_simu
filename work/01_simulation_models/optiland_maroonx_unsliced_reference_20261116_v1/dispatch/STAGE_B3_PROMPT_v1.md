任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01，B3_ONLY：固定双臂几何分路及原生grism pilot。B2已由父线程独立通过有限采样上游子项，整阶段B尚未通过。仅本提示实际派发后启动，在executor/b3/新目录保存，原文件只读。本轮不接相机/CCD，不启动C/密集光谱或旧任务。

输入：executor/b2/case_list_v1.json 的33个case及results/*nm_v5.npz，23445记录/例，保留所有源身份/权重/拒绝源。直接从有效relay出口p/d继续，不重跑已审上游，不重设方向/准直。父独立审查review/B2_all33_native_body_pupil_audit_v1.json、B2_case_catalog_audit_v1.json；B1仅单λ组件对照，不代表全带grism通过。

固定候选几何以dispatch/stage_B3_fixed_routing_candidate_v1.json为准。使用一个共同参考位置J=[-299.6278642355341,-615.3191117827662,1082.5140258262793]mm（pilot质心方差最小参考，非严格白瞳证明）。理想薄分色平面在J，normal=(X-A)/sqrt2，A=(0,-1,0)，矩形500×300mm。蓝臂由Optiland原生平面镜反射到全局+X，红臂由原生air-air平面通过沿原方向；不作逐光线方向旋转替代反射。分色器是明确的理想参考模块，无实际镀膜/基底，透反效率unknown。科学路由蓝lambda<350、红lambda>=350；348-352重叠区可以在两臂作独立几何检查，不能将两个分支都算成100%实际功率。

每臂grism入口中心J+600mm*该臂轴。蓝臂框架为全局Rz(90deg)作用在原A,U=X,V=Z，红臂不转。入口normal=cos30*A-sin30*V，出口normal=cos30*A+sin30*V。face矩形360×360mm，框架[u,cross(normal,u),normal]。出口中心只按该臂参考lambda（蓝276、红474nm）的轴向入射在入口折射后前进350mm确定一次，所有科学lambda/order/core完全固定；不要在每个case重算中心。蓝g2000/red1000 mm^-1，q=-1，exit phase angle=-pi/2。材料复用冻结Corning CaF2四项系数，在每个lambda计算真实n，再给native介质；同一Optic前后介质必须正确。全部折射/相位使用Optiland原生，解析仅作审计。

先source/ID接口校验，不再改源。先每臂一个参考pilot（复用最接近的现有case，无须新增上游），通过后运行33例对应臂；重叠区两臂均保留几何诊断。记录从relay、splitter、grism入口到出口的p/d/valid/first-loss，control权重0但native.i>0；不复活TIR/evanescent、不丢坏记录。全分母各纤1，入口理想stop .4/.6，routing和grism几何损失另列，不宣称绝对效率40%。

组件退化对照：q=0两面Snell；每臂至少一个参考case枚举该case在所有有效入射ray上的传播整数q并包含0，对各q新建native profile（缓存K不能只改order），保留传播/evanescent判据和native方向、ID与几何可达性。这里是潜在寄生级次几何风险，不把每q效率1当真实功率，不因未知效率而认定无串扰。后续CCD别名留B4。

实体检查：固定两个360mm cap的8个角点构成凸玻璃体，先检查两cap各自全部角点位于对面正确半空间，再保存ConvexHull平面、全局vertices/面坐标。若cap失效保留失败，不用画相交棱镜。记录逐段第一交面/side hit/两臂间错误提前命中；上游沿用B2的30mm背板有限实体，分色器理想薄面不套30mm不透明背板。不能以顺序trace all-valid冒称全局无遮挡。

输出：实际代码/参数/环境/命令、固定分色器和两grism实体JSON、逐光线raw、每例各纤几何接受/损失、q对照/传播表、光束足迹与尺寸表、实际布局图、hash清单、REPRODUCE、TASK_STATE、B3_READY或B3_NEEDS_REPAIR后停止。若当前固定候选失败，只定位首个真实失败和原始证据，本轮不自行多轮改变光路、不放宽带宽/芯径/NA/2px/F2。完成后父线程审查，再决定相机/固定CCD的B4；禁止直接宣布整系统通过。
