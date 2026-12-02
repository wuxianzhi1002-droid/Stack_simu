> 冻结归档（2026-11-18，用户明确要求）：本轮方法与当前候选已逻辑冻结；不再自动派发、补算或优化。数值阶段已结束但全带≤0.04nm目标未达标，不能标记为合格仪器。当前入口为[FROZEN_METHOD_REPORT_20261118.md](FROZEN_METHOD_REPORT_20261118.md)和[index.md](index.md)。work原始数据、处方、代码及封存报告保持不变；以下active/pending/下一步均为阶段历史，不构成执行授权。

> 最新状态（2026-11-17）：本轮有限数值审查已结束。C1b全17有限几何通过；红591.89局部源/角连续两轮收敛通过，但参考线宽0.0501–0.0530nm>.04nm，本冻结候选未达标。真实仪器未资格化；未启动新的镜片/结构优化。权威总报告：review/CURRENT_REFERENCE_REVIEW_20261117_v1.md（work任务根）。以下保留阶段历史。

# 新任务状态

任务：TASK_OPTILAND_MAROONX_UNSLICED_20261116_01
日期：2026-11-16

## 目标和固定边界
五纤200um全圆芯/NA.22、不切分、每纤单迹线；200-600nm；每纤入口接受>=40%；净空2px硬门槛/10px目标；最终线宽.04nm；本轮真实反射光路+理想参考中继/相机，不能资格化实际仪器。放开元件尺寸，1-3臂，允许f/2参考相机。

## 当前阶段
阶段A准备派发。无计算结果；不是旧三路线恢复。唯一执行线程01a1a760-57c7-7fd3-9af7-a5c64904f62b，最新旧turn completed且notLoaded，未发现该线程活跃新任务。阶段A独立审查通过才派发B。

## 目录与下一步
新work根的executor为执行者写，dispatch/review为协调者写。合同：dispatch/frozen_contract_v1.json；实际派发全文：dispatch/STAGE_A_PROMPT_v1.md。源哈希：dispatch/source_manifest_v1.json。执行A后读取代码和结果，独立复算，再决定B。原始历史模型只读。

阶段A实际已发送成功，当前turn 01a1e4e4-5f21-72b2-bd6c-a4c89b9ca33e、active/inProgress，cursor :546。协调独立source_invariant_screen_v1.py已运行，输出理想正弦不变量及近轴预算，不代表原生通过。

阶段A初版静态审查需修正：焦距/F数单位、relay放大在线宽与CCD中的遗漏、科学FSR与寄生级次混淆、400nm局部色散不能替代全带、388800行去重缓存。执行者已确认保留v1并做v2/smoke；不能进入阶段B。证据review/stage_A_static_review_attempt_v1.json。

## 当前恢复快照（覆盖前述扫描状态）
仍在阶段A，未授权执行者进入B/C。Optiland执行turn 01a1e4e4-5f21-72b2-bd6c-a4c89b9ca33e仍active；新任务必须与旧M1/三路线隔离。v1/v2及初次v3存在公式/单位/主色散压瞳错误，不能使用其标量结果判通过，已要求执行者停止错误v3并保留记录。

协调独立核算已实际完成：
- review/independent_scalar_scan_v1.py先--smoke通过（76deg/F12准直焦距1082.514mm；F10为902.438909mm），全388800网格12.5秒，41944行仅通过必要的源/主色散/条带预算。CSV.gz+JSON均已保存，绝非cross色散或原生PASS。
- review/prism_grism_reference_controls_v1.py：407个标量Snell/表面相位/全部传播q控通过；Corning原厂2014资料已在线核对。
- review/angular_reference_kernel_v1/v2.py：固定实体方向的非原生3D角度参考，全圆芯边界，无逐级位移；v2用共同x切面代替整迹线凸包。示例同级正净空不代表相邻级通过。
- review/axis_seed_search_v1.py：局部口径/fcol比例1..8及每臂固定棱镜/grism参数筛查44560次，274个仅中心列必要种子，不能作为完整谱图或原生候选通过。
- review/audit_seed_pupil_jacobian_v1.py：根据角度2x2 Jacobian逆转置检查下游瞳尺度，避免名义F2实际某轴F0.x；补正相机F后101个种子仅中心列Y预算可行。原生瞳追迹仍待B。
- review/check_seed_full_span_v1.py：对上述101个做全FSR源边界跨度检查，结果见seed_full_span_v1.json；后续还须共同x完整净空和采样收敛。

