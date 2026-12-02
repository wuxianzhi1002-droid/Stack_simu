新任务 TASK_OPTILAND_MAROONX_UNSLICED_20261116_01，阶段A，仅做一阶匹配/结构预算，交付后停止等本协调线程审查，不启动阶段B/C。用户已明确要求实施该计划并沿用本线程作为执行者。这不是旧三路线或旧M1续作；不得恢复它们的待办。请先读根AGENTS.md和新任务dispatch/frozen_contract_v1.json。

新任务根 work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/；你只写executor/以及wiki/01_Projects/Optiland_MAROONX_Unsliced_Reference_20261116/executor/。dispatch/与review/由协调线程写。旧三路线/旧COMSOL/旧Optiland原始文件只读。实际使用的代码/环境/参数/依赖/执行日志/源哈希/REPRODUCE都保存在新executor。用户允许本机低风险参数运算，单worker，不启动远程或无关任务。

冻结选择：5根独立200um圆芯/OD400um/NA.22，完整均匀圆芯、全NA均匀辐亮度分母；每纤每级只一条迹线，不做瞳/像切分，不假装换50x150um矩形纤可无损承接。200-600nm同时接收，入口每纤几何接受>=40%，全像边缘净空>=2px硬门槛/争取10px，最终Delta_lambda<=.04nm但阶段A只是理想几何必要预算。用户放开元件尺寸；可以比较1-3同时相机臂、重选探测器；允许快至f/2。不是默认f/4、不是150mm上限！

本任务结构：完整五圆芯线阵及其伪狭缝像→理想远心F数匹配→真实主准直镜→echelle→返回主准直镜→中间像面与瞳中继→交叉色散/必要分路→理想参考相机/固定CCD。阶段A不需完整原生镜头；必须把理想relay/camera与以后原生reflective/cross-disperser分开，不虚报全链Optiland原生或PSF。MAROON-X论文路径与SHA在dispatch/source_manifest_v1.json；重点第4-6/9-10/13页；只借鉴匹配方法，不复制其三分瞳和100um输入条件。

扫描按contract：物理pitch .45/.6/.8/1.2mm；blaze46/63.4/76deg；density31.6/54.49/79/120/200 lines/mm；spectrograph F5/8/10/12；pupil compression1/2/3；reference cameraF2/2.8/4/5.6/8；CCD Nx,Ny各4096/6144/8192，pixel13.5/15um；对1/2/3臂优化波段分界及重叠。交叉色散比较CaF2棱镜与透射grism几何，不把几何衍射称VPH效率。允许依据扫描结果在入选区间局部细化；记录有限范围/种子/算法，不宣称全局最优。

A交付必须真实计算并可独立复算：
1) 源→伪狭缝的倍率、尺寸、NA/F#、完整角向权重/接受率关系，以及每纤源身份。使用sin角/NA定义和F#约定一致，写清近轴近似及偏差。F#变慢伴随像放大，不能同时免费缩像与缩角。旧f75接受瞳源不等于完整新源，不复用其接受权重。
2) 由未切分全芯在600nm的.04nm必要预算反推准直焦距/束径/投影光栅足迹；明确圆芯几何FWHM、full support与衍射极限不同。不能用3.5px冒充空间像高。
3) 每候选按自身光栅方程重算全部级次/FSR；全带同时探测，各臂需要包含完整五纤高度+同级/跨级>=2px净空；计算真实像高/倍率/变形，不能只检查每纤的同波长中心点。2/3臂切点优化且有重叠，不能遗漏最难波段。
4) 阶段A参考谱图必须有具体交叉色散参数及波长→CCD参考坐标（或明确标为尚待B验证而不能冒称A全部可行）；不得把每级手工平移、理想warp或独立变焦/重定位当物理色散器。凡尚无物理cross-disperser方案而只是条带装箱，应分列packable_upper_bound，而非候选PASS。普通线性光栅的全部可传播寄生级次、分拣难题要说明；阶段A无真实效率时不假定100%。
5) 输出机器可读完整扫描表（CSV/JSON/npz均可）、每臂数最多3个入选candidate JSON、含单位/定义的报告、伪狭缝/瞳像关系图、尺寸及探测器面积/接受率/参考线宽/净空表。候选排名：必要硬门槛→少臂→同臂内优先达到10px→总CCD面积→最大元件尺寸。没有全门槛候选时保留负结果和具体缺口，不无限调参。
6) 新TASK_STATE记录当前阶段、实际执行/失败/待办、参数来源、验证级别；源manifest/执行日志/实际脚本/复现说明齐全。给本线程A_READY报告及清单路径后停止。只阶段A，不要因旧goal或别的消息切回M1/原三路线。不写review或dispatch。