源/角度NA全分母、每纤一迹线、尺寸放开、1-3臂、允许快至真实参考F2均未变。当前没有已审查通过的完整新结构，无原生新追迹，无仪器分辨率资格化。执行者负责消化实际候选/图表/报告；协调继续独立筛查和审查，不凭中间种子推进B。

2026-11-17阶段A独立复核：seed40参考共同x最坏相邻4.79324像元，二维分段保守检查4.78499像元；参考2px可进入原生试验，10px未全面达到。详见review/STAGE_A_REFERENCE_REVIEW_v1.md及manifest。阶段B提示已保存，尚未派发。

## 阶段B已正式派发（2026-11-17）
阶段A由协调实际读取并独立核算后的有限参考就绪审查已落盘：review/STAGE_A_REFERENCE_REVIEW_v1.md。执行者A文案归档仍在收尾，但物理参考参数/计算/哈希齐备，不再因重复文案等待；主候选冻结dispatch/stage_B_frozen_candidate_v1.json。已向同一线程发送读取dispatch/STAGE_B_PROMPT_v1.md并执行B的明确指令，B_READY后必须停止待审。仅B获授权，尚无新原生结果，C/D未启动。

## B阶段审查中：尚未启动C/D
协调独立实际完成native组件36控、上游45ray往返、后级45ray、单λ完整源15360记录（.4接受7680/.6拒绝7680）原生主镜/echelle/返回/fold/relay/grism探针，全部接受光线在该单λ各面有效正t。这些只在review中，不冒充执行者完整B/全带/全局实体/实际CCD/F数或效率通过；脚本和NPZ/JSON已保存，命令在review/REPRODUCE.md。
执行者已写stageB_native_pilot_v1/v2/v3及参数侧车，先后发现源NA/annulus/phase缓存/固定fold/relay坐标/参数键及缺参问题；v1/v2静态审查JSON、v3实际world-direction源审计JSON均在review。v3拒绝角超NA .22且input-angle metadata误命名，已明确派回修正；空v4由Python newline非法参数造成，不能当物理失败。执行者仍active在实现修正；无B_READY、无科学新结构失败判定，C/D未运行。下一步读取新的实际源码和源审计，单λ逐面原始数据审查后再pilot。实际white-pupil不能仅命名2f平面；须原生多λ/场/瞳验证。

## 执行偏离及恢复（2026-11-17）
上游实际单λ原始NPZ已由协调audit_executor_upstream_raw_v1.py核对通过表面/反射/相位/正t/权重子集，见stage_B_upstream_raw_audit_first_v1.json；v4源物理分布已正确，旧metadata input角字段实际存output角须erratum。仍无整体B通过。
执行者长turn 01a1e4e4-5f21-72b2-bd6c-a4c89b9ca33e在上下文压缩后误回旧M1任务并completed，最终回复不是本新任务结果；不采纳其旧M1交付，也不恢复旧任务。已再次明确派发STAGE_B1_RECOVERY_PROMPT_v1.md，只接已有原生上游单λ到两面固定grism、交付停止。不重复上游，不做C/D。后续将B细分短阶段以避免再次上下文带偏。旧M1新增归档是执行线程偏离操作，不是本线程授权的新任务范围，不把旧374文件清单当新任务证据。
Fold背板条件审查发现半高15/厚10及更厚时源段可能被挡，结果在review/fold_backing_conditional_v1.json；这仅为声明背板假设前的条件风险，整体B实体审查需处理，不混入单λ元件接通结论。

B1 actual native grism单λ子集独立审查通过，证据review/B1_NATIVE_REVIEW_v1.md/JSON；执行者需收尾B1并停止，再派短B2全带上游/边界/pupil/实体试验。整体B和C/D仍未通过或运行。

## B1交付正式核验完成，B2已派发
B1执行turn 01a1e54e-bd77-7271-ba94-63ca0474c1ec已completed且最终回复属于本新任务。已实际读取B1_READY/REPRODUCE_B1/manifest_B1_v1及执行代码；17个artifact哈希全通过，环境Python3.12.4/NumPy1.26.4/SciPy1.13.1/Optiland0.6.2实际核实。原始数据已独立解析逐ray对照通过单λgrism子集；总体B/仪器未通过。
已发STAGE_B2_PROMPT_v2.md到同一线程，要求只多λ/级次、芯缘/角缘上游pilot并交付停止。明确固定fold尺寸一次修正400×30→360×20mm，保留30mm opaque背板；独立red-edge新case发现旧冗余实体会阻挡post-relay，缩到360×20在两有限case中保留全部目标样本并消除该段碰撞，须B2完整边界继续核实。包含m41/42同波长两侧关键FSR边界，不能漏掉。C/D仍未启动。

## 2026-11-17 quota recovery / B2
Read actual Optiland turn: B2 turn 01a1e561 failed on usage limit. Existing v2 pilot files retained; boundary sampler independently rejected (missing M, missing center controls). Sent bounded B2-only recovery; active turn 01a1e758-a3ab-7411-9ec0-63e30f4d4dfc. No B1 repeat, no C authorization. Independent raw surface/body/joint-pupil audit saved, syntax checked; execution pending corrected producer records.

## 2026-11-17 B2审查通过
33例_v5原始记录独立native/body/catalog检查通过，254文件manifest v2哈希核对通过。OAP背侧定义用geometry v2勘误。B2有限上游通过，整体B未通过；下一步B3固定双臂分路与native grism，不启动C。详见work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/review/B2_INDEPENDENT_REVIEW_v1.md。

## 2026-11-17 B3执行中
B2独立审查后已派发dispatch/STAGE_B3_PROMPT_v1.md与stage_B3_fixed_routing_candidate_v1.json。executor仅继续B2已审relay出口，经固定理想薄分色面和native双臂grism；不接相机/CCD/C。执行turn01a1e768初始误读历史M1，父线程及时纠正；该旧任务不属于当前输入或证据。独立解析预检39个case-arm通过，仅解析，不代替native执行与全局审查。

## 2026-11-17 B3a通过 / B3b派发
B3a正式4例及额外探索4例的native p/d、源身份、Snell/phase及声明实体独立检查通过，27项manifest hash通过。review/B3A_INDEPENDENT_REVIEW_v1.md已保存。B3a turn01a1e768完成后发送dispatch/STAGE_B3B_PROMPT_v1.md：固定39个case-arm主分支及传播q诊断，复用已审8例，其他增量执行。无相机/CCD/C授权；整体B仍未通过。

## 2026-11-17 B3b独立审查通过
39主分支/173唯一q组合全部完成并通过原始数据独立审查，528项manifest hash通过。REPRO误写Optiland0.6.1，以实际0.6.2为准，已在审查文档勘误。B4a固定理想参考camera/CCD可启动；C及整体B未通过。B4a实际派发使用dispatch/STAGE_B4A_PROMPT_v2.md及stage_B4A_nominal_camera_v1.json，无新上游native追迹。

## 2026-11-17 B4a审查中
父独立camera screen：nominal f252.5866的最差workingF蓝1.93390/红1.89571，F2未达标，CCD范围预算可容纳。f_min蓝261.22/红266.48mm；270-275mm为纯预算候选，尚未执行固定修正。独立局部凸并集净空下界蓝相邻m122/123约1.0576px；红m41纤4/5粗λ并集未认证，但同λ单spot gap约3.21/6.03/7.11px，不能将粗并集0直接称真实谱重叠。producer v1的CCD世界旋转/平移混用和未施加finite lens已退回v2修正。不得启动C或自行改变上游结构；先区分代码问题、λ粗采样保守界、实际像差。

## 2026-11-17 B4a结束 / B4b限定修正派发
B4a执行turn01a1e795已按父要求停止，39_v2 raw在停止后hash复核均未变。父review/B4A_INDEPENDENT_REVIEW_v1.md及B4a_review_evidence_manifest_v1.json为本阶段权威审查/来源；执行侧格式脚本失败不当作整次成功。名义F2不通过，粗λ净空未认证，C不启动。已派发dispatch/STAGE_B4B_PROMPT_v1.md与stage_B4B_f275_local_refinement_v1.json：固定f275一次小幅修正，m41/42/55/122/123嵌套5/9/17，85目标15旧70新，必要时仅受影响阶次到33，所有源/上游/交叉色散固定。先证伪粗采样伪重叠，不新增ghost q/m扫描或优化镜片。


## 2026-11-17 B4b独立审查结束
85目标native通过；109case-arm相机位置/口径/CCD/F2/body通过，但post_direction占位NaN导致完整接口失败；红端实际有效边界点对<2px，B4b NEEDS_REPAIR，C/D不启动。详见review/B4B_INDEPENDENT_REVIEW_v1.md。用户继续请求下准备独立B4c共同CCD姿态有界后处理（最多40次、无native新增），初值虽同lambda>2px，跨lambda局部下界仍1.76337px，不是通过。

B4c已实际派发：turn01a1e87d-80da-7012-8abf-8e3347920f53，config/prompt在dispatch，registry_v8。保持2px完整源包络要求，包括零权几何控制边界，不需要再澄清或放宽；末端为理想参考camera，不能称真实新OAP。等待控与统一固定平面试探，未C/D。


## 2026-11-17 B4c有限pilot独立通过
109/109完整camera world/局部标量/源权重/finite lens+CCD/body检查通过；红整臂固定平面delta=.2087983455mm/tx=-.0054469058/ty=.0009755994（约.317°）使本批17节点最坏下界2.62638px；蓝adj3.48283px。9到17变化蓝.10157/红.00697px通过。共享多边形距离内核的依赖明确披露，未冒称两套独立算法。详见review/B4C_INDEPENDENT_REVIEW_v1.md；允许C1a分阶段全级次粗筛，未全带/全源收敛/真实PSF或.04nm资格化。C1a尚未派发。


## 2026-11-17 C1a已派发
B4c turn完成，父证据manifest全部hash在完成后未变化。C1a turn01a1e895-8327-7482-b7fb-fb19c6e6f999 正在同一Optiland线程执行，registry_v9。冻结83unique级次、蓝54/红31，每臂每级3个嵌套节点共255目标，28可复用/最多227新增，完整17目录1445仅保留不授权。先资源smoke再同一串行队列，不改变B4c单一CCD平面/源/阈值，C1b及源角收敛未开始。


## 2026-11-17 C1a208检查点与偏离恢复
原生已登记208/255；4例跨波段smoke由父重新读raw及共享native方程审计通过，4例source点pupil F2均通过（2.24698..2.53455）。两个蓝smoke在batch v1实际重算，hash一致但计时不同；原生数组数值不变，不能称全部smoke复用。两个红smoke尚未登记，应只补登记后续真正缺失目标。旧runner v2有缩进错误，不能称续跑成功。
执行线程长turn后再次偏回旧M1（turn01a1e8a5报告374历史文件），父不采纳，已重绑新任务并把范围缩成C1a_NATIVE_ONLY短恢复：turn01a1e8a7-3c52-7a52-8f78-9e92661aacc6，registry_v10。不得将旧M1结果/口径/88级混入。CCD后处理另短turn，C1b/17仍未授权。


## 2026-11-17 C1a255数据审查完成
原生/source/body及独立局部标量camera255全部通过，B4c固定平面不变，全接受科学/control均达CCD，F2通过。255粗骨架蓝122/123保守界1.15149px、实际点对11.04978，无反例；合并已审109节点去重336后，剩余蓝121/122粗界1.50953、实际点对4.50975，无反例。只准备m121补14个新lambda到17点，不启动C1b1445或源角加密。详见review/C1A_INDEPENDENT_REVIEW_v1.md。native实际执行229/新唯一227/旧复用28，2蓝重复已勘误。


## 2026-11-17 m121局部17点修正后

C1a_uv121仅新增14个native lambda，旧3点精确引用；17目标native及camera/body/全源标量检查均通过。m121的3/5/9/17层全带混合最小净空分别1.50953/2.22552/2.22552/2.22552px；专看121/122，分别1.50953/2.71917/2.89012/2.89012px，9→17变化0。此处改善来自波长采样完善，不调整任何CCD/源/器件。现有混合350case覆盖83不同级次，本批硬净空通过，蓝最坏为120/121（m120仍3点），红最坏仍2.62638px；不是所有级全17或连续证明。

允许C1b完整17节点原生核：蓝54+红31个arm-order共1445目标，其中339已由当前350实际数据精确命中复用，1106待新增native。额外11个旧lambda不属于规则17网格，将保留作独立检验点，不称全部网格。只先native核与每case纯物理/源/body检查，固定CCD后处理另短阶段，源角收敛/PSF不自动启动。

证据：review/C1a_uv121_native17_audit_v1.json、C1a_uv121_camera17_scalar_audit_v1.json、C1a_mixed350_uv121_convergence_v1.json；255相机manifest260项大小/hash父独立核对通过。


## 2026-11-17 C1b全17原生核已运行
唯一线程turn 01a1e8cf-86b4-7b51-8bcd-3f4acdcbc26f，PID12276，run_id12276_1794907305；截至此快照148/1445。配置hash d7fe438e0337b7275b47d1a1b3b9ca16904c51996122384a024ce6885ac7751b。339复用/最多1106新增，已审source及物理几何全部保持，单进程逐case原子checkpoint，实际B2/B3组件调用append日志，不重复smoke/不覆写raw。父audit_C1b_native_stream_v1.py分批独立读raw/物理检查并只追加未审项。stageC1b_NATIVE_ONLY，尚未CCD后处理或源角收敛。registry_v11。


## C1b元数据锁异常后恢复（2026-11-17）
前737/1445 raw/hash/物理/source/body父stream全通过；v1遇WinError5原子替换JSON失败，非物理失败，已保存停止报告。v2仅给元数据replace加80次bounded重试；用两次模拟PermissionError控制实际验证第三次写入成功。原raw/物理code/config未改，v1保留。新PID25488，run_id25488_1794908842，实际进度811，已越过737、无旧目标重算。父follower复用已审737缓存继续，只追加新审查。registry_v12。

## 2026-11-17 C1b native闭环审查通过，准备固定CCD后处理
1445/1445完成，1106新/339精确复用；独立stream原始光线检查全通过。最终两run manifest的script/config/依赖hash全通过，组件日志证实1106个目标B2/B3 START/COMPLETE各一次，无续跑重复。review/C1b_native_closure_v1.json为本门槛证据。原Optiland turn因quota报错但其后台原生进程实际已完成exit0。下阶段仅C1b_POST_ONLY，冻结B4c相机/源/器件；未源角收敛或线宽/PSF资格化。

## 2026-11-17 C1b最终有限审查通过
review/C1b_final_closure_v1.json通过，1445坐标/源/点源瞳/口径/body、1449 manifest hash、17点full envelope净空2.626383px及9→17变化<.01px（按类别最大）均通过。入口.4/条件CCD1.0分开；不是光学效率。.04nm未通过资格化。谱迹图C1b_full17_spectral_layout_v1.png/SVG实际生成并目视通过。C2a仅先准备红591.8919五个源角加密case代码，不启动native；父源生成与独立源方程6组控制全部通过。参考profile预检第1–4纤单峰.04638–.05001nm，需加密验证；第5多峰外包.05410不当单峰FWHM。

## C2a红端5档采样准备审查
执行者v1准备接口曾有source_row_id缺失、路径/关键字问题，未native；父从冻结C1a重新派生review/v2适配器和runner，audit_C2a_root_code_v1.json实际11控通过，完整B2 native body/B3仅count/identity元数据变化AST证明。baseline C2_baseline32_48_reference_v1.json亦通过，记录同lambda净空6.60723px（不是跨lambda2.62638），line参考.04638–.05410。root grant已保存但尚待PREP turn停止后派发；不得把代码通过当新native成功。

## C2a实际5档独立审查 / C2b补缺加密
C2a5native raw均已完成，runner末manifest相对grant path错误exit1，父close_C2a_native_manifest_v2.py metadata-only30项通过，B2/B3每target各一次，无native重跑。audit_C2a_red_sampling_v1.py实际所有5及旧baseline通过source/native/body/CCD/point-pupil；联合128/192参考宽.049979–.052959nm。独立source/angle两轮收敛门槛尚未通过：7.8077%/1.4499%，7.4644%/2.3458%。不放宽2%，已发STAGE_C2B_NATIVE_PROMPT_v1.md补256/48、32/384、32/768及256/768四档到executor/c2b。父新runner只cfg/输出/循环数量及manifest路径resolve，不改已审v2光学adapter。约18.25GiB可用RAM实核；最高2,954,245源记录，单进程，无其他任务恢复。代码/控制/结果均在work本任务review/，详细报告C2A_INDEPENDENT_REVIEW_v1.md。

## 2026-11-17 最终局部审查与归档
C2b4/C2c1个新增native均实际exit0；audit_C2_native_delivery_v1.py --stage c2b --count4 / --stage c2c --count1实际manifest16/10及组件各一次全部通过。audit_C2b_red_sampling_v1.py完整4新增及audit_C2c_red_sampling_v1.py新增1均通过父raw/source/native/body/CCD/pupil；后一审查在import前设OMP/MKL/OPENBLAS/NUMEXPR=1，仅为避免小矩阵过量线程，不改变光学处方。源最后两轮1.4499%/.8194%、角最后两轮.2293%/.2018%，同时质心<=.1px与同lambda纤对净空变化<=.2px，红591.8919局部连续两轮收敛通过。联合256×768五纤单峰参考线宽.0501474/.0507477/.0515463/.0523701/.0530108nm，均>.04，因此本冻结参考版本未达到全带目标。高采样不是全λ净空/线宽验证，不资格化波PSF/仪器L3。
plot_C2_red_width_convergence_v1.py实际生成PNG/SVG并view_image目视通过；export_C2_review_table_v1.py实际核对CSV11条件×5纤与JSON逐项一致。CURRENT_REFERENCE_REVIEW_20261117_v1.md为最新总审查，旧阶段pending说明为历史。C2c执行线程最终误写Optiland0.6.1，实际B3 JSON与当前环境metadata均0.6.2，已在总审查勘误。
本轮数值审查已结束，当前科研目标（全带.04nm）仍未实现；依用户暂不设计真实校正镜片的范围，不自动改冻结处方/放宽阈值/开展另一结构。保留本负结果及全部历史，后续需要新的像差/成像设计版本。

## 2026-11-18 用户要求冻结归档

目标：保存本轮方法与证据，不继续科研计算。完成：冻结报告、方法页、关键哈希快照、项目索引、知识库/输出/任务索引与日志。验证：最终21项封存文件、静态布局输入/输出及交互登记文件哈希一致；未重跑原生仿真或全量NPZ科学审查。剩余：0.04nm、真实镜片/波PSF、全带高采样及连续盲提取闭环仍未实现；仅作将来新任务的问题清单。恢复条件：用户明确授权独立新版本；当前不自动恢复。
