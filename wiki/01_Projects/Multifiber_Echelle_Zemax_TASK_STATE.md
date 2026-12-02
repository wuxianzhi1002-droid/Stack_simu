## 2026-11-04 03:57 +08：p2001检查点35/37

- p2001同一wrapper PID 128359仍活；UTC 19:57:31时node35通过校验、node36 PID 168709运行。节点35历时172.2s，NPZ SHA `785A576B0BFBAE95E651FB23712A5F7462FB2AD8A6F63D5FF9BDF5CBD2FAA5FE`，result SHA `0FF7D8F50F2EE705786CDB5AF5CC543224A213272315573087D42918B01A98BB`，checkpoint SHA `3F8250C32A4C85D8D280B3981602E85212E0F0D791C143B58F1BCB0C65A81EB8`。
- 盘余29,801,361,408B；RTX4090 100%/1246MiB。wrapper活动日志仍位于`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`。本任务为单锚点ROI诊断，不具全带验收或ROI尾部误差界。
- 实时manifest SHA `8932ce74117265ab57901de49408ddaac7a2f9a3e7fc9db769032039dc1c0977`。

## 2026-11-04 03:42 +08：p2001检查点30/37

- wrapper PID 128359仍活；UTC 19:42:12时node30完成校验，node31 PID 162766启动。node30历时171.3s，NPZ SHA `C62111486060585A3772EBA3285357C4E9018A7D7BE1B6DF20003CED253ACFCA`，result SHA `C8E55BACE8129064C42EF72A19BFC99529E6EBEBF69A9FE5EBB85A007DCDFFA4`，checkpoint SHA `8C8B145F690FD0625411920E7FD7AD7ECB1AB152465DA3C34CEE35CC25120C79`。
- 数据盘余29,952,110,592B；RTX4090在节点切换瞬间0%。活动日志仍是`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`。任务只用于f5/200nm/m110 ROI外环诊断，未形成全带覆盖或收敛分辨率结论。
- manifest SHA `d0530f3a2e2569c6a1cc7ab52e773146160e79195965c2b5bc2a27ae6ac7e556`。

## 2026-11-04 03:28 +08：p2001检查点25/37

- 远端同一wrapper PID 128359活跃；UTC 19:27:38时node25校验完成，node26 PID 157316运行。节点25耗时170.5s，NPZ SHA `B49AEC0CC4E5798C9DCB11256BCD42753F55A29D02C44EF8392B1F5FA48F0940`，result SHA `8F8B0833CD50B81CB44A752B078E85E731AE7607BD50DCA74900A62B9496FFC8`，checkpoint SHA `48FCF8CB0F9F32E23D018C9231A41C62A5AB2A3B8D011A3816A2416B46462E51`。
- 数据盘余30,102,843,392B；RTX4090 100%/1246MiB。日志文件真实路径仍为`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`，不作改名或清理。该批仍是单锚点ROI诊断，不是全带验收。
- 本地manifest SHA `a024b8222dde730f933cd54d2c3d0eb2bf13abdb29c4fc3b15e1503a3eb59a26`。

## 2026-11-04 03:12 +08：p2001检查点20/37

- p2001同一wrapper PID 128359继续；UTC 19:12:48时node20完成校验，node21 PID 151295启动。节点20耗时168.9s，NPZ SHA `4C9CE30F23D34BA2BD4C69CEFAC7908EE3E5B7EB0E0500DA6E951DCD9203E4F4`，result SHA `3AE227C90254F4218D61292D51A8A6AD4A66D24F1067E04F76E2618EC80F1EAE`，checkpoint SHA `EF65AD1BD4804492865E96C90BA112E21AA4C027167B1F6A9868D436A058BA0A`。
- 数据盘剩30,253,563,904B；RTX4090为100%/1246MiB。活动日志仍在原路径`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`，wrapper读写正常。
- manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json` SHA `651a11b47f39b9ebb688c18dbeecbf18239942a929306665e526a914fbf5a113`。仍为单锚点ROI诊断，不表示全带覆盖或分辨率验收。

## 2026-11-04 02:58 +08：p2001检查点15/37

- 同一远端wrapper PID 128359持续运行；UTC 18:58:02时node15已完成校验，node16 PID 145643启动。节点15耗时167.7s，NPZ SHA `BD20C3AA816EEB9FBEFE3BF3598F954A3422DBE4D2E05AC18BB253415864AD5C`，result SHA `3255D34C353AE423DCB56B784EBAA97911895D8EF72AC899A05D8CDD365E2735`，checkpoint SHA `43729CED9FB02B4A61FE77A2BE967EE6663206410A4344F9E4956B6B9A6EC903`。
- 数据盘余30,404,263,936B；RTX4090轮询30%/1246MiB。活动日志仍为 `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`。单锚点ROI诊断还未形成ROI外尾界或全带验收。
- 本地manifest SHA `5bffd4d46f2455b9152165345692e50bf1bc659b034bad9be96af857452f9d09`。

## 2026-11-04 02:44 +08：p2001检查点10/37

- 同一远端wrapper PID 128359运行中；UTC 18:43:43时node10已写入并通过wrapper校验，node11 PID 139599启动。节点10耗时166.3s，NPZ SHA `DAA0E5BDE27EA5680859A98D3434B4A619D3075F970AE3778EAE020E9A7E780E`，result SHA `A3546843B878B1437A4EAB982B4EAEB3D2E3732A0A020C430FAC183B75F42053`，checkpoint SHA `A02D5EF45B95762E707C07FA0CCE29A6851E4BDAA77173A894380348DEA11F5B`。
- 磁盘余30,554,914,816B，RTX4090为100%/1246MiB。文件`/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`仍为活动日志原路径。任务仍为f5/200nm/m110单锚点ROI闭合诊断；不是200–600nm全带验收，也无ROI外能量尾误差界。
- 实时manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json` SHA `15e18ff9a17f8e1802bab5a2625f90d711db0b77661ce48c1709955d1a823020`。

## 2026-11-04 02:29 +08：p2001运行检查点

- 远端同一wrapper PID 128359仍运行；UTC 18:28:57时node5已校验、node6 runner PID 134028运行。节点5历时161.9s，37芯任务5/37。node05 NPZ SHA `D4D16FC7D548D0E551D78881C5D9C4367F0F916842B701D19D76E19AF54B3039`，result SHA `D094CF8D5620678FACA71735DB4B7CF12340CE2DE37AB65945BC792B72566C01`，checkpoint SHA `B71CD078CA24AD8CD932EACE2888188E749C1B02308D187094B7FF6952815990`。
- 数据盘 `/dev/vdb` 总52,655,996,928B，剩30,705,491,968B；RTX4090轮询时100%/1246MiB。远端stdout/stderr仍在实际活动日志 `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/ 2`，末尾为node5 VERIFIED和node6 START；文件保持原位，不改名。
- 本地实时manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json` SHA `d9e327d7349dff75be27d067528d545634b2adce5ee04307208d4c335d7a2132`，累计保留各轮轮询历史。仿真仍是单锚点ROI诊断，尚未闭合，不是全带验收。

## 2026-11-04 02:18 +08：p1601六级审计与p2001增量计算

### 当前阶段
- v57独立Python/GPU验证仍进行中。已完成f5/200nm/m110单锚点六级ROI诊断；未获得ROI能量尾界，也未完成200–600nm全带response/固定提取/最差FWHM收敛，不可PASS/FAIL总体验收。

### p1601审计事实
- p1601远程任务在host cvm-para-ubuntu-20261020195904完成37/37：checkpoint SHA A5CFDF5D8B8FB11E27B8E43D4653964A4730015CD1D79044CDE4DA75003AE14B；result SHA 428BD5F97C33533C48A4DE5871EEC17BA803DAA08ABEBCE39237DF5B14DFB6AB。
- 六级审计脚本SHA E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654，结果 work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v8/audit_nested_roi_v5_result.json SHA F25EA36B3ABBA916F1E88A84A35DA7BE73FECF43972A0D9922A685625792B00E。p401/p601/p801/p1001/p1201/p1601均完成37节点NPZ SHA、operator、身份和嵌套checkpoint链校核；相邻级别共同crop虚拟/active像素逐元素完全相同，0 mismatch。
- 六级W90(local ROI power only)为3.269/4.899/6.529/8.159/9.789/13.049 mm；新增外环功率占大窗比例55.48%/43.70%/35.97%/30.53%/43.73%。固定pilot宽4.899 mm下，active阵列profile FWHM依次0.126504/0.185682/0.247423/0.309227/0.372006/0.495430 nm；这持续漂移且不构成最差分辨率验收。p1601虚拟窗总功率有68.79%落在8192x8192 active detector外。W90持续增大归因于窗口增长仍纳入大量未收敛尾翼；没有发现嵌套像素错位或像元尺寸/中心变化。固定宽度仍只是pilot，不是冻结branch W。
- 各级物理绑定相同：fiber5,200nm,m110；source node table、wavefront、v57 prescription、operator hash分别 D536…0980B、8618…EAE915、DDCB…9F9AEEB、4107…E95B4；37等面积芯节点；propagation 64x128、fit32x64、GL3x3、9um2像元。局部色散14956.1687688um/nm和中心坐标/方向一致。FWHM采用修正右交点分母的 analyze_fixed_extraction_batch_v1.py，SHA 4D208A600249CC439C5A0C58FBB7F4ED853D0742BAEDC76139AB14193973AD0A。
- 结果状态PILOT_NOT_ACCEPTANCE，没有有限ROI以外尾功率误差界，也没有数值收敛。

### p2001续算
- 已建立并同步隔离runner work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v12_nested_p2001.py SHA 00A38AF861E6D07FE6BD2E2A4C8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB、wrapper work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_run_p2001_guarded_v1.py SHA 18C0856EAD44A5318C4BA7C590D5D3FB4E9C137D556F725D1C5D48B0E5180A3F、复现说明 work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2001_nested_roi_v1.md SHA 1CB1632089794E17AD748994987AC177D6B5542146D693FDEA1811BE0748FC91；v12只复用哈希核实的p1601中央1601x1601像素，计算新增外环。结果manifest work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/run_manifest_p2001.json SHA 171E449DF3E3566A406C0AF0B72057420C2FBCEBDDCCC5E8A91FBB07FCCF4BA5。
- 2026-11-03T18:14:21Z启动，wrapper PID128359；node1/37已完成(161.0s)，node_01 NPZ SHA C5B8902B016DC595F46A835B3B39FFF60581217D234F0CD48394BDCB06D499C9，checkpoint SHA ED66A0268FE585F44382AECF07DE6D77A3083AE5DCCA17F0DE2C2A953EE1AFC3，result SHA 5515712A0801B998A03997DF4779F3C9A6E36E04759349D9806F245C8E1476FC。最近状态node2 runner PID129564仍活动；数据盘总52,655,996,928B、余量30,825,820,160B，2GB硬底线保持。节点耗时实测161s，初估约1.7h，预留2.5h。
- 由于启动shell引用错误，当前远端stdout/stderr实际位于persistent project root文件名 space-2；文件保持原位且任务仍打开。运行后归档时复制到标准日志名，不覆盖原文件。

### 下一步/未完成项
- 监控p2001同一wrapper/checkpoint至37/37；完成后核对节点SHA、p1601嵌套链、common-crop、外环占比、ROI边界通量、W90与active fixed pilot profile/FWHM变化。当前结果单锚点诊断，不是全带PASS/FAIL。

## 2026-11-04 02:05 +08：375个fiber/order分支几何映射三级加密审计

### 目标与当前阶段
- 持续目标不变：独立于Zemax，验证v57系统200–600 nm全带几何接收及完整有限芯非相干PSF、衍射、9 µm像元面积积分和冻结提取下最差FWHM≤0.020 nm。此处只完成chief-ray色散映射几何审计，不等于响应或最终验收。

### 已完成
- 复用既有1 nm全带几何/光线扫描（未重跑），并绑定当前operator manifest：375/375个fiber/order分支完成0.5 nm拟合、0.25 nm独立heldout；再对375/375完成0.25 nm拟合、0.125 nm独立heldout；对62个高风险分支完成0.125 nm拟合、0.0625 nm独立heldout。各层无chief-ray trace failure或无效映射点。
- 采样heldout映射误差最大值依次为3.1945e−4、5.4744e−5、6.0533e−6 nm；这是经验采样最大值，不是连续域严格误差上界。Level3分支来自level2误差最高25支、曲率最高25支、1 nm扫描accepted-ray边缘余量最低25支及14个既知覆盖风险邻支的并集。
- 现有1 nm几何扫描中375支accepted-ray margin最小为0.0002399 px；24支<0.05 px、35支<0.1 px。低边缘余量需要后续直接active-array能量/PSF复核，不能据chief ray判断分辨率或完整信号接收。
- 三级代码、执行记录及复现说明见sources与Analysis Code Function Index；运行结果分别在`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1/`、`.../v57_all_branch_geometry_mapping_refine_v1/`、`.../v57_all_branch_geometry_highrisk_refine_v2/`。

### 当前运行状态与下一步
- 远端单锚点p1601全芯GPU ROI诊断未停止。2026-11-04 02:04 +08只读核验：host身份`cvm-para-ubuntu-20261020195904`，原wrapper PID91089、当前node36 runner PID122353，node35/37已验证；RTX4090 100%/1158 MiB；`/dev/vdb` 52,655,996,928 B总量、30,959,030,272 B可用。日志仍正常，节点36计算中。该锚点仅诊断ROI，不是全带验收。
- 后续须依375支映射/边缘风险和handoff schedule设计full-core response校准及holdout批次；冻结每branch W90和色散映射，逐项保留active-array损失、ROI外能量、37芯非相干和像元面积积分。先评估完整streaming生产/存储资源，不将几何采样结果替代PSF/FWHM证据。
- 全带完整响应calibration/holdout、连续波长覆盖误差界、采样收敛及最差FWHM误差界仍未完成；不得宣称PASS。

### 绑定输入与产物
- operator manifest SHA256：`4107687B6615E70886C5330356F1F9D9B753333AF2D1F7D2940B87AEBE95B4`。
- existing 1 nm `order_samples.jsonl` SHA256：`410B3C0D1603458F5ACD91D3274DD2CA8F7B161BF1DCDDF68F41AB339A12F557`。
- source node table SHA256：`D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`；geometry model SHA256：`86185C05D663A81310759ADC57128D90531C92DD63DD706AE038784810EAE915`。
- level1 summary SHA256 `D5AE8431A9D1B570AD8821D183F9C9B1F8088EC736A5B1B0AAD8568228153C67`；level2 summary SHA256 `D3E019EF1C9739CAEDBD09C601A4C8DBB2C4366C1C2E9067502644A1823FF72C`；level3 summary SHA256 `D5041A9A45AB0D215974C02A66319A53F6C138C3ED7D1D4EDFD197D1953A1F16`。
- execution log：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_all_branch_geometry_mapping_v1/audit_execution_log.md` SHA256 `1A8B4A62BA8D6E197005A60AD566F8098C0ED9D622F8D6DD775D6B64DB16AFAB`。复现文档SHA256 `A4A3C5D22BAE4FD09E4A6964DF256E561826BEEAD85E047B8D88B3BE6C718C28`。

## 2026-11-03 14:35 +08：实时长跑检查点

- fiber1 1nm风险阶扫描：6625/20819，当前391.0nm；五纤维2nm all-order扫描：30875/75375，fiber2/584.0nm/m82。两者PID11580/26816仍活动。
- node19/64×128瞳/p401/GL3单点采样诊断PID19744仍活动，CPU约1704秒，无checkpoint文件；等待该节点完成。
- 5000任务前缀结构审计PASS，200–360nm的161个完整λ组联合覆盖100%，32/472单阶组覆盖不足（最差222nm/m99=53.0405%）。0.0625nm与32方向局部边界细化阈值见前述审计文件。
- 任务仍未完成；连续域误差界、其他纤路全带及全带最差收敛FWHM均未获得。

## 2026-11-03 14:34 +08：当前长跑核验

- 1nm fiber1 pilot session 6209：6,025/20,819；五纤维2nm父扫描PID26816：29,300/75,375（fiber2，542nm，m52）。两个检查点仍持续更新。
- node19高瞳p401诊断PID19744仍活动，累计CPU约1,385秒，尚未完成首节点/生成checkpoint。
- 前5,000条覆盖/完整性审计与32方向局部边界复核均已记录；本任务仍缺全带多纤维覆盖完成、连续域误差界和已收敛全带最差FWHM。

## 2026-11-03：fiber1 1nm覆盖扩展到360nm

- 对v4 pilot固定前5,000任务的结构/角色/掩膜/余量/面积权重审计PASS；检查点前后均覆盖捕获前缀且该字节前缀哈希稳定。结果SHA256 `92B9F805BE9E89587699E6FD379B7A1ABD8BD551F894266C015090DD3F95F077`。
- 对这5,000行做完整λ聚合，取得fiber1从200–360nm共161个完整波长组。schedule指定候选阶的联合覆盖率最小值1.0；472个单阶样本中32个单阶覆盖<1。最差样本为222nm/m99，单阶覆盖53.0405%，最小入阵边界余量−5.96372mm；同波长m100/101/102均100%，因此联合仍100%。coverage结果SHA256 `00C8B072F0557595DBF92F6A32C65FB0CBAF93AE29B374D6B78B33305A830D0D`。
- 这表明离散采样下至少一个候选级次可承载所测全芯/NA样本，但不能判每个候选阶均通过。order assignment/有效效率/交叠提取规则尚未解决，且此结果仅fiber1的200–360nm前缀。
- 最新主任务检查点：1nm pilot 6000/20819（λ379.0nm）；2nm all-order父扫描29275/75375，fiber2 λ540.0nm/m101。node19 64×128瞳RS对照仍在运行。

## 2026-11-03 14:23 +08：32方向NA加密边界复核

- 对已有m97、m96边界阈值用嵌套的32方向NA网格（径向阶2，方位8→16）复核，保持同一37芯节点。0.25/0.0625 nm加密点的单阶覆盖与16方向一致：m97在226.5/226.9375/226.94844649/227.0nm为0.5000/0.97973/1.0000/1.0000；m96在229.0/229.25/229.28638746/229.3125nm为0.6875/0.9375/1.0000/1.0000。32方向在根阈值上最小边缘余量仅约3–5e−8mm，λ再增加1e−7nm时，独立全采样为1184/1184入阵；减小1e−7nm则1183/1184。
- 32方向逐射线二分阈值仍为m97=226.94844648987055nm、m96=229.28638745844364nm，最大括区宽7.45e−9nm；与16方向阈值相同，因为限制射线在嵌套方向集中，新增方向未形成更晚阈值。此为指定节点/嵌套角网格中的离散几何收敛证据，不是连续NA/core界。
- angle32总结SHA256 `75C295C113574CA038EEC1AF5807620B671A2149C66C7A2A5555E346E2F53281`；32方向根审计SHA256 `A6C59C91522CE50C2A15C46F69F0070C0DB7975184718E096759D9BA32B4012E`。
- 主扫描仍运行：fiber1 1nm试跑5,800/20,819；五纤维2nm父级28,825/75,375。RS node19 64×128瞳诊断PID19744仍运行，尚无结果。

## 2026-11-03 14:22 +08：主扫描和瞳采样诊断状态复核

- 1nm fiber1 pilot session 6209：5525/20819，当前λ=370.0nm。五纤维2nm父扫描PID26816：28175/75375，fiber2/510.0nm/m102。两者均核实运行中。
- 单节点高瞳诊断PID19744：node19、64×128瞳、p401、GL3仍在运行，CPU约1003秒，尚未写入首节点结果。原p401全芯37/37结果已稳定落盘；窗口不收敛的事实未变。
- 所有长期进程均保留，未重提父扫描或pilot。接续从现有检查点。

## 2026-11-03 14:21 +08：全芯RS锚点完成及窗口敏感性暴露

- f5/365.5nm/m61直接RS像元面积积分p401已完成37/37等面积芯节点。结果文件SHA256 `9A6CF791461A2855B5B21736B4C488A55DAA8B89252224012E6A06E8C3ECADFB`。提取宽度为3,588.658 μm/5,442.759 μm·nm⁻¹=0.659345 nm，ROI边缘功率0.9956%。半高点−1,803.608/+1,785.051 μm，401×9 μm窗半宽约1,804.5 μm，左交点距边缘约0.9 μm、右交点约19.4 μm。该宽度明显受裁窗限制，不能当作已收敛FWHM或最终FAIL。
- 同一37芯/32×64瞳/3阶像元积分下，p101/p201/p401的FWHM分别0.165560/0.331096/0.659345nm，分别边缘功率3.8968%/1.9675%/0.9956%；FWHM近似随窗口宽度线性增长，显示交点未收敛。完整输入谱的节点级OPD拟合holdout最大约2.1e−6nm，但这只验证OPD拟合，不验证瞳积分收敛。
- 已启动node19单源点瞳收敛诊断：NR64×NPHI128、p401、子像元GL3；PID 19744仍运行，结果路径`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr64_np128_p401_s3_nodes19/`。该点只用于诊断，不能替代全芯。代码SHA256 `0E9DD9B4A703E9D12D603DAD01AFEC135436A2420B6F7AD1EAE1B007BB1D9BD5`，复现SHA256 `1FC5BAC8CC3A7DC4CA91348105790BCC75E5771890163005D1660C83AADD28C4`。
- fiber1 1nm几何pilot与五纤维2nm all-order父扫描仍运行；最新检查点需续次核验。覆盖方面，fiber1单阶segment边界在固定37芯×16NA网格已通过0.0625nm细化，并定位最后采样光线面阵入射阈值：m97为226.94844649nm，m96为229.28638746nm；各bisection波长括区宽7.45e−9nm，阈值前后1e−7nm独立追迹分别为591/592及592/592入阵。仅对这批离散源/角样本成立，未给连续芯/NA误差界。edge-root结果SHA256 `35D18E7C0EEA42153CB7EFD9B34EF5F3944EDB852D2B77900D3AA76609305A79`。
- 总体验收仍未完成。需扩大/重构RS窗口并修正/校准固定提取器，完成全芯瞳/源/像元收敛；另须完成其他纤路/全带覆盖与连续域误差界。

## 2026-11-03：1 nm 波长覆盖首段与0.25 nm/0.0625 nm自适应复核

- frozen 2,000-task pilot前缀经manifest/hash绑定审计，得到fiber1在200–293nm共94个完整λ组：按每个λ全部schedule candidate orders的联合命中，37个面积权重芯点×16个NA方向采样覆盖率为100%。但这只表示每个采样方向至少有一个candidate order到达面阵，不表示每个单阶均全部命中或有实际光功率。
- 单阶统计暴露candidate order边界缺口：例如222.0nm，m99覆盖率53.04%，m100/m101/m102为100%；229.0nm，m96为68.75%，其他候选阶100%。
- 对219–231nm以0.25nm间隔、覆盖所有schedule candidate orders完成171/171组合。联合覆盖仍全为100%；单阶最差226.5nm/m97为50%，226.75nm上升至85.64%，227.0nm为100%。这与m97段起点226.5nm一致，显示边界候选阶存在快速变化。结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/adaptive_219_231nm_025nm_v1/coverage_audit_v2.json` SHA256 `69F6E11568EEF58AAEE6C141110BADD208964FDD9838E31D7121DE065AFCA431`。
- 已启动下一层0.0625nm加密，范围226.4375–229.5625nm，当前103/180个order任务，目的是复核m97和m96边缘coverage转换及分段handoff。
- 几何计算进度：fiber1全带1nm pilot 3,050/20,819；五纤维2nm父扫描22,850/75,375，均仍活动。
- 判定限制：候选级次是否每个都必须完整接收、或仅需至少一个可提取的有效阶，尚须由系统order assignment/效率/提取规则明确；几何级次联合100%不能替代该证明。该扫描也没有连续λ/NA误差界、机械遮挡、衍射/LSF或分辨率验收。

## 2026-11-03 13:52 +08：几何扫描持续运行

- fiber1 1nm pilot session 6209：2,100/20,819（10.1%），日志输出与checkpoint同步。
- 五纤维2nm父扫描PID 26816：21,125/75,375（28.0%），当前fiber2/318nm/m54。
- f5/365.5nm/m61 p401直接RS anchor：36/37芯；第36节点投影FWHM 3,590.596 μm，未形成全芯加权谱。上述进程均已再次核实存活。
- 本任务仍未完成。

## 2026-11-03 13:51 +08：长跑检查点持续前进

- fiber1 1nm几何pilot session 6209：2,000/20,819，checkpoint SHA256 `7E60904B1C09F183C34B1AC8E636F95C10D7008833DDB899F54C1A1687618CF5`。
- 五纤维2nm all-order父扫描PID 26816：20,900/75,375（12,372,800/44,622,000射线），fiber2/312nm/m46，checkpoint SHA256 `F933D38E0D9A0505360F5B3D494E893E9300C10E6172AFB0141CB0BCB68AB755`。
- f5/365.5nm/m61 p401直接RS积分已完成36/37芯源节点；最新节点局部FWHM 3,590.596 μm。进程仍存活，最后一节点未完成，尚无全芯合成结论。
- 以上三个运行均未终止；当前仍未形成全带覆盖或FWHM最终PASS/FAIL判定。

## 2026-11-03 13:47 +08：全带几何与LSF锚点运行进度

- fiber1 1nm几何pilot：1725/20819，checkpoint SHA256 `A31CDCB01422A31A967D055071D48405E370584F47CCB51B05139BAF6D036921`。五纤维2nm all-order父扫描：20450/75375，估算射线已追迹12106400/44622000，当前fiber2/298.0nm/m106，checkpoint SHA256 `4F0533CC73F739EDBA90FD550535E10F52B8C3E936669E1388DFE021A0F52DF0`。两进程均仍存活。
- 直接倾斜探测器RS anchor（f5/365.5nm/m61/p401/nr32/nphi64）完成35/37芯节点。第35节点的局部投影FWHM为3589.482 μm；按该模型锚点色散5442.759 μm/nm换算约0.6595 nm，明显高于0.020nm，但这是单芯点/候选ROI的中间值，尚不可定为最终FAIL，等待37芯聚合并做窗/瞳/像元收敛复核。
- 尚缺项不变：全五纤维连续波长覆盖边界误差界、异常级分类和物理实体遮挡；固定提取器需由隔离校准冻结，独立holdout验证；全带最差FWHM需自适应定位与多级采样收敛。

## 2026-11-03 13:45 +08：v57 fiber1 1 nm pilot 固定前缀审计扩展

- pilot session 6209继续运行，检查点已到1,350/20,819；五纤维父级2nm all-order扫描到19,800/75,375（26.3%），当前fiber2/280nm/m106。
- 新增audit v5，固定审计前1,200行。检查点在审计中正常增长；审计前后均确认已完成行数≥1,200，所读前缀与源文件对应字节段哈希相同。唯一键1,200，ray状态为outside_array 85,440、in_array 139,387、aperture_clip 42,165、nonpropagating_order 443,408；mask、margin、面积权重、节点/方向形状、角色均无差异，status PASS。
- v3对1200行仅因要求检查点字节不变而报FAIL；v4试修时运行期NameError，v5修正版已运行通过，均按规则保留旧版本与回执。此处PASS只对1,200行fiber1离散几何前缀完整性成立。
- v5代码SHA256 `9EA9CD08C3D72B13131497243C1B7CAA06A7B576764CEDD64F339A8238DB1360`，复现SHA256 `F5CDB1EDF4D198C9993265829B13332A887437324E2418B08E7BF6C268300FA4`；结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_001200_v5.json` SHA256 `D27A5A4676F4862F5226AC78F2947AE2683DBD83EBA87BDDA02DBCBAA069C711`。
- 全带验收仍未完成：1nm pilot与2nm父扫描均在运行；连续域覆盖误差界及全带固定提取FWHM尚未得到。

## 2026-11-03 13:42 +08：v57 fiber1 1 nm pilot 前缀完整性审计

- 活动 pilot session 6209 仍在运行；本次检查点到 950/20,819 个任务，JSONL 持续增长，状态未见异常。五纤维父级全阶 2 nm 扫描 PID 26816 仍存活。
- 对已完成前缀 750 行执行独立结构/几何字段审计：唯一任务键750、37芯×16方向字段齐全、任务角色与冻结manifest匹配、接受掩膜0差异、阵列边界mm/px公式0差异、非有限探测器值0、面积权重差异0；捕获的前缀哈希在读取前后稳定。
- 审计过程中v1脚本运行时报`NameError`（summary代码缩进出`main()`），v2发现`aperture_clip`是模型合法孔径损失状态而被误标unexpected；两版保留。修正版v3将其按有效损失处理，并核对loss surface及负clear-aperture margin；v3审计PASS。
- 审计代码/复现：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1pilot_prefix_integrity_v3.py`（SHA256 `F22F448809617BEEAB14DE468819AA0E934D5965C20756AE7EA93496B54FE1F2`）、`REPRODUCTION_audit_v57_f1pilot_prefix_integrity_v3.md`（SHA256 `96DE121240781BE9E55941414CC7B62ABBA1D8B4918C0FD77D6DE9E4148F7AFD`）。结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4/prefix_audit_000750_v3.json`（SHA256 `ECF06A9BE972F87F02C7450166EC8F449CD5EF2947CA07BCD8A94E0815331302`）。
- 该PASS只验证fiber1 pilot前750任务的离散几何数据完整性，不证明连续波长覆盖、全五纤维、机械遮挡/级次效率、衍射LSF或0.020nm分辨率。继续等待pilot及2nm父级扫描完成；最终覆盖仍需自适应加密和误差界，FWHM主评估仍需固定提取规则下完成。

---
type: project
status: draft
created: 2026-11-01
updated: 2026-11-03
tags: [task-state, Zemax, echelle, approved]
sources:
  - wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md
---

## 2026-11-03 12:57 +08：固定像元响应FWHM半高交点公式纠错

- 审查p101/p201校准脚本，确认旧`crossings()`右半高插值在坐标轴递增时分母符号错误，导致已存在的半高交点被放在峰值左侧并报`missing_or_reversed_half_crossing`。NPZ `profile_x_um`实测为递增。
- 新增独立审计`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_fwhm_crossing_v1.py`（SHA256 `D58F1023F72C521DF1D090DFED82B2C9634D81D70E6B0E65551AAA9E805D9B5F`）及复现说明（SHA256 `42E1B8DAF1E394EB304819662932DA0F2D40368B591DC6E86F03975916E2D1DA`），从已保存节点NPZ重算旧/正确交点并保留分支快照。21个p101、6个p201节点当时的NPZ/检查点快照稳定；旧公式null分别8与1，正确公式null均为0。
- 对p101与p201共同的1–6节点按源面积权重求部分profile，校正FWHM分别20.5534与25.7931 μm，按400nm锚点色散4575.055 μm/nm为0.0044925与0.0056378 nm；差5.2397 μm=0.0011453 nm（25.49%），超过任务≤0.0005 nm/≤3%稳定阈值。边缘功率比例约3.78%与1.98%。
- 结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/crossing_audit_20261103T125747.json`，SHA256 `8562B15B31CD486C87E476DBC5FFA47577ECBEE8161E2E64B009619AB99D3224`。仅f5/400nm/m56、部分6/37芯节点和p101/p201裁窗诊断；虽局部值低于0.020nm，不代表全芯固定提取或全带验收。须校正公式后继续更大ROI、全37芯与独立holdout。

## 2026-11-03 12:54 +08：部分异常分类复核完成

- 冻结子集1293/1293组（每组37芯×16角，共765,456条复追射线）全部为`nonpropagating_order`，unclassified/mixed=0。独立核对JSONL行数与唯一键均1293；输出哈希与checkpoint匹配。
- 子集输入快照源文件仍在追加，`source_snapshot_stable=false`，故此结果只分类冻结清单，不代替全量完成后以最终JSONL哈希运行原门控分类器。
- 快照manifest SHA256 `64FED7216940D7A75FE80E905AE44A7C4F5781EFA4FA9D32D67754C874EC4AC3`；分类summary `F41FDAB6FF6EED0D2348ADAFD2CD0D925AD0FD2E68A09B7C4BC2FA10CB4FEB05`；逐组JSONL `D6FEEFCF38BFA3D4016F3EAD6DA5FF0D503590299C95E4C2520752E9CB3C5784`。输出：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_partial_classification_v1/`。
- 同时主扫描PID 26816到7,900/75,375（10.48%），当前1号光纤356nm/80级，续跑stderr为空。

## 2026-11-03 12:50 +08：部分异常级次独立重追已启动

- 活动2nm扫描PID 26816在12:50检查点到7,000/75,375；当前1号光纤332nm/49级，错误日志为空。
- 为将完整扫描后的异常分类工作前移，新增`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_partial_allorder_exceptions_v1.py`，SHA256 `517DB24A448269759837476AC09620D7D4B6199FE80CBCF477043D9F78C81FCC`；其冻结源清单SHA256 `64FED7216940D7A75FE80E905AE44A7C4F5781EFA4FA9D32D67754C874EC4AC3`，读入6,844行、1,293个异常级次组，源文件当时仍动态追加(`stable=false`)。
- partial重追PID 12424已启动；12:50:47检查点180/1,293组、已重追106,560条射线。输出独立于主扫描，最终仍必须等全扫描完成后重新执行原哈希门控完整分类。

## 2026-11-03 12:48 +08：全阶扫描持续推进

- 恢复扫描PID 26816存活；检查点从6,100推进至6,575/75,375（约8.72%），当前1号光纤320 nm/59级。续跑stderr为空。
- 只读异常预检扫到6,550行、唯一键无重复/格式错误，其中1,137个级次组均为592/592旧模型exception；仍是待重追分类的几何/光栅异常，不能直接解释成面阵覆盖缺失。
- 该步仅更新检查点和预检，不构成全带判定；连续波长/角域界、实体遮挡、衍射与固定提取FWHM仍未验收。

## 2026-11-03 12:48 +08：完成格点早期覆盖审计与可复现脚本

- 新增只读脚本`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_completed_pairs_v1.py`，SHA256 `3536F477861DA8567B2D5954CC819BC8EC27C6FF4DA816D25FBAF9DA91EC52F9`；复现说明SHA256 `E51E82CE57784CE0E304058A8B29A8CF54495C8915C9FDD23AE70778711CA1D5`。脚本只合并全部m37..m111射线掩膜齐全的fiber-wavelength格点，按`sum(area_weight)*16`正确归一并输出时间戳JSON快照。
- 本次动态读取取得58个完整格点，均在1号光纤的200–314 nm范围；这58个格点的有限网格角度/核心并集覆盖均为1.0，没有观测到采样缺口。快照记录`stable_snapshot=false`、`scan_complete_and_hash_bound=false`，因此仅作早期定位诊断，不是完整哈希绑定或全带证明。快照：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/completed_pair_coverage_audit_20261103T124810.json`，SHA256 `510F9C6D6F38F0A67015380486ABFD8E7AF1D72233D36FBB7C6548C413F70A78`。

## 2026-11-03 12:46 +08：1 nm覆盖聚合归一化修正

- 核对V60 source_node_table.json，五纤每路37节点，area_weight总和均为1.0000000000000016。发现未运行的1 nm v3脚本以`37*16`为面积加权比例分母，导致结果额外缩小约37倍；此错误不在活动2 nm扫描的聚合分母中。
- 保留v3原件，创建v4：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v4.py`，SHA256 `DBDE2420CC5FDE37A6B9714146C1B339749BB44B0BD1CDD4BA534ADD6782614B`。v4分母改为实际`sum(area_weight)*n_directions`，并检查总权重与角度样本数有效。静态编译通过；未准备清单/未追迹。
- v4输出独立目录；须等2 nm主扫描完成与输入哈希门禁通过后才可运行。

## 2026-11-03 12:41 +08：全阶2 nm扫描中断恢复

- 活跃独立Python扫描 PID 5452 于 4,625/75,375 级次样本时因向 `order_samples.jsonl` 追加写入遇到 `PermissionError` 退出；原检查点及日志保留。核对JSONL为4,644行且唯一级次键无重复，19行为最近检查点之后已落盘的正常记录。
- 从JSONL完成键断点续跑为 PID 26816，使用新日志 `resume_20261103_1239.stdout.log` / `resume_20261103_1239.stderr.log`，不覆盖旧日志。12:41检查点已推进至4,900/75,375（约6.5%），当前1号光纤、274 nm、46级，进程存活。
- 只读异常预检扫到4,837行：389个异常级次组全部为592/592射线异常，部分行/全文件唯一键检查无误；尚未完成逐组重追分类。
- 1 nm全带风险扫描v3脚本SHA256 `A907BF9ED885593369484334088082B40D83AB0A911D1EF421DE0B7222B43307`，异常重试与非传播级分类已静态核验；仍须等待完整、哈希一致的2 nm扫描门禁后再准备和运行。
- 当前结论仍未完成：全带几何覆盖有限采样扫描未完成；连续波长/角域误差界、物理实体遮挡和全芯固定提取LSF/FWHM收敛也未完成。


## 2026-11-03 v75 独立后处理恢复（400 nm / m=56）

- 当前绑定任务仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。v75只恢复并审计已落盘v71/v72数据，没有重跑Huygens。输入审计确认905/905场点、每路181节点、errors=0；552个v71来源文件的1656个哈希与恢复账本一致，v72新增353组三件套及5个像元响应存在。
- 独立终验逐项重算交付manifest中的3800条输入/输出记录SHA256和文件大小：不匹配0；逐个解码905个唯一PSF NPZ，均为有限、正积分的256×256数组。v71/v72目录均未被写入或覆盖，也没有旧版最终manifest；v73/v74失败回执保留。
- v75重建五路9 μm固定像元局部LSF，FWHM为0.007861–0.008082 nm，均低于任务锚点0.020 nm；对比91节点v68，原始功率最大相对变化0.00207%，FWHM最大绝对变化0.0000860 nm、最大相对变化1.067%。400 nm附近色散±0.005/±0.0025 nm的最大幅值变化为1.80e-8；和v68同模型锚点数值一致。
- 适用范围只限400 nm、56级、五路各181源节点的局部数值对照。37/91/181源点集合非嵌套，严格全芯面积积分收敛仍未证明；不是独立Python全带验收，也不是最终全带结论。
- 运行日志保留 `FRU__delta_init(): Attempt to start when running!` 提示；报告errors=0、API实例正常关闭。该提示的内部原因未查明。
- v75代码/复现：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v75/`；结果/manifest：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75/`。


## 2026-11-02 21:46 +08：v71 暂时挂起（当前优先状态）

- 按用户明确要求，暂时挂起v71 Python PID 25332及其OpticStudio子进程PID 1848；两个PID仍存活，未终止。复核间隔内CPU计时、文件计数未变化，进程保持挂起，后续恢复须沿用该进程/已落盘检查点，不得重提同一批次。
- 最新`continuation.json`于21:44:39 +08记录286/905、errors=0；286个原生Huygens NPZ均为256×256且数组有限，TXT 286个、CFG 287个。纤路1节点181/181完成；纤路2节点1–105完成；纤路3–5尚未开始。CFG数多1，暂不推断该额外CFG用途。
- 设置仍为400 nm/56级、每纤181等面积完整400 μm芯节点、五路、256²瞳、256²像面/0.5 μm、9 μm像元、非归一化。模型已保存至`work/01_simulation_models/multifiber_echelle_zemax_20261101_v71/fixed_v57_181node_full_core_400nm_order56.zmx`。
- 尚未进入全905点后的固定像元面积积分、局部色散及初步LSF步骤；结果清单尚未生成。此为单波长/单级次部分运行，不是全芯完整结果、全带覆盖或0.020 nm资格。

## 2026-11-02 当前执行状态：P2 全芯 Huygens 与采样对照

- 任务仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。P0前置核查通过后，任务已完成P1几何光路阶段并进入P2；本轮不是旧B1任务，也未启动P3/P4。
- v60：OpticStudio原生400 nm、56级、五路各37个等面积芯面源点，共185个Huygens PSF；瞳128²、像面256²、像面步长0.5 μm、Normalize=False、UseCentroid=False。185/185完成、errors=0、所有数组有限，自有OpticStudio应用关闭。初步投影像元积分LSF为0.007820–0.008275 nm；该值尚非最终资格，因为瞳/像面/窗口/源点/色散差分收敛尚未全验。
- v60清单审计：564项中只有`local_run.log`与清单SHA不同，原因是终端Tee在程序写manifest后追加了最终状态行；原输出不改写。185个Huygens NPZ逐项与manifest一致。模型/代码/数据均保留。
- v61：像元积分只读脚本在读取数据前因仓库根路径少一级失败；失败回执保存在`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v61/preflight_failure.json`，未读取原始PSF、未启动OpticStudio。v62新版本修正路径并调用保留的v61审计函数。
- v62：重算固定探测器9 μm像元的中点面积积分，0.5→0.25 μm子步长对照，五路均通过任务书该项门槛：FWHM绝对变化1.20e-6至2.52e-6 nm；相对变化0.0047%至0.0316%；积分功率变化0%。v60的185/185个Huygens NPZ SHA一致；v62输出清单11项、缺失0、哈希不符0。此结论只覆盖同一0.5 μm原生Huygens图上的像元积分步长，不等于原生像面采样/窗口收敛。
- v63：基于哈希固定的v60计算引擎，仅将瞳采样128²提高到256²；模型与结果另存。185/185 Huygens场点完成、errors=0、应用关闭。五路128²→256²比较：FWHM变化2.13e-6至4.13e-6 nm（相对0.0233%–0.0521%）；原始积分功率变化0.4317%–0.4746%。均通过FWHM变化≤0.0005 nm且≤3%、功率变化≤1%的对应数值门槛。边缘采样行/列功率占比最大7.49e-5，但此项单独不足以证明窗口收敛。
- v63计算控制台出现`FRU__delta_init(): Attempt to start when running!`非致命提示；API结果errors=0、185场点完成、应用关闭。保留提示，不推断其内部原因或科学影响；须由下一轮独立复现/诊断确认是否相关。
- v64/v65/v66：对v63每根光纤边缘行/列占比最高的一个源点（共5个点）做原生Huygens像面网格/窗口试验：512²、0.25 μm（与v63同128 μm窗口）和512²、0.5 μm（256 μm扩大窗口），瞳固定256²。10/10完成、errors=0、OpticStudio应用关闭，v64 manifest32项缺失0/不符0。v65读取v63/v64共595项来源清单均匹配；其统计行按两种设置重复为10行，v66核实5对重复数据逐字段相同后归并为5个唯一源点。加密采样时同窗口积分强度差0.0000052%–0.0000755%，峰值最大差0.152%；扩大窗口后五点新增捕获强度0.3896%–0.3963%，低于1%功率变化限。v66 manifest缺失0/不符0。此为5个最差边缘场点的像面诊断，不是185点完整芯积分收敛；窗口边缘占比小不能替代窗口扩大对照。
- v64末尾也出现`FRU__delta_init(): Attempt to start when running!`，但10/10输出完成、errors=0并关闭自有应用。与v63同样保留为未解释提示。
- v67：尝试启动91节点/纤芯原生Huygens计算时使用了不含pythonnet的基础Anaconda解释器，在调用OpticStudio连接前失败；错误栈和输出已保留于`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v67/`。未产生光学场点。v67拒绝覆盖已有失败结果。
- v68：91节点/纤芯原生Huygens已于2026-11-02 20:10:11 +08完成455/455场点，errors=0，所有原生数组有限，自有OpticStudio应用关闭；五路像元积分数组5/5存在。条件为400 nm/56级、瞳256²、像面256²/0.5 μm、每纤91等面积芯点。其37点对照必须用瞳同为256²的v63，而非瞳128²的v60。
- v69：首次只读对照结果保留，但其汇总节点版本标签沿用了“v60”，实际输入SHA与比较数据为v63；新v70更正版本标记并增加固定探测器像素中心坐标校验。v69不作为最终交付引用。
- v70：仅Python只读审计v63（37点、瞳256²）对v68（91点、瞳256²），校验两份来源manifest（563/563、1373/1373实际文件匹配）、全部640个Huygens场、面积权重和固定8192²/9 μm像素坐标。输出manifest 2/2文件匹配，输入SHA匹配，五路对照齐全。五路功率变化−0.00193%至−0.00285%，像素图相对L1变化7.21%–9.77%，质心移动0.376–0.466 μm；投影FWHM变化+0.00003983/−0.00013234/+0.00023423/−0.00020033/−0.00009279 nm，最大相对变化为纤路3的2.99445%。这只是同一400 nm/56级下两种非嵌套源点规则的敏感性比较，不是严格收敛证明或全带资格。
- v71：在核实无既有OpticStudio进程后，于2026-11-02 20:20:50 +08启动181节点/纤芯的原生Huygens批次（共905场点），固定400 nm/56级、v57处方、瞳256²、像面256²/0.5 μm、9 μm像元和非归一化权重；独立代码/模型/结果目录。2026-11-02 20:23:20 +08检查continuation为6/905、errors=0、NPZ为6；Python PID 25332与其OpticStudio PID 1848仍在运行。未完成，不启动重复任务；控制台日志另存于`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71_console.log`。
- 当前P2执行：v71 181节点批次运行中；完成并审核后再决定下一项窗口/像面采样与同级次差分对照。所有结果仍是单色局部，不得用以宣告全带0.020 nm通过。
- 本轮代码及复现说明：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v60/`至`..._v71/`；对应结果/模型按版本分别保存在`work/04_results_and_datasets/`与`work/01_simulation_models/`。v60/v63/v68原生PSF、CFG、TXT、数组和模型均未清理或覆盖；v61失败及v69初次审计均保留。报告、来源和逐文件索引已同步至P2当前断点。

## 2026-11-02 协作身份更新：新建无历史 Executor（本节优先）

- 唯一任务仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`；原 Research thread `01a169a0-33d7-76f2-92bc-8b0b8b22c591` 保持不变。
- 新 Executor 由 Codex 官方 `create_thread` 新建，thread=`01a19a64-0bd6-7472-a729-713d98ce8b5d`、host=`local`，没有从 Research 或旧 Executor fork。首轮仅含任务文件路径与协作边界；真实回读 turn=`01a19a64-1224-7952-999b-5c4b690ce745`，已确认身份/断点且未运行计算。
- v43 只读复核：脚本 `audit_native_biconic.py` SHA256=`bf495ee7ee7d84ae1de08623ab98f40ff3cc86caf9441506dca95b5ca8fd9dbc`；产物报告 SHA256=`e457fff218a7af04ab8ed7b7cba0d40a81a006805f84419e36b2fbda1286a9ee`，checkpoint SHA256=`52add0358e058b08de8f3f3d36d2635a1adbdf5ace6d3bc17dc872be89bd3299`，continuation SHA256=`d12b3c2447d04a9210d8bc63356077e3e981d0e7cebd1c64529c9c4bb8211466`。结果文件记录 `errors=[]`、15/15 审计和15/15局部色散结果，应用已关闭；但每个审计位置均有物理遮挡/边界损失，400nm还有有限探测器边界损失。该输出不是物理通过。**OS进程退出码未保存在持久回执中，故标为未知；当前未见本任务或OpticStudio活动进程。**不重跑v43。
- 当前断点：按v43 continuation，完整芯原生 Huygens 与9 μm像元面积积分尚未开始；本轮协作系统修复期间不启动。之后由新 Executor 在系统修复验收后按独立请求接续，先复核最新绑定/状态哈希，再检查实际进程和产物。
- 绑定文件：`work/06_environment/codex_dual_agent/runtime/bindings/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.json`。本状态文件SHA由绑定记录锁定；更新本页需同步重绑定并保留旧回执。


# 多光纤Echelle与交叉色散棱镜任务状态

## 2026-11-02 11:30 +08：桌面Executor已接续v42失败（当前）

- 唯一任务：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。当前执行者为本桌面Executor；按2026-11-02用户整项转交要求执行，Research只读审查，不并行运行。
- 断点核实：v41完整芯面代表几何追迹输出及模型仍完整；v42审计于2026-11-02 11:23:57 +08退出，`audits=[]`、`dispersion=[]`，失败为材料索引函数收到字符串而非材料字典；v42文件与失败结果原样保留。启动前OpticStudio进程查询为空，v43代码及结果路径均不存在，没有重复活动计算。
- v43独立代码：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v43/audit_native_biconic.py`，SHA256=`bf495ee7ee7d84ae1de08623ab98f40ff3cc86caf9441506dca95b5ca8fd9dbc`；复现说明同目录。入口修复为传v41报告的`geometry.material`完整字典，并在启动前校验HERAEUS目录SHA和有效波段；Python AST静态检查通过。
- 冻结输入：v41模型SHA=`5cddb38e16768939a880338e0e88a8808af56be41ca6e750e826f19f56221ac7`；v41回放JSON SHA=`e7ba7e7eb3113a5590d02bfbd2da05e7920f69a9b99a554cab1674ea3ce90bdd`；continuation SHA=`4c670df2509ec88351977ce0254d470ed1e529fa1a307a67a5b9ce518d59977d`；config SHA=`2897a37cb3ba27d0d568d79bb4b1bc77acb62fc72ff6660a0915028f8ea2b01c`。材料`SUPRASIL_1_2A`目录当前SHA=`2a6e37450909e7ea9abf681ec9f9bf4b98e5c23950a5bbd674109fa206e002d6`，与v41记录一致，范围`0.18495–2.3259 μm`，覆盖200 nm起点。
- 本阶段只做固定结构下200/400/600 nm、完整400 μm芯面代表采样、物理面首阻挡/反射/折射/正向传播审计及工作级不变的局部色散；不是完整全带，也不是PSF/FWHM或0.020 nm资格。输出固定为`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v43/`。
- 当前执行状态以v43终端回执、`checkpoint.json`、`continuation.json`和结果JSON为准；若进程仍在运行不得重复启动。若完成或失败，再依证据继续任务书允许的下一项，不扩展到远端/GPU。

## 2026-11-02 11:26 +08：用户要求整项转交桌面Executor（优先于内部执行安排）

用户最新要求将整个阶梯光栅仿真交给 `STACK | Executor` 对话完成，唯一执行目标 thread=`01a169a0-5a23-78b1-8f42-4a0560789ec4`、host=`local`。Research停止内部计算接续，子代理已通知不再启动后续版本；交接包见 `wiki/01_Projects/Multifiber_Echelle_Zemax_HANDOFF_20261102.md`，实际派发回执另记，不预称已接收。原P0–P4执行授权和科学门槛不变，当前任务不是旧B1。

精确断点已到v42失败，不是仍在运行v41：v42原生审计于11:23:57 +08结束，材料字典接口调用传成字符串触发TypeError，audits/dispersion均为空、自有应用已关闭；11:25:30实查无本任务/Zemax进程。保留失败JSON和源码，新修复用独立版本再继续实体/定律、局部色散和完整芯原生LSF；未取得新的物理或线宽通过结论。

## 2026-11-02 11:21 +08：按用户明确指令仅恢复阶梯光栅任务

- 当前唯一任务仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。用户明确“不进行B1方案任务”，本轮不向旧B1聊天派发，不恢复其他科研任务。
- 已读取更新后的根AGENTS.md及本任务书/锚点。恢复前实查无OpticStudio/Zemax或本任务Python进程；原隔离子代理已不存在。当前唯一执行者为本Research内部 `/root/echelle_executor_resume`，已实际接收并开始只读核v41与审计代码；不是桌面 `STACK | Executor` 的旧B1 turn。
- 精确已完成断点为v41，非本页历史v38：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v41/native_biconic_replay.json`，实际完成时间 `2026-11-01T16:12:38.905377+08:00`，errors=[]，9个代表波长共用实体hash、模型保存重开hash一致。此为代表完整芯几何追迹，不是全带线宽资格。
- Research本轮独立复算5件SHA，与v41报告登记一致：入口 `6615189eb46ba8fef3272f6326ccffe2c00daf1e7f0f28eac5f3cb35a4b72796`；配置 `2897a37cb3ba27d0d568d79bb4b1bc77acb62fc72ff6660a0915028f8ea2b01c`；原生模型 `5cddb38e16768939a880338e0e88a8808af56be41ca6e750e826f19f56221ac7`；结果JSON `e7ba7e7eb3113a5590d02bfbd2da05e7920f69a9b99a554cab1674ea3ce90bdd`；continuation `4c670df2509ec88351977ce0254d470ed1e529fa1a307a67a5b9ce518d59977d`。未重新运行v41，也未逐项重审全部历史产物。
- 下一步按v41 continuation：独立v42核Biconic反射定律、实际实体首阻挡、局部色散，再做代表完整400µm芯面原生Huygens/9µm像元面积积分与LSF；失败沿已批准最多3面真实反射结构独立版本修复继续。不得把几何包络/RMS当FWHM，不把单候选失败当全方案不可能。
- 原P0–P4授权与固定目标不变：五路优先/三路备用、完整400µm圆芯、名义实际NA0.00625、单8192²/9µm固定面阵、每路200–600nm/FWHM≤0.020nm。不SSH/云/GPU/安装/采购/网页或ILS改动。尚无最终全带覆盖、衍射线宽、串扰/提取或实物资格。
- 本页以下2026-11-01运行措辞仅为历史；当前验证等级按新AGENTS：执行证据与局部数值门分开，不继续沿用旧报告L1–L4标签。

## 2026-11-01 15:08 恢复核查（覆盖下文旧运行状态，保留历史）

### 16:10 当前：正确源瞳25场点通过，三镜仍在带遮挡约束优化

v32独立有限面审计拒绝v30好像质种子（次镜挡住输入及后续镜面重穿），未做无价值原生重放；必须区分大圆包围余量导致挡光与真实所需footprint重叠。v33改为实际矩形工作footprint+12mm明示余量，代码/预筛/后续原生形状须一致，找到无首挡候选但代表几何RMS仍约125μm，不通过像质。v35新增固定姿态/偏心与v36显式物理差分/尺度继续，优化残差已有改善但未获最终资格；不以局部“success”或评估预算停止任务。v37/v38已核本机原生Biconic双曲率反射面接口、sag与反射小门，非任意多项式自由曲面，是否采用仍为候选优化。

源瞳修复有实际证据：v32发现TelecentricObjectSpace=true可使chief与NA正确，v34进一步核五芯中心+20完整芯边共25场点×7瞳样本全部通过，共同主轴不变，NA边界约.00625（误差约1.4e-10量级）。少量原生Huygens NPZ/CFG/text实际保存，400nm64/128仅接口诊断；200nm64/50μm步长严重退化为单非零点，明确不作PSF/FWHM资格。下一步为无挡光真实镜组成像继续优化/原生重放及正确采样的少量Huygens；P2–P4、完整全带0.020nm、五/三路资格仍未过。

### 15:58 当前：三镜种子待原生重放；Huygens原生瞳门未过，继续修复

- v30把几何conic求交限定到STANDARD原生sag分支，三镜代表27点最差几何RMS约1.195μm、有效比例1.0、正传播。success=false为搜索内800次函数预算耗尽，不作为整个任务停止条件；几何种子不是FWHM/全芯/衍射资格，仍待有限实体和原生重放。
- v31实际Huygens瞳探针失败并保留：虽系统ObjectSpaceNA=.00625，归一光瞳chief仍指向离轴R1母面顶点，真实chief NA约.09975且部分裁光；psf_cases=[]，已硬拒绝错误瞳下的PSF。DirectUnpol几何证据与该系统分析瞳失败分开，不相互冒称。
- Executor继续原生telecentric object/pupil shift等小验证；所有芯点chief必须保持源本地z平行，不能用瞄同一有限stop中心引入各纤中心角来替代。不得移动实际实体/缩NA，须逐field边界和权重对照DirectUnpol。此前v25全带几何及阶段清单保留，P2–P4/五路/三路/0.020nm仍未过。

### 15:53 阶段报告与清单已落盘，继续三镜成像，不是完成交付

- v25全1nm原生扫描实际终态15:47:34：4692配置、23460通道记录、544排除级次粗网格原生核，几何SHA全同，errors=[]。单OAP全场像质仍未通过；不是全带覆盖/线宽资格。
- v26重建与原生端点一致；近芯中心代表点方向RMS约1.36–1.69e-8rad、瞳约53–66mm，证据主要指向单OAP大视场离轴像差，不支持“UV数量级瞳放大”猜测。后者已被诊断否定，不作正式结论。
- 正式实验草稿`wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md`已保存，task/report与当前任务一致，明确P2–P4、五/三路、0.020nm未过。v29阶段清单`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v29/p0_p1_stage_manifest.json`封存v8–v28共194件；Research于15:52:58逐项独立复算，存在/大小/SHA全部匹配、报告快照SHA匹配。清单SHA=`d5f9d5cdaf13955781f33c2cb7f47463e59b4706be0431b19ce3321b173a7373`，task_complete=false。后续报告若更新，该封存SHA只对当时快照，不能热改清单掩盖变化。
- v27/v28三镜几何搜索仍未原生验证；Research指出必须限定STANDARD conic原生sag分支，不能利用二次曲面另一sheet。Executor正在独立v30修该约束和场映射奇偶再优化，仍按原任务最多3面真实反射及共同面阵/完整芯/NA/最终0.020nm，不以优化器success授资格。

### 15:45 当前运行：v25全带扫描390nm，单OAP全场像质已发现未过

v25已重开封存v20原生模型并核相同几何SHA，200/250/…/600nm完整400μm源面37/91面积节点和有限源NA0.00625光瞳样本已经保存原始NPZ。名义几何接受大多1.0、部分红端约0.98，但200nm像斑范围约8×6.4mm、400nm约0.05×0.04mm，表明当前单OAP camera像质不合格；像斑范围不是FWHM，未据此编造最终线宽。当前继续其有几何价值的1nm固定全带扫描，15:45断点已至390nm、14250条配置/通道覆盖记录、errors=[]。不是已通过全带资格。

下一步v26以少量代表点核真实系统物方NA/stop/field、归一光瞳与DirectUnpol角度一致性、C后/棱镜前后/Camera的瞳与方向，区分准直失配、棱镜非对称放大与单镜全场像差；不得直接在已失败的单镜上启动昂贵全带PSF。允许按原任务书最多3面真实反射camera全局联合优化，所有波长/级次共用固定镜组和探测器。当前v25原生进程正常，不重复启动，不把旧缓存跨不同几何冒用为最终结果。

### 15:40 当前：v20/v21代表主光线实体通过、v24离面光栅门通过；继续有限源/瞳与全带

- v19找到固定conical预筛候选；v20原生模型`.../multifiber_echelle_zemax_20261101_v20/native_conical_echelle_fixed_finite_prisms.zmx`实际保存，Research独立模型SHA匹配=`54c098a8ed95af2c63d1ab8c0c5e8e57ea423a6d1e4b04293407d54372682e8e`。27配置固定实体SHA一致=`eaa699207ae476492a0631cd149afa4588ae66345f03785ff0ecca0da1e03a37`。
- v21只读物理审计：45/45工作级五芯中心chief真实到同一固定面阵，无首阻挡；首失光前1445段定律最大误差2.122e-12rad，最小正向参数43.186mm。非工作级面阵边界失光按首阻挡计lost。这只支持代表主光线，不是完整芯/瞳/全带/LSF通过。
- v21独立conical小fixture因负初始厚度/输入参考坐标误用失败保留，不能与v20真实端点审计混同。v23改正实际原生运行后JSON布尔序列化失败；独立v24修序列化，六例零/正负一及-55/-56/-57级全部通过，原生模型/JSON存在。未把未落盘结果当通过。
- 当前Executor正在独立v25准备完整400μm芯面/NA0.00625有限源/瞳P1代表批，随后1nm与级次边界全带。Huygens接口已查本机元数据，必须导出实际物方NA/stop/field和直接物理光线边界对照，不能使用默认EPD冒充源NA；后续PSF/像元积分/0.020nm尚未取得资格。仍本地持续执行，无旧B1串线或云/GPU操作。

### 15:35 当前断点：v18仍挡入射束，v19离面光栅小验证继续

v18快速布局搜索将正传播最小参数修至约10.82mm，但仍有90条工作主光线碰撞。原因是近Littrow入/出束几何轴仅约1.7°分离，P1在两束未充分分开时挡住入射准直束；不只改棱镜厚度可以解决。Executor正在v19检验光栅槽向离面入射候选（约10°），在原任务允许离面分离变量/固定结构范围内优化；不修改源NA/芯面、腔beta、焦长、面阵或最终0.020nm目标。须先原生conical光栅方向对照与实体筛查，实际m/光栅角按真实向量求，不沿用平面级次公式当最终分配。当前任务未停止、未进旧B1、未取得最终谱仪资格。

### 15:32 当前断点：v16原生、v17实体审计未过，v18几何修复继续

v15遇wrapper参数签名错误保留；v16独立修复后原生小批无errors、实体哈希一致。v17读取真实原生数组，已导出`surface_table.csv`、`physical_segment_laws.csv`、`physical_collisions.csv`、`geometry_audit.json`及原生光线端点布局图；查出P1棱镜与上游/内部光路碰撞、部分蓝端负传播。工作级碰撞记录117，不能凭终点错误码0放行。当前Executor沿v18修复首棱镜位置/实厚及后续间距，先几何筛查后原生复核。对于非工作级/已被截光的光线，要求在首阻挡终止、记损失，不以虚延续计有效光功率；不要求所有非工作级都到探测器。原全谱/PSF/0.020nm资格尚未取得，任务在正确身份下持续执行。

### 15:27 原生P1首个固定模型已完成小批，正在修实体布局

- v13已保存完整原生模型`work/01_simulation_models/multifiber_echelle_zemax_20261101_v13/native_fixed_echelle_three_finite_prisms_single_OAP_camera.zmx`，登记SHA=`b9b5089f13d207e597334257efbdf68118109de8307969ef3530d9bbdc24411e`。9波长×5候选级次×5芯中心逐12物理面追迹，运行无errors；45配置实体几何SHA一致=`c93170b2e1569bd8f972ab5b28f81745423535a211d468eb4d1e319a6e1b5ffb`，不是逐级次挪镜/挪面阵。
- v13实际发现裁光，不能授全带格式资格。v14只读转换到共同探测器坐标，9波长工作级主光线跨度约21.45×50.48mm，建议一次共同平移约(10.7254,18.2277)mm；主光线不能替代有限芯/瞳响应。
- 实体审查进一步发现C离轴50mm的入射锥可能与C→grating路径上的光栅实体交叉；camera距P3为240mm小于350mm焦长，回程可能穿过P3。Executor正在独立v15修正固定布局：C离轴150mm并调整固定姿态保留relay中心出射方向，camera后移到距P3约600mm；焦长、源NA、完整芯、单面阵、0.020nm目标不变。先原生小批/实体相交/反射与正传播，再完整1nm与级次边界，不把v13运行成功当物理通过。

### 15:21 当前运行/下一步（覆盖旧“下一步”）

v10中继诊断已经完成并保存断点；实际入口SHA绑定的正确ID/旧B1拒绝测试补存`..._v10/identity_guard_test.json`，科学输出前后未变，pass=true。有限采样名义接受均1.0、完整边界像宽约40.00–40.21μm，不称连续穷尽无截光；高NA61方向欠采样留作未通过项。v11方向搜索把同波长不同级次间隔作为代理，不作资格，保留结果。v12改用相同光栅角的相邻级次不同波长搜索，得到启发候选，但不是原生结构/全带格式通过。当前Executor继续构建独立v13原生固定中继＋准直＋Echelle＋三棱镜＋真实成像镜及共同面阵；下一项是三波长小批核坐标/传播，再1nm和级次边界全带扫描/谱迹相撞检查。不得每级次移动实体或把该方向种子宣布通过。

### 15:14 实际接续记录

- 无历史Executor已实际保存并运行v8/v9，不只口头接收。v8材料审计确认MISC/F_SILICA目录下限0.210μm、CAF2下限0.230μm，拒绝外推200nm；选用已有HERAEUS/SUPRASIL_1_2A条目，目录范围0.18495–2.3259μm，保留完整条目和目录SHA。
- v8创建自己的原生有限棱镜及两抛物面中继，成功返回但坐标换算小测试未过，结果/模型保留。v9将GetGlobalMatrix输出统一到surface0参考后，单棱镜200/400/600nm方向与独立Snell计算误差约1.25e-16/5.55e-17/1.67e-16rad，局部测试通过；这不是整个谱仪资格。
- v9完整芯面抽样中继约0.1倍、中心距约80μm，尚未授中继通过。Research指出源锥必须正交旋转、源面须垂直主轴，另需显式完整边界与真实曲面遮挡；Executor正在独立v10补充，不沿用初步接受100%为最终无截光结论。
- v9入口显式SHA锁定本地v8辅助实现；依赖并未丢失。下一步保持相同TASK_ID，从严格源面/源锥/有限口径检查接续P1全带格式，不能因单棱镜通过停止或换回旧B1。

- 当前任务仍为`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`，批准P0–P4，不是旧B1 P0。
- 第二次旧Executor turn `01a195d5-ceb4-78c3-99a9-b12922e07d3e`已completed/error=null、会话idle；压缩事件`01a195de-0338-76d1-a9fa-7be9ec0d85c6`后再次改做旧B1 P0并错误停止。没有证据表明是额度/排队停止。旧B1新增复核结果保留，但不计本任务进度。
- 15:08本地实查无OpticStudio/Zemax进程。原生光栅v6于14:47:46–14:47:54成功运行：6例全部通过，追迹/渐晕码为0；实际入口SHA与身份测试登记SHA均为`cf7f98ee37c1f71b3bfbf7d1cf14a85e974c3a01938a18bc4cd0444126203ecc`。配置SHA=`02476539ad422d70f06c0a5ed11efd0b9e9be0e5e57f8ee8a946442a225e5db6`。
- 已核结果：`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v6/p0_native_grating_trace.json`，SHA=`cd310cc1274c3689798d7d60580e875b6f503bbe4fb2a8e0497bc35e3d2ac5e0`；模型`work/01_simulation_models/multifiber_echelle_zemax_20261101_v6/p0_native_reflective_grating_79lpm.zmx`，输出登记SHA=`6e0e1c965bf1e2fa4bcdbe6807a6a76b159b5a218f872094e06cd82c5f9408c0`（独立模型哈希复核仍需执行）。仅此小测试具有局部数值一致性证据，不代表P0整体或全谱资格。
- v7目录是未执行复制件，配置/输出根仍指向v6，不可直接运行覆盖v6。下一步使用独立新版本做单棱镜/200nm材料适用性/完整400μm芯面反射中继，再接原任务后续阶段。
- 执行方式调整：不向反复串线的旧聊天第三次发长纠正消息。确认其idle后，本Research在当前任务内部启用无历史聊天的独立Executor子代理`/root/echelle_executor_isolated`，单一执行写入，不创建用户侧新聊天，不运行第二份计算。主Agent维护协调状态/索引，子代理写本任务代码/模型/结果/实验报告。
- 原因边界：入口ID检查确实能拒绝错配置，却不能阻止助手不调用入口、转读旧任务并作错误最终回复；不称已经修复桌面压缩实现。恢复后须核实际输出任务号与阶段，不仅核口头接收。

下列条目为14:39及以前历史记录，凡称“尚无原生测试”或“新turn运行中”均不再代表当前事实。

- TASK_ID：`TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- REPORT_ID：`REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`。
- 当前阶段/状态：2026-11-01确认前一turn因任务身份串线错误结束；14:39:39 +08新纠正turn `01a195d5-ceb4-78c3-99a9-b12922e07d3e`已active/inProgress，明确回复当前为Echelle而非旧B1，并实际读取专用恢复入口/状态/任务书与现有v1断点。正在恢复与身份检查，尚无光谱/原生正式模型资格。不是旧B1/Receiver任务的续算。
- 目标：Zemax原生有限口径多光纤光谱仪，五路400 μm芯面优先、三路备用，每路同曝光全200–600 nm，最终提取后FWHM≤0.020 nm；分开判通道分离/衍射/覆盖/接受功率/物理效率边界。
- 当前允许修改/运行：本任务书约定的独立work代码/配置/原生模型/结果和wiki报告/状态/索引；本地Zemax＋现有Python的P0–P4与必要修复/优化。保留历史，不热改运行版本，不安装/采购/SSH/云/GPU，不恢复旧任务或修改网页/ILS。
- 任务书：`wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md`。
- 已完成：读AGENTS/项目入口/旧B1状态与多通道调研；核Ansys官方线密度单位、多配置、衍射相位与效率边界；编写P0–P4分阶段方案、输入、参数种子、门槛和交付要求。
- 已批准假设：实际出纤NA0.00625仅概念主案，非真实纤维实测；完整400 μm芯面约0.1倍缩像；NA0.02/0.10/0.22代表波长接受对照；单块8192²/9 μm/73.728 mm名义面阵，不是已确认产品；三棱镜/真实反射镜组须优化，不是完成设计。
- 用户最新授权：2026-11-01“三项都可以，按照执行，出现问题自行纠正，直到得到结果验证目标”。五路优先、三路备用、0.020 nm不放宽；允许本任务范围内自主修复并沿阶段继续，不因任意修复机会/版本/计算块上限停止。若固定目标与物理条件冲突，须证据化说明，不靠修改目标求通过。
- 已实际保存/核查：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/`有6个代码/配置/说明文件；同名结果v1有API/表面目录/样例审计及日志6件。API许可探针通过，task/report正确。配置、许可JSON、待运行光栅入口SHA已由Research核对，见问题页。
- 未完成：新任务原生光栅小测试/正式模型、五路几何/衍射/全谱提取、高NA对照与manifest；不能把已保存`run_native_grating_p0.py`当追迹已运行。CaF2目录200 nm有效范围问题仍待依据化解决，不是本次错误停止理由。
- 计划代码/模型/结果：`work/02_analysis_code/multifiber_echelle_zemax_20261101_v1/`、`work/01_simulation_models/multifiber_echelle_zemax_20261101_v1/`、`work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v1/`；修复保留独立版本。
- 计划报告：`wiki/04_Experiments/Multifiber_Echelle_Zemax_20261101.md`，目前未创建结果报告。
- 验证等级：仅方案/资料核查，无本任务Zemax L2或L3；手算是设计量级，不是通过结论。
- 风险/禁止：不能把400 μm改点源、把低NA当实测、每级次重新摆镜/调焦、所有级次各分100%能量、借归一化隐去裁光；不执行旧B1未授权阶段，不上云/采购/安装，不改网页/ILS，不启动新预约。
- 派发前实查：既有`STACK | Executor`（thread `01a169a0-5a23-78b1-8f42-4a0560789ec4`，local）最后turn `01a1812a-4d93-70f2-a635-845a1dce899c`为completed，内容是旧B1 P1封存；列表状态notLoaded，不称本任务已启动。另一个`STACK | Executor (2)`为active，不向其重复派发或干预。当前未见OpticStudio进程及本任务代码/结果版本目录。
- 派发/接收：2026-11-01 14:28:44 +08向上述既有Executor实际发送一次；14:28:51回读会话active、新turn `01a195cb-d0b0-70d3-85b0-078375e30978` inProgress/error=null。只证明本任务进入执行turn，尚无原生仿真或资格结果。详细Research回执：`wiki/01_Projects/Multifiber_Echelle_Zemax_Dispatch_20261101.md`。
- 唯一恢复入口：`wiki/01_Projects/Multifiber_Echelle_Zemax_EXECUTION_ANCHOR.md`。问题审计：`wiki/06_Issues/Echelle_Executor_Task_Mismatch_20261101.md`。上下文恢复、阶段转换、结束前必须核TASK_ID/REPORT_ID和结果命名空间，不允许旧B1 P0的停等条件覆盖本任务P0–P4授权。
- 下一步：确认停止后向原Executor单次发送纠正续行；先读恢复入口/精确状态/任务书，保留v1并新版本实现入口身份硬校验（正确ID通过、旧B1 ID拒绝），再从光栅小测试与材料有效范围核查继续。已有许可/目录检查不无故重跑，按本任务P0–P4继续，不以旧结果停止。

- 纠正接收回执：单次纠正消息已送达，新turn=`01a195d5-ceb4-78c3-99a9-b12922e07d3e`，startedAt=`1793515179`，inProgress/error=null；其首条明确列出本TASK_ID/REPORT_ID，并已执行读取恢复入口及v1文件的本地命令。身份硬校验实现/测试仍待实际文件与结果，不仅凭此回复称防错已自动生效。


## 2026-11-03 Python independent validation checkpoint: handoff / all-order geometry / tilted RS node samples

- 任务身份仍为 `TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01` / `REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01`，绑定固定v57候选模型；v41几何结果不用于本结论。未完成200–600nm最终验收。OpticStudio进程未操作。
- v57实际倾斜探测面直接RS单源节点profile：f5/m61/365.5nm，node1与node19同物理探测器线。node1的512×4096和1024×8192 FWHM分别0.068486748254和0.068486748252nm；node19的512×4096与1024×8192均0.07312763522nm。跨芯node1/node19差0.004640887nm，大于0.001nm目标收敛限。此为两处单源线型诊断，非像元积分、非整芯、非全带；两节点临时非相干合成0.13191643nm不得称整芯。
- 保存node19高采样结果：`.../v57_fullcore_direct_RS_line_v3_fullwindow/nr1024_nphi8192/node_19.npz` SHA256 `6E054FFF9AE8960FF1CBDC15D50316E7E18A4878E2BE9EC250EF92D2131193A8`；对应聚合JSON SHA `5756CB07BE55A67DFA554F1D9ABCCD61EDB42B9C717B72C8029FE50E502DCB73`，节点列表仅[1,19]。
- 739个已存0.25nm交接括区均直接重追midpoint和两端；354个midpoint落在有效阵列，385个不在，左右端点状态对已存状态0 mismatch；739个状态变化区间均二分9次，最终区间宽0.00048828125nm。top50 margin位置±0.5nm/0.025nm直接细扫，最小仍f5/m60/365.5nm、0.22189195px，变化0。最大midpoint margin对左右端点线性插值偏离0.5532500mm（200.125nm/m110）；线性插值不是误差界。摘要：`.../v57_handoff_midpoint_top50_fine_recheck_v1/summary.json` SHA `42F5BEE22376744073736BC797ACAF8B29C47C412631D4A31FB257C51B9BC33F`。
- all-order逐点几何：在2,663个fiber-λ采样点（739括区左右/中点、200–220nm每0.125nm、top50 margin λ）对m37–111直追，共199,725条。任意级次几何并集无采样缺口；best-any-order margin最低f1 567.76px分别f1 567.763、f2 596.535、f3 624.053、f4 650.328、f5 675.365px（200nm/m111）。原始JSON SHA `AC7DD95439CC2E80590770DF64E19A2312509A0A542D9227BC6D2E267736F22C`；摘要SHA `A9006D6E8FEFF2F566B4CC9275D7ED69241A69EE8FAE956F91BD3D56788DBEB6`。仅几何best-case并集，不含order效率、真实赋阶、芯/NA、连续波长证明或机械实体。
- 进一步将直接全阶追迹筛选到schedule中branch-segment的candidate orders：2,663/2,663采样点无几何gap；summary SHA `833FA075CA22F808D0C8FD9BBEFC298866AA130E87C84DAF1C2D32A34A66276D`。这继承中心线0.25nm段划分，仍非真实order效率/工作谱通量PASS。
- 局部像元面积积分v2：f5/m61/365.5nm，node1的3×3像元小窗总功率3×3→5×5子像元面积采样变化−0.02184%；最大单像元差按窗峰值功率归一为6.0186%，边缘弱像元仍未收敛。PID 19008 BelowNormal仍计算node19；结果目录 `.../v57_pixel_area_patch_v2/`。这是3×3局部像素诊断，非±450µm提取。v1 NameError失败保留在独立目录。
- ±450µm跨色散窗仍仅为候选工程规则，任务书未规定该窗或阶间等权；不得把规则当作正式固定提取。下一阶段按parent指令对source-core+NA方向重点候选直追，另对峰/半高/翼点nsub3/5/7/9加密；需要随后全芯、全带LSF收敛。


## v57 LSF estimator discrepancy audit (2026-11-03)

Saved `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_lsf_sampling_definition_audit_v1/README.md`. Direct sampled detector-line FWHM (nodes 1/19: 0.06848675/0.07312764 nm) and 1D interpolated 9 µm bin averages (n=9: 0.09983261/0.10536558 nm) differ by 0.03135/0.03224 nm. These are not equivalent estimators: the latter is not 2D global-pixel square-area plus fixed cross-strip extraction. Both remain diagnostic-only pending common-coordinate/raw-intensity reconciliation. Source+NA handoff/edge screen v1 is running PID 28500 BelowNormal; at latest check 150/9369 groups and 20,192 rays checkpointed. Pixel samplepoint nsub3/5/7/9 runner PID 26780 remains BelowNormal; node1 peak and left-half anchors through nsub9, right-half nsub3 are complete. Overall coverage and final LSF remain incomplete.

Node1 representative pixel area convergence partial summary: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_pixel_area_samplepoints_v1/node01_partial_summary.json` (SHA256 `863008A72807281A5D42B2ED125A25B2DB63AAC6C37C6AC19485C10E01CF6419`). Five target pixels have nsub3/5/7/9 area integrals; 5→9 changes are peak −0.1003%, left/right half +0.0572/+0.1086%, left/right wing +0.0170/+0.0819%. This is single-pixel quadrature convergence only; no extracted FWHM.

LSF discrepancy diagnosis: the >0.03 nm FWHM shift comes from half-height crossing selection on oscillatory profiles. Node1 raw left nearest crossing +107.96 µm then +9.31, −18.04, −58.75, −86.91 µm; after 9 µm linear bin nsub3/9, the selected crossing changes to −61.36/−61.81 µm while right crossing stays ~+481.5 µm. Node19 raw +17.47 µm shifts to −157.22/−157.48 µm. Pixel-center offsets <4 µm are too small to explain this. See `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_lsf_sampling_definition_audit_v1/half_crossing_oscillation_audit.json` (SHA256 `73D4906ECAE43B256B326803FF53D183C262CB9FDDA60569F02182B0467F45A5`). This remains diagnostic; both FWHM estimators are unqualified until the fixed 2D pixel/cross-strip extraction is defined and applied.

Pixel area samplepoint run completed normally (PID 26780 exited, stderr empty): `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_pixel_area_samplepoints_v1/nr512_nphi4096/summary.json` SHA256 `DD4D9B675A5728B1942C4D1EEB19243A77758AD1764C69DDF5A04F10A2F73BC7`. Both node1/node19 have five global active-pixel targets (peak, left/right half, left/right wing), each direct tilted-plane RS integrated by midpoint subgrids nsub3/5/7/9. Node1 5→9 power deltas: −0.1003%, +0.0572%, +0.1086%, +0.0170%, +0.0819%; node19: −0.2068%, −0.0455%, −0.1316%, −0.1623%, −0.0227%. These are individual pixel-area convergence metrics; no 2D line extraction/FWHM is produced. Raw line anchors are 0.06848675/0.07312764nm; fit holdout OPD p95≈1.2e−6nm, max≈2.16e−6nm.

Taskbook constraint update: P2 final FWHM numerical stability must be ≤0.0005 nm and ≤3% (stricter than a generic 0.001 nm target). P4 condition A requires a frozen ideal working-order wavelength assignment calibrated independently; condition B is a pressure image with all reachable orders having nonzero weight. The prepared 2 nm source-core/NA branch-candidate geometry screen is neither condition A nor B and cannot replace the physical order map or efficiency weights. Separate these evidence layers in outputs.

Live stage (2026-11-03): risk-only v57 source-core/NA handoff/edge screen PID 28500 and full-band 2nm branch-candidate geometry screen PID 4784 are running BelowNormal in separate result directories with separate stdout/stderr and checkpoints. Fullband script SHA256 `642342C28935063A8D8E4130FAE40EEEA03FC01D51622D3C8B7EE599921FA852`; JSONL append/atomic-checkpoint design. Neither screen is acceptance evidence or P4 condition A/B.


## Python验证支路更新（2026-11-03）

- 目标仍是固定v57系统独立判断200–600 nm全带接收和最终提取FWHM≤0.020 nm；当前锚点只测F5/365.5 nm/m61，不能代表全带或相邻级融合。
- 新代码v4：work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4.py，SHA256 C52F330D5FFE80AB326E34431C8F676C8AF4B158DBEB80EDDCCF667BB5AEABB8；复现说明同目录REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v4.md。实际倾斜探测面直RS，37芯点强度非相干叠加，9µm像元3×3高斯面积积分，固定global detector ROI / dispersion-bin提取。目标波长从0.125nm中心线PCHIP校准网格中排除并直追作为留点。
- 低采样版本失败/限制：v1右半高索引错误，失败文件保留；v2六点PCHIP目标留点偏差153.278µm、11² ROI未包左半高，明确invalid；v3完成37点但15² ROI边缘功率24.1%，FWHM无效，校准留点偏差0.391µm。均不得用于FWHM判断。
- 当前运行：PID5732，BelowNormal，v4以NR32×NPHI64/31×31 ROI/像元3×3运行，逐节点checkpoint/log位于work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v4/f5_365.5nm_m61_nr32_np64_p31_s3/；启动估时约35–40分钟，尚无结果。
- 仍需：扩窗至边缘能量/双侧半高合格，瞳/像素/窗口/芯面节点至少两级独立收敛，固定提取规则和相邻级；全带覆盖筛查完成后对handoff/低余量加密；实体BODIES仍缺失。v4仅候选工程提取，不能称任务书规定/验收通过。


## 倾斜面直RS全芯像元锚点续记（2026-11-03）

- v5（32×64瞳/51×51/像元3×3）37/37节点完成：result SHA256 7C489CECD13A89A896ED74974A0603A0BCEA45D87CE1D1AD7FAF242C172BFA6C；checkpoint AA6F75B1E3CFC5BBB69CC441822461F2476806E9B0C94560D4FF081D1C5E0336。51² ROI边缘功率7.462%，提取峰+178.94µm，半高−230.34/+220.21µm，FWHM 450.548µm / 5442.76µm·nm⁻¹ = 0.08278nm。边缘功率未收敛，FWHM只作窗敏感诊断，不作FAIL。
- v6代码SHA256 0A42837A4FE82740685D4C63A7A4951CDF3D9CC5B539358C78B2F3D152095440；静态编译通过。PID23808 BelowNormal运行中，32×64瞳/101×101固定ROI/像元sub3，输出work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/。保持同一传感器原点和0.125nm标定；不按PSF重新居中。
- 仍缺瞳积分加密、像元sub3→5、窗口边缘能量下降和完整芯面采样误差；本次仅F5/m61/365.5单支路，不代表融合结果或全带通过。


## 全带几何并集快照（2026-11-03）

- fullband 2nm runner完成2239/2239分支记录；独立聚合器v2重算2239/2239、1005/1005 fiber-λ组合。有限37芯点×16内部NA方向下，按各芯点逐方向对任务调度候选级次mask做union，最低采样接收率1.0、0个离散gap；最差单级支路接受率0.5。输入JSONL SHA256 34C07805F5CD5EB3652EB656657189879FD9CF38EA8620C968728F1ECAB1B527；聚合v2 summary SHA256 28927553F6F04A6156E329F3E47F19D1A20C14CE2F63682172D11FCAA572CF0D。
- 这只证明候选branch schedule的有限样点clear-aperture/detector几何并集，不是P4 condition A/B，不含效率/真实order power、连续NA边界或机械实体遮挡。候选级次区间不等同物理级次指派。
- 独立NA全带风险筛查仍在跑：handoff/edge PID28500，exact rho=1边界PID23024；范围分别约9369组，逐版本checkpoint/stdout已保存。


## 2026-11-03 v77 OpticStudio吞吐微基准完成

- 本阶段只做400 nm/order56五路中心场Huygens吞吐测量，不代表181节点全芯面或全带。v77串行5/5、337.2 s、0.889点/min；并行A/B各5/5，637.6/624.6 s；双实例合计10点/637.6 s=0.941点/min。表观总吞吐比约1.06×，但核数分配阶段和机器负载不匹配，不能判断并行加速收益。公平比较需同核数与近似负载的单实例基线。
- CPU证据仅为运行中快照：serial约710.875 CPU秒；A/B约920.52/880.58 CPU秒（当时各4/5点），均不是退出终值，不报告精确CPU秒/点。
- 三批continuation均5场、errors=[]、OpticStudio关闭；Huygens/像元数组及局部色散/LSF条目通过文件/数组核验。关闭阶段stdout有FRU__delta_init警告，根因未知；作为非致命警告保留。原始manifest未改，新`complete_run_manifest_final.json`哈希复核无差异。
- 详见`wiki/04_Experiments/OpticStudio_Parallel_Huygens_Throughput_20261103.md`。每版代码目录含`REPRODUCTION_FINAL_ADDENDUM.md`；每版结果目录含`complete_run_manifest_final.json`。原v71/v72/v75不覆盖。
- 仅给出了全带逐样本全芯面Huygens暴力方案的量级情景，不是全带实际耗时预测或已完成结果；应先几何筛查，再分支代表点和交接/低余量PSF点，利用独立验证点驱动自适应加密。
- 验证边界：局部文件/执行L1；并行数值收益无公平对照，未授L2；全带覆盖与最终FWHM≤0.020 nm仍由独立Python全带验收和后续物理验证决定。


## 2026-11-03 v6 101² ROI完成与后续

- v6 101×101 ROI/NR32×NPHI64/sub3全芯37/37节点完成。结果：边缘功率3.8968%；固定映射峰−198.754µm，半高−454.172/+446.930µm，表观宽901.102µm，交点靠近±454.5µm ROI边界，明确属于截断诊断，不能作为有效FWHM或PASS/FAIL。
- 结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p101_s3/result.json` SHA256 `FBA046AB2208D72C8EEA57374182F01E8ADF6084392C6DD9E80444E8ACC2CAA4`；checkpoint SHA256 `1BC04CA2A1FA7144A2EA85016D74E65A99F329BAF34E6172D4270281FEC25823`。复现附记 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fullcore_direct_tilted_RS_extract_v6_p101_checkpoint.md`。
- 已另起固定中心同样NR32×64/sub3的201×201 ROI run，PID 21408，独立输出 `.../f5_365.5nm_m61_nr32_np64_p201_s3/`；只有ROI边缘能量和双侧半高满足后，才固定ROI做瞳积分加密对照。
- 总任务仍未完成：本单点仅F5/365.5nm/m61，提取算子为候选工程口径，缺邻级合成/实际效率/实体遮挡和全带衍射最坏点。


## v6 p201与ROI嵌套审计（2026-11-03）

- p201同中心/同标定完成37/37节点。加权边缘像元功率1.9675%；峰+503.864µm；半高−903.889/+898.185µm，均在ROI边界±904.5µm附近；表观1802.075µm（约0.3311nm）受截窗严重影响，明确无效，不作LSF/FWHM结论。结果SHA `58D535AD98B5FA9637870B752CF0177E14BCB13737A0347EBCC93A94FE210CEB`，checkpoint SHA `6820CA1283A20C0096351BE289E5B42B19505FF71B55508EB2792E98739CEE24`。
- p101/p201中心重叠区审计37点逐像素强度完全一致，max relative peak error=0；p101区域仅占p201 map总积分均值25.2032%（每点25.1346%–25.2932%），p201扩窗新增74.7968%。审计输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_overlap_audit_v1/result.json`，SHA `0D6CCFE97ADC6B6CB2773C809CED92F128501271BDA6680A394762D1DF675B53`；脚本SHA `F48EF8639306470492F2BE381FFFADBE67C333563F7567C081F4E49D73B8CE78`。
- 判据来源校正：任务书P2/§6要求数值加密后总接受功率变化≤1%，但未规定“最外像元边缘功率≤1%”。本工作将边缘能量≤1%作为保守诊断门槛，并非任务书明文；扩窗总功率差另需比较。
- 继续运行p401同中心，PID27076 BelowNormal，独立目录 `.../f5_365.5nm_m61_nr32_np64_p401_s3/`。


## 2026-11-03 续核：chunk一致性、ROI投影和主NA角向筛查

- **目标未完成**：仍需独立验证完整200–600nm覆盖与固定提取后最差FWHM；本节不是验收结论。
- **活动计算**：PID27076继续运行v6 p401，NR32×NPHI64/sub3、固定传感器中心，约node_06/37；不触碰活动runner/checkpoint。PID26332启动主NA=0.00625交接/端点/低余量rho×phi直接几何筛查，已记录30/1492组；文件在`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_angular_refine_v1/`。
- **有限角度规则**：4个等面积半径层×16方位（ρ约0.354/0.612/0.791/0.935；方位步长22.5°），另报ρ=1×32方位边界（步长11.25°）。739个handoff bracket宽均0.25nm，当前runner计算两端；须追加中点/局部bisect，并在状态变化/低余量区加密角度。没有导数界时不能写成连续NA保证。
- **窗口审计**：p101/p201共同中心101×101像元逐点bitwise一致。色散列固定在101列时，改变横向条带31/51/101/151/201行所得宽度约904.01/904.72/904.74/904.30/904.20µm；但是边缘行功率仍0.98–6.61%，累计功率无平台。原方窗101/201 profile宽度901.10/1802.07µm半高靠窗边，必须标为window-censored invalid。任务书§P3规定窗口/波长解由独立标定冻结，未给cross-dispersion aperture数值。
- **小样性能核验**：RS image-query block 16/32/64重算node_01 26个固定像素，与现存p401 map最大相对误差2.05e−16，耗时0.0444/0.0448/0.0428s；只支持该子集分块一致性。
- **关键文件**：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fullcore_chunk_consistency_v1.py`、`audit_v57_roi_profile_projection_v1.py`、`v57_primary_na_handoff_angular_refine_v1.py`；对应REPRODUCTION文件与result/checkpoint分别留在代码/结果目录。结果SHA：chunk `511ABEA007D030BCE916D541DCD30F102C1AA07FC294B09A731837449A154663`；ROI `5EDF411AC45AD405E14BA73F1947199385BFC5478AB47534BA201B82E8FCDC64`。
- **已知限制/待办**：当前NA几何仅候选order、有限源/方向采样、clear apertures，BODIES={}，无效率/衍射；stress NA缺口仅适用压力场景，主NA仍须密集rho×phi确认。需完成handoff中点/自适应，候选提取算子独立标定冻结与留点测试，以及实际有限芯PSF、面阵裁切和全带LSF加密。

- 补充stress NA审计：两套既存screen的105 gap key完全一致且只见于NA0.02/0.10/0.22压力场景。主案NA0.00625有限采样未见candidate-union gap；压力场景首损分布与数值已汇总在`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_stress_na_loss_summary_v1/summary.json`，SHA `2A2104AE67CFC306FF0EEF5C5D7807D5F9CF979551C9465AE975B28CDD875B14`。不可据此判主案PASS/FAIL；BODIES={}且无效率。

- **新增中点/嵌套角层**：PID13100运行独立v2，处理唯一722组fiber/0.125nm交接中点；8等面积ρ层×32方位，方位角/ρ=1边界角嵌套于v1，径向中点独立加密（非嵌套）。输出目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_midpoints_angular_refine_v2/`。仍需查状态变换/低余量局部四分/角加密；不具连续界。


## 2026-11-03 主NA局部v3父子采样器准备

- 目标仍未完成；全带几何接收与完整仪器固定提取FWHM均未达验收。
- v1、v2仍在运行；最近checkpoint分别约240/1492和40/722组。不能据此冻结最终全带最不利点。
- 新增 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3.py` 与同目录复现说明。v3将v1/v2采样方向作为父集，并在`u=rho²`与方位方向插入子点；rho=1单独处理；另设独立holdout。
- 已完成静态编译与网格集合检查：v1/v2父点均完整包含；四组disk area weights和为1。v3追迹尚未启动；critical group清单要等v1/v2的候选低余量/边缘/handoff数据推进后再冻结。
- v3运行前核查PID与输入checkpoint哈希，避免同输出并发。该结果即使完成仍只是有限NA角方向几何筛查，不含实体遮挡、级次效率和衍射。


## 2026-11-03 detector margin单位审计与v3修正

- 查明v1/v2/原始v3脚本把`margin_mm`乘1000后又除以以mm表示的9µm像元距，故旧`edge_margin_px`绝对值放大1000倍。不得直接引用旧字段/`minimum_margin_px`。由保存的`detector_xy_mm`计算`margin_mm=36.864-max(abs(x),abs(y))`，再以0.009mm/px换算。状态符号与余量排序不变。
- v1/v2单位审计快照：v1 607组、v2 178组；旧/正确比值精确1000，状态/坐标不匹配0，有限角候选union均为1.0。正确最小candidate-union余量v1=69.15885px、v2=124.27683px。快照byte数与SHA见`v57_margin_units_audit_v1/summary.json`；由于runner仍追加输入，需在后续checkpoint重做完整快照审计。
- 坐标换算复核：`lam_nm/1000`为nm→µm，符合`trace_path(...lam_um...)`；探测器XY和半宽均mm；像元距0.009mm；图像网格的mm↔µm操作有明确单位。除margin外，所查v1/v2/v3坐标链未发现同类×1000错误。BODIES为空，因此body_collision的长探针当前不执行有效实体判定。
- 原v3 pilot（f1/200.0nm/full37）旧margin字段失效但坐标和状态有效；corrected aggregation：v1/v2/v3/holdout有限点接受率均1.0；rho1最小margin由v2父62.47658px降至v3子61.91126px，holdout最小66.31811px。此为单一端点局部筛查，不是连续角或全带证明。原输出/哈希保留，相关目录新增MARGIN_UNIT_ERRATUM.md。
- 新增`v57_primary_na_local_nested_v3_marginfix.py`以独立输出目录重跑pilot和后续critical点，PID8120 BelowNormal运行中；不改动活动v1/v2脚本/结果。
- 单位审计代码`audit_v57_margin_units_v1.py`与复现说明已加入代码索引。summary SHA `3EF407D3D815774EC433D11050EE7147D923D1FC907850D735D77BFBCBEA2037`；审计脚本SHA `A34D34BBABE923CB3141790955ADC70F9B42A011A28252421F61D5A6B7A99873`；v3 corrected runner SHA `1DC31A388F0EEDCFFDBC4D7E052AAFD70F0655AC8F97F366CBEDA809CA4D5FB0`。


## 2026-11-03 extraction calibration window proposal

- Taskbook P3 specifies independent calibration/frozen window and wavelength solution but no numeric cross-dispersion width. Added `wiki/01_Projects/MULTIFIBER_ECHELLE_FIXED_EXTRACTION_RULE_V1.md` as a **candidate engineering rule**, not taskbook mandate.
- Candidate: per fiber/order branch, independent isolated calibration lines; monotonic PCHIP dispersion map + 2D trace; choose smallest fixed branch half-width meeting ≥99% calibration-response capture and P3/P4 cross-talk ≤1e−3 at each calibration λ/core node; full pixel-area overlap weighting; fixed partition-of-unity in order-overlap wavelengths; independent 2.5nm midpoints and 0.125nm handoff/worst-margin holdouts. The 99% capture and width search grid are proposed engineering criteria only.
- Existing p101/p201 sensitivity scan cannot freeze a number: widths31/51/101/151/201 rows capture7.72/12.74/25.20/37.69/50.17% of the cropped p201 power, and dispersion half crossings remain near the ±454.5µm crop edge. Thus ±450µm remains unvalidated; full-response calibration/crosstalk maps are needed before the operator can be frozen. Do not use test truth to tune it.
- Current v6 p401 0.125nm PCHIP calibration remains an implementation scaffold and is still running at node12/37; it does not yet produce a full-sensor extraction calibration.


## Corrected local nested v3 pilot result (2026-11-03)

- Completed one independent pilot group: fiber1, 200.0nm band edge, full37 source nodes, assigned order111. Corrected runner PID8120 is absent; checkpoint records 1/1 group and JSONL contains one result row. Child process exit code/stderr were not captured because the hidden process was launched without redirection; there is no reported error file, and the full completion checkpoint/result persisted.
- Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix/groups.jsonl` SHA `7D570B049E8B3CB9D9D9EB89E10CCFBB7804084F757660CA7C6948648397D120`; sampling points SHA `F11EE869BB475961B472F563AD03F98694031D12368865DFDEA80C84FAF74986`; checkpoint SHA `3E020A44A52D1E0827B7080F09C0B3DA54AB43AA03E387A0E52D59721F5BB8E5`.
- Candidate-order finite-sample acceptance was 100% for each: v1 parent (64 interior dirs/source), v2 parent (256), nested child (1600), independent holdout (1664), rho=1 parent v1 (32), rho=1 parent v2 (64), rho=1 child (128). Corrected minimum detector margins in px were respectively 98.603, 80.423, 71.311, 66.318, 62.684, 62.477, 61.911.
- Direct recomputation at common parent directions yielded zero state changes and zero margin deltas (same ray repeated); this is an implementation consistency check, not an angular error bound. Independent holdout is still finite sampling. This one wavelength/fiber group is not continuous-NA, fullband, efficiency, obstruction or final extraction evidence.


## 2026-11-03 主NA v3 多组nested复核启动

- 从截至启动时已持久化的v1/v2 JSONL快照直接选取8组critical候选，不等待活动runner结束；分支当前仍以200–200.125nm低端样点为主，快照增长后需另选交接/最小margin代表点复核。选择顺序含f1/f2 band edge、handoff/最低margin及f3候选；详细选择原因和每组坐标margin写在运行结果。
- 新建独立runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_local_nested_v3_marginfix_multigroup.py`，只将marginfix版本输出目录改为 `.../v57_primary_na_local_nested_v3_marginfix_multigroup/`；输入v1/v2保持只读。Python语法编译通过，SHA `CFF7BF063C0354F40146047844BE4FB07D3AE98E1849910F13CD15362D9075C6`。复现说明SHA `77E8FF2792AAB068661984505721907AB7688F98618B1354A3616BEBCFCB0528`。
- PID16828已以BelowNormal启动，参数 `--limit 8`；stdout/stderr独立落在新结果目录。启动后约数秒CPU、工作集约396MiB；尚无组结果/checkpoint落盘，不能报告完成或ETA。
- 仍活动的既有任务不得重启：v1约750/1492，v2约230/722，p401约13/37；以当前磁盘checkpoint为准再次确认。v3多组仅检验局部有限角度、候选级次的几何接受和margin父子变化；不构成全带覆盖/连续NA/实体遮挡/效率/衍射判定。


## 2026-11-03 11:05Z进度复核（v1/v2实际checkpoint）

- v1 checkpoint/report末行均到910/1492组，last_key=[4,202.0,sentinel5]，累计约2164s；v1 JSONL约296MB、stdout last line一致。v2 checkpoint/report末行均到300/722组，last_key=[3,210.875,sentinel5]，累计约1888s；v2 JSONL约260MB、stdout last line一致。两者仍活动，快照输入哈希随追加变化；旧margin像素字段错误仍适用，不直接读作正确margin。
- p401 PID27076仍活动，checkpoint已到node14/37；PID26332(v1)、PID13100(v2)及PID16828(v3 multigroup)均存活，BelowNormal。未停止/重启任何进程。
- v3 multigroup PID16828累计CPU约262s、RSS约180MiB；`sampling_points.json`已写，SHA `F11EE869BB475961B472F563AD03F98694031D12368865DFDEA80C84FAF74986`；groups.jsonl=0行，checkpoint尚未生成，stderr为空。组内无中间日志，必须等首组结束后才有进度回执。
- 按代码量级，首个f1/200nm/full37组约为37节点×3个候选order（assigned及±1）×各采样集约3808条射线，约42万次`trace_path`；当前组级串行实现不可热改。由于该工作与v1/v2/p401共用CPU，暂不另开并行副本。
- v1已见端点与handoff跨度接近200–600nm，但为跨波段多组v3下一批需按fiber×端/交接/最低margin分层，而非继续集中200nm。等待首组落盘后先复核父子/holdout及margin差，再从刷新后的快照独立选批。


## 2026-11-03 v3 multigroup首批两组checkpoint

- PID16828已完成2/8组（组2文件尾行/更新后checkpoint一致），仍BelowNormal运行；已完成组暂为`[fiber1,200.0nm,full37]`与`[fiber1,200.0nm,sentinel5]`，均order111。组1逐字节等同已完成pilot的JSONL结果行，属重复实现复核，不计为新临界位置；组2为同波长5节点边界/交接补充，也不是波段扩展证据。
- 两组已排定order的candidate-union有限采样v1/v2/nested-child/holdout均100%落阵；组1各集合最小margin(px)：98.603/80.423/71.311/66.318；rho1 v1/v2/child=62.684/62.477/61.911。组2分别105.101/86.999/77.955/72.969；rho1=69.335/69.159/68.581。
- 父/子共同样点组1共15,392项、组2共2,080项，最大及平均|delta margin|=0px，state flip=0；这只复核同一父点的代码一致性。独立重算样点`margin_px=(36.864-max(|x_mm|,|y_mm|))/0.009`与记录值逐项一致。组2有限样点不是新波长位置。
- 多组结果目前仅覆盖fiber1/200nm；组3–8预选仍会偏向低端。该批完成后，下一批必须重新读取v1/v2刷新快照，按5纤、200/600nm两端、各handoff、修正后的最小margin分层挑选，明确标识重复行和新critical组；不以首批局部结果判全带覆盖。
- v3最新JSONL/checkpoint和SHA以每组checkpoint的`jsonl_sha256_current`为准；不在活动追加写入时对全文件做哈希。


## 2026-11-03 可复现分层候选selector

- 新增 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_v3_stratified_selector_v1.py`，先取活动v1/v2文件长度，读取该字节前缀、舍弃末尾未完整行并对完整prefix计算SHA；由detector XY mm重算正确margin。每纤选择两端full37、四个100nm分箱handoff最低margin、full37 minimum_margin点；同key合并原因。
- 已完成语法编译及一次纯候选整理（非追迹）：Python3.12.4，manifest共21项。v1固定prefix 330,498,530B/1,018完整行/SHA `840B1B9BAE2EC14DAC9E2AD0A6B6D660F12568CBD8B12AB8B05197885AE1EFA3`；v2 296,821,793B/334行/SHA `B951220A83CDE564C5197E9EF9B554C94D75EC67C660C6723580F74D0272373C`。选择manifest SHA `199341B73333A3DAB1693D58F31BA2FE309F913573D8BFB4FE0E14E944145A63`，脚本SHA `BADA515AEF53AD00467C3966A995D48751647C009757812BA0F3CDCE4A193527`。
- 该快照只见纤路1–3完整200/600nm端点，纤路4仅到200.25nm高端尚无600nm，纤路5两端均缺；manifest明确 `complete_five_fiber_two_edge_coverage=false`。handoff按100nm可用分箱产生候选，但v1/v2 handoff多数为sentinel5，后续全芯检查需在新runner中显式提升为37芯源点。待输入扫描包含全部5纤端点后重新运行生成最终批次；保留本partial manifest作历史快照。


## 2026-11-03 stratified selector覆盖率分母修正

- 只读审查发现selector v1仅在存在detector_xy_mm时才append accepted，可能遗漏孔径前失光方向；selector v2修正分母但以`-Infinity`编码无margin，不符合标准JSON。两版代码/manifest均保留作诊断，不用于最终选点判断。
- 新建selector v3及独立输出目录，输入由selector v1 manifest冻结的byte prefixes复跑并核SHA。每个node-direction均计入candidate-order union覆盖率分母；无任何候选级到达探测器的方向作为拒收并计数，无margin在JSON中写null。
- v3严格解析manifest通过：21组候选；本前缀有fiber1–3的200/600nm band edges，fiber4缺600nm，fiber5缺200/600nm；完整五纤双端覆盖false。手动handoff source_mode可能为sentinel5，后续full-core runner须提升为37面积源节点。selector不运行新追迹。脚本SHA `2A5C1D3D3383C4BF0393F9E71D7EC80E5467AD450148DC0D94B9B1D0AEB55556`，manifest SHA `86B3A9AD89BF9D271B959273A76B953118465A03C8E62F012D449B90180C6390`。


## 2026-11-03 v3多组实时checkpoint更新至4/8

- 以实时checkpoint/JSONL为准，PID16828当前完成4/8组，last_key=[2,200.0,sentinel5]；核验组1–4均为200nm低端。每组candidate assigned-order finite sample coverage在v1/v2/child/holdout及rho=1各层均100%。rho1 child最小正确margin：f1 full37 61.911px、f1 sentinel5 68.581px、f2 full37 104.262px、f2 sentinel5 110.686px。父子共同样点每组状态翻转0、margin变化max=0。组1是已有pilot逐字节复现；组2–4仅增加同端点/纤路/源样式核对，不提供新的谱段handoff证据。
- 后续预选组仍来自启动时v1/v2低端快照；完成这一批后必须用增长后的固定prefix重跑selector v3或新版本，目标选五纤低/高端、多波段handoff和修正最小margin。当前partial manifest报告f4缺600nm、f5缺两端，保持不完整标记。


## 2026-11-03 v3低端λ半步holdout进展

- PID16828 checkpoint当前5/8，新增`[fiber1,200.125nm,full37]`, order111。assigned-order finite acceptance：nested child、独立holdout、rho1 child均1.0；正确最小margin分别126.393、121.561、117.259px；共同父点对照Δmargin=0、state flips=0。
- 与f1/200.000nm同order的组1相比，λ+0.125nm时这三层最小margin分别增加55.082/55.243/55.347px，有限网格状态不变。该比较仅是低端相邻点几何灵敏度，不给出连续λ/NA误差界。
- 当前8组仍集中低端；完成后从刷新prefix制作新selector manifest，按可用f1–4高段/handoff/最小余量选择部分批次；fiber5和更高端缺口继续明确保留。


## 2026-11-03 后续跨波段selector/runner准备

- 从实际v1角色计数发现，lowest-margin记录角色为`top50_minimum`而非`minimum_margin`。selector v3未把其纳入；新selector v4已按真实role名补上，输出隔离目录，静态编译通过。待当前8组完成后对更新prefix运行，输出新的byte-prefix SHA绑定manifest；不会覆盖v3 partial manifest。
- 新建高段runner `v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py`。它按manifest prefix SHA恢复原group，不重复首批已完成key，将sentinel5条目显式提升到v60 37个芯面积节点，验证area weight和为1；高段600nm端点与400–600nm handoff优先。静态编译及对v3旧partial manifest的无trace装载测试通过，现有f1–f3有9个400–600nm候选，全部提升至37节点。尚未启动追迹；等当前8组结束后，运行selector v4并立即启动可用f1–f4高段批次，f5/端点未覆盖项保留。
- selector v4 SHA `1D368F115049DB702D5F8FA3018A134687F4D5BA9DDAB2A29ED8E8E0BB7CF184`；高段runner SHA `1F8D8CB818B5A3C584BF3793A18870807D6F114E5369C6FCBA21483A88BE6BC4`。


## 2026-11-03 v3完成与高波段full37批次启动

- v3 multigroup首批已完成8/8，`groups.jsonl`共8行，SHA256 `d4771ee3c374b33d58c225c4554cec6baa7d881b15e6b7844a73ac42d0ebc61b`；该批只含fiber1–3、200–200.125nm低端样本，含与pilot重复的f1@200nm/full37，不构成跨波段覆盖证据。root独立核对的4个full37组assigned schedule order均为m=111，有限方向/芯点样本均落阵；最小assigned-order margin为61.911px。其余order存在阵外样本，结果仅限assigned order与本批局部样本。
- selector v4固定prefix生成32个选择项，manifest SHA256 `06CF99D05FCA9D3617B7875EC5A61618D3E2ABF138B46F1F4674759BED346F52`。f1–4含200/600nm端点；f5仅覆盖200nm端，缺f5@600nm。规则包括各100nm区间低margin handoff及top50 minimum候选。该清单仍是有限样本几何筛选，不含连续NA界、衍射级效率、衍射或实体遮挡。
- highband runner `v57_primary_na_local_nested_v3_marginfix_stratified_highband_v1.py`（SHA256 `1F8D8CB818B5A3C584BF3793A18870807D6F114E5369C6FCBA21483A88BE6BC4`）已用manifest、fibers1–4、λ≥400nm、limit16在独立目录启动，PID 10156，BelowNormal。首个checkpoint尚待写入；启动后观测CPU约21.72s、RSS约94MB，stderr空。
- 同时旧进程仍运行且未重启：v1 PID26332、v2 PID13100、p401 PID27076；检查时CPU分别约3185/2917/4762s，RSS约64/66/249MB，均BelowNormal。
- 下一步检查highband首组及checkpoint、运行稳定性和峰值内存；复核v1/v2/p401最新checkpoint。保持有限几何筛查、局部波段样本与完整波段验收结论严格区分。


## 2026-11-03 highband首组计算中与RS进度

- PID10156 highband runner继续运行，最新CPU约109.6s、工作集约99MB、BelowNormal；`sampling_points.json`已写入659,057B，stdout/stderr为空，groups.jsonl仍0B，首组trace尚未落盘，无错误输出。
- 同时读取到v1=1420/1492、v2=480/722；p401目录已含node_19.npz、checkpoint更新至11:24:36（19/37），PID27076仍运行。所有活动任务均未停止或重启。


## 2026-11-03 全带角度runner更新

- v1 angular scan正常完成1492组并退出；最终summary SHA256 `AA6BFD8C6F5B17BFADBB62081E3AE6658BDEDB5A8905B2C5EEF161CB6C245CD7`，groups JSONL SHA256 `675BA4299DFF5927FBCD2ED136CB5D108628A25A305C9C448CD94FDFA629CB16`。
- v2推进至500/722；p401仍持久化19/37节点。highband PID10156约199 CPU秒/141MB，groups.jsonl尚未提交首组、stdout/stderr为空。


## 2026-11-03 selector v5与fiber5补充批次

- 独立复算v1最终文件：groups.jsonl 1492行，SHA256 `675BA4299DFF5927FBCD2ED136CB5D108628A25A305C9C448CD94FDFA629CB16`；stderr空，stdout终行报告summary SHA256 `AA6BFD8C6F5B17BFADBB62081E3AE6658BDEDB5A8905B2C5EEF161CB6C245CD7`。
- selector v5基于v1完整1492行与运行中v2冻结前缀512行生成35组，五纤200nm/600nm端点均存在；v2 prefix SHA `1F647EECE5CDFD7BF4A462CFF90F709B9DE270088620EAEDC3996CDE1ACFD38B`，v5 manifest SHA256 `1AF1097CF8DD87E98DD3DEAA128930843D1CD1EFC1C4B7DAFD3405CF863CB434`。该完整端点标记仅指有限候选样本清单，并非物理全带覆盖。
- 因v4 highband批次只含fiber1–4，另建f5-v2 runner与目录并启动PID24680 BelowNormal。注意当前命令`--min-wavelength 400`只选中v5的4个≥400nm组（494.5/510/598.5/600nm）；v5完整清单的f5共7组，另有200/201.75/398.75nm三项。当前批完成后以同目录`--min-wavelength 0`恢复，利用已完成key过滤补做剩余三组；stdout/stderr使用另一组文件名。启动时CPU约2s、RSS约128MB，首组checkpoint待写。
- v4 highband PID10156继续使用v4 manifest独立运行，不与f5-v2共享输出。v2和p401仍运行，均未重启。


## 2026-11-03 highband与fiber5首批checkpoint

- v4 highband runner已完成第1/16组 `[fiber1,600nm,full37]`；JSONL SHA256 `3F60FEF980AC25C4604F61DB06118B2C41BE948F254D59F8327462DBF4FF04EA`。assigned order m=37，37芯节点上v1/v2/nested/holdout/rho1 finite direction样点接受率均100%；最小correct margin分别1209.696/1207.749/1206.919/1206.491/1206.106px，共同父子方向state flips=0、Δmargin=0。仅为f1@600nm、assigned m37、BODIES={}的有限样点clear-aperture检查。PID10156继续运行。
- v5选择清单明确要求独立补做f5组；f5-v2 PID24680已启动，优先级BelowNormal，输出另存，无首组checkpoint时仍以进程资源与空日志监控。v5 manifest及f5 runner哈希见前节/索引。


## 2026-11-03 分辨率提取状态核验

- `physics_and_signal_definition.md` §3–4给出候选工程定义：由独立几何标定中心轨迹、逐纤/级次固定矩形cross-dispersion窗、9µm像元面积积分、以校准点90%包围能量定W，并在波段中点/交接独立留出验证。该窗口宽度W尚无数值、未生成冻结manifest，也未有该算子下的held-out FWHM结果；不得称为任务书已冻结的数值窗。
- 当前PID27076的p401为f5/365.5nm/m61的401×401局部2D pixel-area RS诊断，约20/37芯节点；其ROI投影FWHM不等同固定cross-strip提取LSF，不纳入≤0.020nm验收。目前没有单独运行的P3-compliant固定提取作业。
- 后续可复现步骤：从独立校准集像素图确定W及每阶像素-λ映射，冻结规则/窗口/权重与版本；在未参与标定的波长及交接两侧留点验证；然后对完整芯/目标谱段图按同一固定算子提取并做独立收敛。


## 2026-11-03 f5高端首组与selector范围修正

- v5 manifest的f5含7组，但runner过滤已按代码核实：当前PID24680使用`--min-wavelength 400`仅运行4组（494.5/510/598.5/600nm），不含200/201.75/398.75nm。首组[f5,600nm,full37]已完成1/4；结果SHA256 `0B41A420495037EA111C1772A9482B4AEA59B84507D7CF502A37D3A983C23819`，assigned m37上37节点全部有限方向样本在阵；rho1 child最小margin 1215.280px，父子共有点state flips=0、Δmargin=0。当前4组结束后须使用`--min-wavelength 0`、新stdout/stderr文件名续跑剩余三组。
- v4 highband当前2/16；v2 600/722；p401 21/37。PID10156、24680、13100、27076均仍BelowNormal运行。


## 2026-11-03 固定提取首个response pilot启动

- 为满足P3固定提取规则，新增校准点清单：schedule branch segments对应5纤×5个名义端/内部标定点共25条fiber-λ记录；当前schedule合并handoff生成1478个左右侧order点及794个独立中点/名义区间holdout。manifest SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`。该清单尚未生成响应，也不构成验收。
- 首个响应pilot已启动：f5/400nm/m56，37等面积源点，9µm像元，3×3像素面积积分，固定101² ROI，pupil propagation 64×128，独立脚本`v57_fixed_aperture_calibration_response_v1.py` SHA256 `5C3435CC50E7E660C77575596D370DAB61C4E9636590DB91CF7EC6FB347B857D`，PID17240 BelowNormal；首节点仍计算中。pilot只用于响应窗开发，不用于冻结W/FWHM阈值。
- 固定提取规则仍候选：校准响应计算cross-dispersion固定窗W的90%能量宽度；随后固定W和分支像素-λ映射，用标准区间中点与handoff中点留出检验；最终最差响应点按P2网格/像元/源面积误差加密。当前正式冻结W和P3提取FWHM仍未完成。


## 2026-11-03 fixed-aperture calibration pilot first checkpoint

- PID17240 的 f5/400nm/m56 pilot 已完成第1/37源节点，单节点耗时127.5s，进程仍运行。checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v1/f5_400nm_m56_nr64_np128_p101_s3/checkpoint.json` SHA256 `609CF9018F5606D26C9B99830B3B45154DCB7925D6B1D483D77077EE913BFC23`；node_01.npz SHA256 `5A46A606E99A3551D9B7281555AD92915583F0870BD746F3AE2BAC8EADDA7D3B`。
- node1仅诊断值：投影FWHM 6.10188µm，101×101 ROI边缘功率比3.7801%，OPD拟合留出P95 1.24e-6nm。ROI边缘能量偏高，且只有单芯节点；这些数值不用于冻结W、最终提取或分辨率判定。等待完整37节点非相干图后，先扩大cross-dispersion ROI检查能量闭合，再计算W90候选。
- 该pilot的W定义仍为候选工程规则；校准响应计划清单含25名义fiber-λ记录、1478个handoff侧记录、794个留出记录，不等于这些响应已经运行。highband/v5 f5/v2/p401均继续运行；当前固定提取分支只有PID17240。


## 2026-11-03 fixed-aperture wide-window v2 started

- node1的101² ROI在cross-dispersion上下边各约0.995%/0.975%能量，合计约1.97%，不足以冻结90%能量窗W。保留v1数据不变。
- 新增独立v2 direct-RS全芯响应，f5/400nm/m56、64×128 pupil、201²固定ROI、9µm像元3×3积分、37个等面积芯源节点，PID21112 BelowNormal。输出目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/`，代码SHA256 `0A762BB9B51F91A663E6837CA14EBE44314171F562F2FD761AD008EFBAE072F6`，逐节点checkpoint。待完整图核验W90截断及像元/瞳收敛；若201²边缘仍显著，继续扩窗。该响应仍是候选标定，不是冻结W、held-out验收或FWHM PASS/FAIL。

- 已另存参数化calibration-response v3 runner，支持逐个manifest键指定fiber/λ/order并输出独立结果目录；SHA256 `49DC44008BCE071BEA18F579D0793608C75174BF2C2E21FC2A1689FC691B9B29`，语法通过，尚未运行。等宽窗v2结果后按标定计划选首批多波长响应，留出点仍不得用于调W。


### v1 pilot node1–3 diagnostic (不作为分辨率结论)

- `checkpoint.json`截至2026-11-03当前为3/37，SHA256 `610607BEAB8EF1BD48426A92B964660A2132189652119C0665CD0CE658703149`。node1/2的局部投影宽度分别6.10188µm、约1.32µm；node3为null，reason=`missing_or_reversed_half_crossing`。三节点ROI edge fraction约3.76–3.83%。node3 profile无有效双侧半高交点，明确保留为invalid，不忽略也不据此判FWHM。
- W90应从完整二维pixel-area响应按cross-dispersion距离累加能量确定；上述沿色散投影FWHM不能用于推导W。201² v2仍在运行且尚无首节点checkpoint。


### 固定提取runner运行快照

- 2026-11-03复核：v1 PID17240仍运行，checkpoint停留3/37（最新checkpoint 11:47:27，SHA `610607BEAB8EF1BD48426A92B964660A2132189652119C0665CD0CE658703149`），CPU累计约393s且持续增加、RSS约85MiB、stderr空；节点4尚未产生新checkpoint，可能是单组较慢，未重启。
- 宽窗v2 PID21112仍运行，CPU累计约196s且持续增加、RSS约94MiB、stderr空，未写首节点checkpoint；保留当前作业等待，不重复启动。预计因201²像元数约为101²的4倍，首节点耗时明显长于v1，继续观察是否按节点落盘。


### v1 pilot checkpoint nodes 1–4

- 2026-11-03 checkpoint到4/37（11:50:34），SHA256 `9FF42949296B112F740252039D260DF372F392B4964FB74F28EF4224AC81E3CC`；node4.npz SHA256 `EAC9B2E81E15D6025DC57C7FA7460F6E50062CB2BEC4338858BFFA71517175A9`。ROI edge仍约3.8%。沿色散投影宽度在芯节点间差异极大：node1/2约6.10/1.32µm，node3无有效交点，node4约0.1685µm；均为101² ROI诊断值，不作分辨率验收，保存所有原始图与invalid profile。
- PID17240 CPU约445s仍推进；宽窗v2 PID21112 CPU约253s、RSS约92MiB且仍无首节点结果，进程健康继续运行。

- v1 pilot后续checkpoint到5/37，SHA256 `BE7A199453F8E2EF022A2BAF923927F83A701411B6A158531C4ABB30467858DE`；node1–5局部投影FWHM约0.1685–6.10µm，node3无交点，ROI边界均约3.8%。这些明显受投影分箱/非固定提取影响，仅保留作诊断。


## 2026-11-03 handoff angular refinement v2 complete

- PID13100正常退出；summary/checkpoint均记录722/722。nested finite angular grid candidate-order union：interior与rho1组缺口均0，minimum union fraction均1.0。summary SHA256 `2BA6EF88F5BED69A6E79D078603CD5256EEA6CA8B8740C827DC99D942A6DEA41`；checkpoint SHA256 `41F52136D017F5AED1A8949ED316E19FA8FAA1E0FA2C0842FD2E45EDD1B76838`；groups.jsonl SHA256 `DA8CD6BC149DF30879229680A6797721ADD657F3D157AFDC1313552C03C9E084`。
- 结果限定：200–600nm handoff midpoint、主NA、有限nested interior/rho1方向样点、candidate-order union。不能推出连续NA、整芯全带/branch物理效率或遮挡通过。JSONL约618MB；高峰内存由末尾`read_text().splitlines()`全量聚合造成，脚本自然退出后释放；后续聚合应流式。


## 2026-11-03 handoff angular v1/v2 margin audit correction

- 新增audit v1 summary被标invalid并保留：它误用了handoff JSONL内legacy `edge_margin_px`，得出约141,776px/124,276px，因单位1000×错误而物理不可能；说明见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v1/INVALIDATION.md`。所有工作报告不得引用audit v1 summary。
- audit v2由`detector_xy_mm`与±36.864mm有效阵列边界独立重算，正确换算`margin_px=(36.864−max(|x_mm|,|y_mm|))/0.009`。摘要SHA256 `C737D67B204B08E9F10C1F373B08410A567B12F2621C63C4BA67F6E36CE89135`；代码`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2.py` SHA256 `0C2C6A05A7ACA3299C842E33ACD40A63F3992CE004D0F3E655A3ED500C474859`。
- v2 722组 corrected finite-grid candidate union最低margin：interior 141.77690px、rho1 124.27683px，有限grid接受率均1.0。和v1在同波长同五个sentinel源节点仅4个组匹配（f1–4@200.125nm）；interior min-margin差−17.671/−17.215/−16.766/−16.324px。rho1精确共享射线640条，翻转0，最大margin差5.93e−11px、最大XY差5.33e−13mm，属于计算重复一致性。v1/v2内部径向节点集合不嵌套，因此前述interior差异只是独立网格敏感性。两批handoff中点/有限NA网格均不能给连续λ或NA误差界。
- v3 marginfix、highband/f5 runner公式已核对为`margin/PITCH`（单位mm除以0.009mm/px），此处单位正确；原始handoff v1/v2 JSONL未被改写。


## 2026-11-03 margin pairing erratum and true nested v3 run

- 对v1/v2 `groups.jsonl`重新逐行抽取完整key `(fiber, wavelength_nm, source_mode)`：v1=1492、v2=722，精确交集=0。audit-v2中的`same_fiber_wavelength_keys=4`仅是忽略source_mode后的fiber/λ匹配，不是同一任务组；据此生成的v1→v2配对Δmargin不得作为level/convergence evidence。保留audit原件，补充说明见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_handoff_v1_v2_margin_comparison_audit_v2/KEY_MATCH_ERRATUM.md`。
- 原v1/v2 `edge_margin_px`字段仍统一标invalid（误差因子1000）；有效数组余量只从detector_xy_mm按`(36.864−max(|x_mm|,|y_mm|))/0.009`派生。audit-v2的v2绝对finite-grid aggregate重算坐标仍可作为v2条件性摘要；无同key配对故不形成v1/v2收敛误差。
- 新增真实嵌套runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3.py`，SHA256 `6FC6F493A963F95C521BC3805A69C8DCE3D324D12D85794DE0089CB6B7FF146D`；复现说明 `REPRODUCTION_v57_primary_na_handoff_true_nested_v3.md` SHA256 `F1F4AEB909FC1F45627B09D1C81449E0EB97199C7262039D34B5938C5E353A09`。先通过`--validate-only`：722冻结任务、v1 1492/v2 722输入索引；23×64=1472 child interior方向含v1父点64、v2父点256；rho=1 child128含v1 32/v2 64；父坐标索引断言和rho² Voronoi面积权重和为1均通过。验证输出`.../v57_primary_na_handoff_true_nested_v3/validate.log` SHA256 `BA68587E96B9393A089F4316AA658E791E5CF42D2E36E3B5D8E69A6FC39A8AF0`。
- 真nested runner PID9424、BelowNormal，输出独立目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_primary_na_handoff_true_nested_v3/`，逐组追加并fsync，五组一checkpoint，流式summary；已完成2组，JSONL逐行fsync可恢复；尚未到5组checkpoint阈值，后续以JSONL与进程事实更新。网格有限，不足以证明连续NA/λ；无实体遮挡/级效率/衍射，不能PASS。
- 本轮同时活动：PID27076 v6 full-core ROI诊断、PID10156 highband、PID17240 aperture v1、PID21112 aperture v2；PID24680复查时已退出。不得误报已完成其批次，需核checkpoint/summary。

### nested v3首两组与进程核验

- PID9424仍BelowNormal运行；已落盘2/722组：[1,200.125,sentinel5]、[1,201.875,sentinel5]，groups.jsonl SHA256 6E6729188FFFBD818E266A571E18404276E71710A508DAF4FEB28C004B75DF88（按最新文件再次核验）。第1组对v2同key重算4800条父方向射线，state flips=0，正确margin差最大8.50e−11px、XY差最大8.95e−13mm。第1组所有5个sentinel节点在assigned m111有限网格全入阵；child interior/rho1最小margin 141.557/123.756px，独立holdout interior/rho1最小margin 166.405/123.950px。只限该点有限方向几何。
- child area-weight sum浮点残差量级约6e−15；raw接收计数明确为100%。输出fraction字段会出现1+约6e−15，不作物理超100%解释，后续统一摘要按整数接收计数并将浮点值clip/normalize到[0,1]。
- 实时进程核查：PID27076 v6 p401 checkpoint [1..26]/37（SHA256 7A0B995D33F4137BA52741883934E54E7ADED2BDAB32A8A8EA1F50DA7F74833E）；PID10156 highband 8组（groups SHA256 AD8A948A9528C14A50313E3FFDD7F7D29D1205B2758D7CCCE17D1C364824E3B6）；PID17240 aperture v1 nodes1–10（checkpoint SHA256 3AF23C2D41916D139E3CA954C6F07458A9DBEB4D7F5A126921C008F1834A731B）；PID21112 aperture v2 nodes1–2（checkpoint SHA256 D3D3E75467D3F995AF7460FCDCF37641D5A8E84C41BFB1920BB45E74687591F7）。PID24680已退出，f5-high目录现存4行groups JSONL SHA256 6CF0775F164214040E9BE432288C0126A4E577BF056415330A786866A5694C01、checkpoint SHA256 497C5D6D178896E0FE3C43BBDCE58EB13CEABB0DC054218326653433A0F48DFE；应在该runner原summary/exit artifact复核后才标完成。


## 2026-11-03 all-order full-core 2 nm scan started

- 新增并启动独立runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1.py`，SHA256 `2AB76DAF8CB85CC3093A6522F801B570CB23573D1CDC738F6F4053533B5F4BF3`；复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_allorder_fullcore_primaryNA_2nm_v1.md`，SHA256 `9552AD083B6919039FD310C493FAF2DACA5621788CB58C11DA5A7E2DD712DDAD`。
- 新输出目录 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/`，PID5452、BelowNormal。任务集合为5纤×201个2nm波长点×75阶(m37–111)=75,375个order样本，37芯面积节点×16个主NA角方向，总44,622,000条射线。精确键(fiber, λ, m)复用已有candidate full-core scan 2,239行，剩余样本直接追迹；已用独立smoke目录完成3行/1,776射线试跑。
- 当前首checkpoint为2,275/75,375行、1,346,800条射线、约30.8s计算、当前f1@200nm/m72；JSONL SHA256 `D24851BC8A3A984F87739E103D1CD5C51DB271BD903954911AD6EE71D338918E`。按新行约0.86s/样本粗估全批余时约17.5h；受当前多进程竞争影响，此为线性外推而非保证。
- 该分支扩展到全部75阶是几何可达性筛查，不是任务书条件A真实分配或条件B效率图；16角有限网格不能证明连续NA，2nm点不能证明连续波长；`BODIES={}`，仍不包含棱镜/光栅支架及探测器包装实体、衍射效率、衍射PSF/提取LSF。将先识别有限网格风险点，再对handoff、边缘、最小余量及状态快速变化点做full37和嵌套角度加密/独立留点。
- 真nested v3目前为5/722，仍是sentinel5预筛；父点回放只用于实现一致性，验收对比须另按v2 parent和v3 child raw重新计算union接受数、corrected min margin及变化，边缘余量仅由detector_xy_mm按`(36.864−max(|x|,|y|))/0.009`计算。


### 2026-11-03 all-order scan live checkpoint update

- PID5452仍活、BelowNormal、stderr空；已完成2,500/75,375个order样本（seed候选行2,239 + 新算261），累计1,480,000条射线；当前推进到f1@206nm/m80。新算速度约1.74 order样本/s，余下约11.6h仅为近期线性估计。逐order JSONL SHA256 `5FD39C6E35A3CD0FF9699AB297B1E7FF0BF2627AD4CDE7EBAB51EA655B6130ED`。
- 全量扫描复用的旧候选数据只按完整(fiber, wavelength, order)键读取；原候选输入未改写。run目标仍是全部m37–111几何screen，阶段输出按fiber-λ合并不同阶的finite-grid mask，整数方向计数与面积加权比例应分开报告。
- PID9424 true-nested预筛当前JSONL 9/722组，末组f1@209.375nm sentinel5，SHA256 `60DF261047CE6EA075671731AEC73EC652575D9AEA3A8121A85ACEEE886A6ACB`；它仍不是full37收敛批次。
- v1-v3 common-node audit新版本`v57_primary_na_handoff_v1_v3_common_nodes_audit_v2.py` SHA256 `BDF6D5EB71AD4589268483C300A6C455B807B45C119176F00D9A6E87F532B9DA`，当前v3前缀的summary SHA256 `7720BF49A397D4424C21B816AB9B26FBCCDCBDCC624349F45C489A634A9CDA57`；仅匹配f1@200.125nm同λ组，仍有source_mode full37/sentinel5差异，精确完整key交集0。


### 2026-11-03 all-order margin erratum and v16 body binding audit

- 保留运行中的全阶v1脚本与输出不改；确认其`min_edge_margin_px`字段混入上游表面clear-aperture margin（mm）与探测器边缘margin（px），不能用于排序或误差界。二值`accepted_direction_mask_hex`依据`state == in_array`形成，未受单位字段影响。erratum位于`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/GEOMETRY_MARGIN_ERRATUM.md`。后续应通过新的逐射线detector XY追迹独立版本计算真实面阵余量，并将clear-aperture局部mm单列。
- 只读比较v16 body huls和v57处方：v16 finite body文件SHA256 `2B2E0A8C641291DF1C7C2FC26A07C53B3FDC2AA40589AED27847566363FBDE73`，v57绑定处方表来源SHA按审计JSON记录；同名9个面直接位置差约445.9–896.8mm，单个v16→v57最小二乘刚体变换仍RMS残差327.189mm、最大604.502mm。故v16三棱镜 hull 不可作为v57实际遮挡体移植。v57只提供P1/P2/P3入/出界面姿态与清口，缺真实棱镜实体外形/厚度、支架和装配姿态；物理遮挡仍为明确未建模限制。
- 审计代码`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v16_bodies_vs_v57_binding_v1.py` SHA256 `AF06D827EC74FAC7D3FA99353CC4B94F5F39F6E9DAE28DF667634F1A28E851C5`；复现说明同目录`REPRODUCTION_audit_v16_bodies_vs_v57_binding_v1.md` SHA256 `337AA76BB3AAF2C3503EBA00A2D8E7DDA6FAAE8DFF7D80101517FBBA98BB7F12`；summary `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v16_body_binding_audit_v1/summary.json` SHA256 `1B1B1A4A4EC753CA93ED436AC21AF0CE1D7A6E6B63D1AF99EBFCC38EC74DC14E`。


### 2026-11-03 live checkpoint and v57 identity audit

- 实时检查未停止任何任务：PID5452 all-order 2nm全阶runner checkpoint 3,250/75,375 order样本、1,924,000/44,622,000 ray traces，当前f1@228nm/m47；checkpoint SHA256 `0b88e748619e3541…`，逐行文件仍追加。stderr为空。旧`min_edge_margin_px`已确认混合mm/px，字段禁用；接受bitmask仍为状态字段。
- 固定孔径校准响应仍未完成：PID17240 v1已14/37芯节点（elapsed约2804s），节点11投影FWHM为空、node12约13.00µm、node13约0.285µm、node14约12.68µm，响应节点间变化大且ROI边缘功率仍约3.87%；该分支只是响应诊断，不能冻结W90。PID21112 v2的201²宽窗到3/37节点（elapsed约1984s），node1 ROI边缘功率约1.943%，尚不足以冻结W90。保留两进程继续运行。
- 新增只读绑定审计：脚本`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_surface_material_binding_v1.py` SHA256 `ce8e9c740d1db2b7d6d745c66c9147b31bf5c008bfb7fd0878c85f8395002e8f`；复现说明`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_surface_material_binding_v1.md`；结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_surface_material_binding_audit_v1/summary.json` SHA256 `f22f291025c9c1f7f8962ef20b23405d4482ec338c898dfba8b4532f42c7be25`。12面V57处方与V53源表最大位置差4.9073e-10mm、最大旋转元素差4.9927e-13；曲率/圆锥、材料标签与清口记录逐项一致。SUPRASIL_1_2A玻璃目录实际SHA与原生记录一致，范围0.18495–2.3259µm覆盖200–600nm。此为L1输入绑定，不代表波段覆盖或分辨率通过。
- 全阶2nm筛查规模75,375 order键/44,622,000条37芯×16方向光线；该有限λ/角度网格不能形成连续覆盖误差界，实体遮挡与衍射效率仍缺。全带1nm候选order层尚未启动；按现有候选branch schedule精确规模4,481行/2,652,752 rays，需待全阶粗层给风险集合后选取，并独立加密handoff/余量突变处。


### 2026-11-03 1 nm candidate envelope runner prepared (no ray tracing)

- 已准备独立runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1.py`，SHA256 `A6A2A80CC9DCDA44B2DB0493837EE300F27F0852710B07CB0FC3D54DDACB62BE`；复现说明`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v1.md`。默认/`--prepare-only`只创建任务清单；尚未用`--run`启动射线计算。
- 任务清单`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/task_manifest.json` SHA256 `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`。冻结schedule在200–600nm每1nm得到4,481个指定工作阶(fiber,λ,m)；每点附上相邻m±1敏感性阶后为8,421唯一键、4,985,232条37芯×16角样本射线。五根纤维每个λ节点均有至少一个分配阶。候选工作阶并集与含相邻阶并集分开汇报。
- runner直接输出每射线detector XY、数组余量mm/px、clear-aperture余量mm分列；避免复用all-order v1混合单位字段。输入绑定包含v57 ZMX、V53表、材料audit、v60源节点、Frozen schedule及传播代码哈希。
- 当前不运行额外CPU作业，待all-order 2nm粗筛识别非候选命中和风险位置后再启动；仍为有限波长/NA采样，不提供连续误差界。


### 2026-11-03 all-order run identity sidecar snapshot

- 活动all-order PID5452继续推进；快照时checkpoint 3,550/75,375 orders、2,101,600 rays，当前checkpoint记录累计射线数；行文件仍在追加，最终摘要须待进程结束后从完整JSONL重建。
- 活动runner原checkpoint未含v57 ZMX哈希字段，故新增不触碰活动文件的旁侧绑定记录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/v57_allorder_run_input_binding_v1.json` SHA256 `5F820A48D97D95D848FBF772F7E4509FB1ED116FFD0979CFC0C25C982B624C43`；它连接run runner/trace-code SHA、checkpoint SHA与v57 ZMX/V53 table/prescription/material binding audit SHA。该sidecar明确仅为时间点快照，最终需扫描结束后重新生成最终hash。生成脚本`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/bind_v57_allorder_run_inputs_v1.py` SHA256 `B159FE8D66A3D21D9D30723ACDE6204E0766D59421BDE0B1E2CDE92DF84305AE`。


### 2026-11-03 all-order exception and 1 nm v2 preparation

- PID5452 all-order checkpoint now at 4,125/75,375 keys (2,442,000/44,622,000 traces), current f1@252nm/m63; JSONL had 4,068 lines when last counted against an earlier 4,050 checkpoint, the expected append-between-checkpoint delta (18 rows). Final completion counts/hash must be reconstructed from the full unique JSONL; active rows are append-only.
- Read-only exception preflight (no ray tracing) saw 4,016 JSONL rows, 151 exception order-groups, each with 592/592 directions labeled exception, no duplicate/malformed keys. Existing samples were independently observed to raise `ValueError: nonpropagating grating order` from the grating propagation square-root test `1−v·v<0`; this is an order with no real propagation direction, not detector clipping. New classifier will retrace all exceptional groups after full scan; its output will separate nonpropagating groups, other/mixed errors, and non-reproduced legacy exceptions. Original v1 rows remain unchanged.
- Exception classifier `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_exceptions_v1.py` SHA256 `056985F7A790B0F1D9975DF033B1B8B3D4C38DA3FF011CF9EA67675D834EADAD`; `py_compile` passed and `--preflight` ran against partial data. Full `--classify` is gated on final count/hash.
- 1nm v2 runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v2.py` SHA256 `078CA1EB7FF2F18E590E38A0FAEB254545245D102D5A4350CA7DF8BF6C55E27B`; `py_compile` passed, no ray tracing started. It requires completed/hash-consistent all-order JSONL and will include frozen assigned orders, 2nm noncandidate accepted orders carried to adjacent odd/even 1nm grid, every order flagged with legacy exception, and adjacent orders, with role/source wavelength provenance. Output is separate v2 dir. It is not a final acceptance layer.
- Handoff nested v3 JSONL reached 18 groups while checkpoint remained 15 (checkpoint is emitted every five); PID9424 active. This is normal append-between-checkpoints; retain process and trust JSONL only after validating lines/hashes.


### 2026-11-03 latest active-process snapshot

- PID5452 all-order checkpoint 4,225/75,375, 2,501,200 traces, current f1@254nm/m94, checkpoint SHA256 `70DE4FBEE01FB02E2487D6133AEDDD16C7FC502740F18345F3615D8359848F41`; CPU~608s/RSS~100MB. PID9424 nested-v3 JSONL=19 groups, CPU~916s/RSS~80MB. PID17240 aperture v1=15/37 nodes, PID21112 aperture v2=4/37; both still live and producing outputs. No active task was stopped/restarted.
- 1nm v2 and exception classifier are prepared but waiting for all-order scan completion; no extra ray tracing is running.


### 2026-11-03 v57 1 nm risk-envelope runner v3 exception correction

- Preserved v2 unchanged as an invalid, unrun draft: its exception handler returned before initializing `recovered_exception`, so a non-`ok` status could raise `NameError`; the original catch did not retry or distinguish nonpropagating grating orders.
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3.py` (SHA256 `A907BF9ED885593369484334088082B40D83AB0A911D1EF421DE0B7222B43307`) and `REPRODUCTION_v57_candidate_envelope_fullcore_primaryNA_1nm_v3.md`. New output directory is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v3/`; no manifest or trace data has been generated.
- v3 initializes retry state, retries each caught propagation exception once, maps repeated `ValueError: nonpropagating grating order` to `nonpropagating_order` / `grating_equation_nonpropagating`, and keeps other repeated exceptions as unresolved `exception`. Summary counts these classes independently. New adjacent-order records carry both risk/exception provenance arrays.
- `py_compile` passed. Mock tests passed for repeated nonpropagating and unclassified exceptions and synthetic task-expansion provenance. No numerical simulation, manifest generation, or active-process operation was performed. L1 static validation only; v3 still must wait for complete/hash-consistent 2 nm all-order inputs before manifest preparation.


## 2026-11-03 13:00 +08：固定条带裁窗审计半高交点纠错

- 对旧ROI投影审计发现同一右半高交点符号错误，保留旧脚本/结果并由v5重算；完整37节点、f5/365.5nm/m61的p101与p201共同101×101像素区逐元素相同。
- 新审计代码`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_roi_profile_projection_v5.py` SHA256 `663FA29E52CF5B2574E74828ECFDA506888A877F7ED338A13A1EF2ED34314D0A`，复现说明SHA256 `9CA91057790099E86EF7554934DA11BB6B4B4912893AC2FA9F076257DF30E77C`；结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_roi_profile_projection_audit_v5/result.json` SHA256 `3140C4729373BF0A25D0631F29BC6E153F7F7080DC4EC20E1910C43A2A9F817B`。
- 更正后固定101色散列、31/51/101/151/201条带宽的FWHM约907.997/907.466/906.530/906.124/905.986µm，即0.16683/0.16673/0.16656/0.16649/0.16646nm。半高交点仍靠近色散裁窗±454.5µm边界，保留功率仅为p201裁窗的7.72–50.17%；这些是不同截取算子的裁窗诊断，不能作为仪器LSF或全探测面收敛FWHM，不能据此单独作最终FAIL。固定提取算子仍未冻结。
- 活动全带扫描PID26816仍运行，13:02检查点9,900/75,375（fiber1、412nm附近）；p401校准PID27076仍运行，检查点31/37且result.json尚未写出。持续计算不因单次轮询等待或检查点延迟而重启。


## 2026-11-03 13:05 +08：p401局部全芯LSF诊断快照

- 新增可复现后处理`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_partial_weighted_profile_v1.py`（SHA256 `C10ADAC2FC619C882D27B2E817616B5B00D72A7395D90E3D67F03E9712693DC4`）及复现说明（SHA256 `9528EAC1049C8B1C5D073A7AC38E0F0CDBF948CB08F180E73DF8E27B82D8069A`）。脚本核对稳定checkpoint与每个节点NPZ的profile/面积权重一致后，按源芯面积权重重算部分合成投影剖面；不写活动计算目录。
- 冻结快照checkpoint有31/37芯节点，已算面积权重和0.83783784，尚缺0.16216216。结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit.json` SHA256 `56DCB40B457E3EB32CD44D563D2F8CFBE97D6647592A92B50035294C06782EDF`；按纠正交点公式得到面积加权候选投影FWHM 3602.762µm = 0.6619368nm，局部色散5442.7586µm/nm；目标0.020nm对应108.855µm，当前值约33.1倍。31个单芯节点宽度3573.83–3591.78µm；area-weighted ROI边缘功率0.9947%，单节点范围0.9774–1.0153%。
- 半高交点约-1803.45/+1799.32µm，贴近此401×401局部裁窗端部；全37芯未完成且ROI为候选方窗投影而非已冻结全探测面校准提取。故此为强局部失败信号，尚不能升级成最终点位FAIL或全带最差FWHM结论。p401 PID27076仍在运行，应保留并待37/37结果生成后复算。
- 同时核对全阶2nm扫描PID26816仍运行，最近检查点13:04:41为10,200/75,375（6,038,400/44,622,000 sampled rays）；错误日志此前为空。之后仍需完整哈希门控、异常分组重追、1nm自适应覆盖/边界复核，且覆盖模型仍不含物理实体阻挡和衍射效率。


## 2026-11-03 13:08 +08：全阶扫描稳定前缀覆盖快照

- 新增快照/覆盖审计程序`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v1.py`（SHA256 `B833D66DDA0D2BBE2F10D52733023EFEE83AD372F7E57619D4F5AFC0C627C451`）及复现说明（SHA256 `1F3F60BC827945CF98B15A3101669A97C8BEEB4001C9546E57E0D4FECEBF0FDF`）。程序尝试复制追加中的JSONL与checkpoint，仅在源文件拷贝期间大小/mtime及checkpoint字节稳定后才聚合，并保留快照副本。
- 快照目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_20261103T130838/attempt_04/`。JSONL为11,260行、11,260唯一键、无重复/格式错误/尾部截断；checkpoint记录11,250行，数据比checkpoint多10行，故不满足checkpoint行哈希绑定，仍只属稳定前缀快照，不是全扫描清单。
- 其中124个完整fiber-wavelength格点，均为fiber1的200–446nm每2nm；每格m37–111全部75阶均有记录。37芯×16方向的全阶并集抽样覆盖分数均1.0，采样间隙对数0。这个结果仅限fiber1已完成前缀、离散波长/NA方向与clear-aperture几何；不约束波长/NA连续区间，不包含物理实体、效率、衍射或固定LSF提取。checkpoint SHA256 `F2849DCA8D3A110131059FD0F0DABEA42C02641A81DD2BDC4D9E953AD0B4D3E2`；JSONL SHA256 `3F0D75971912FC1A35485BB2A65086196376F1E3A0437FD197EEE959D3742418`；coverage audit SHA256 `CCF67222A20400CCAEA7463C96F122ECA0EE47603CBBB4AE7788EFE0442E7CDF`。
- 生成快照时主扫描仍活跃；其后13:08检查点为11,100/75,375，随后已推进超过该快照。不要用本前缀替代全带判定；需完成全扫描并哈希门控后重做异常分类及1nm风险加密。


## 2026-11-03 13:09 +08：活动计算检查点

- 活动全阶扫描PID26816仍运行，checkpoint更新至11,450/75,375 samples（6,778,400/44,622,000 rays），JSONL继续追加；此前稳定前缀覆盖快照保持独立封存。
- p401直接RS计算PID27076仍运行，最新持久checkpoint为31/37节点；CPU时间继续增加，未写最终`result.json`。不因单节点计算时间长而终止或重启。


## 2026-11-03 13:10 +08：p401/p201嵌套像元及扩窗功率复核

- 新增审计`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p401_vs_p201_nested_map_v1.py`（SHA256 `754B8ABD539E0EE87075F223D8CD38835F7412E7D8D884E6B0A5E99B9247FF12`）和复现说明（SHA256 `B889C20C1FBF43614F09B47DCCF352FECBAAE18A5E9EB896148528A21AD1E611`）。校验p201为37/37芯、p401审计checkpoint稳定且p401已完成节点的像元索引嵌套。32个共同芯点的401图中央201×201 crop与p201图逐元素bitwise相同，最大差0。
- p401扩窗积分功率约为p201的3.97977倍；area-weighted p401边缘像元功率为0.99463%。这支持小201²裁窗显著漏掉局部响应能量，但p401仍是局部窗口，不能据边缘功率直接保证窗口外全探测面贡献。结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_vs_p201_nested_map_audit_v1/nested_map_audit.json` SHA256 `DB0BDA70FE6AD4A96D6FE7E658C2042D10A235CA2DA27D46EA4BBC4380731B83`。
- 同步对p401新checkpoint作不覆盖旧结果的node32审计：32/37节点、已计算源面积权重0.8648649，部分全芯候选投影FWHM 3602.988µm=0.6619783nm；31节点版本为0.6619368nm，新增第32节点后变化0.0000415nm。结果`.../v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit_node32.json` SHA256 `22F7B9A360E6D9DF2F3D2F0EEE1CFB68E29F1CEE3F6D9B9D96636CABE4ACCBE`。这一差值不是收敛误差界：仍缺5/37节点、离散采样与ROI/提取算子不确定性未界定。局部宽度约为0.020nm目标的33.1倍，保留为强单点风险信号。


## 2026-11-03 13:12 +08：400nm高采样固定像元部分校准更新

- 只读交点审计捕获活动p101/p201的稳定文件快照：p101有25/37节点，p201有8/37节点，公共1–8号节点；checkpoint与节点NPZ在审计前后哈希稳定。结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/crossing_audit_20261103T131251.json` SHA256 `395B7689EF7B37C459E4FFFF8DC0D17B7684E7C79396B1C473ECCD90DFF4E23A`。
- 公共8节点面积加权剖面：p101 27.17054µm（0.00593884nm），p201 32.25087µm（0.00704929nm）；差0.00111044nm、相对18.70%，高于0.001nm绝对变化和3%相对稳定限。公共芯权重仅0.2162；p101/p201加权ROI边缘功率3.764%/1.991%。局部线宽低于0.020nm，但高度依赖ROI，且覆盖不足全芯/全线型，因此不能宣告分辨率通过。
- 同一快照p101 25节点自有部分合成宽度32.54741µm；p201 8节点32.25087µm。节点集合不同，非同条件收敛比较。
- 当前全阶扫描仍推进到12,175/75,375左右；p401与其他校准进程均继续运行。此400nm审计仅用于诊断数值/窗口敏感性。


## 2026-11-03：准备fiber1 1nm阶段性风险加密runner

- 为不等待五纤维父级全扫后才开展下一层筛查，基于v4创建独立fiber1 pilot runner，要求稳定不可变快照中fiber1的15,075个2nm父样本键（201波长×m37–m111）齐全，使用冻结任务schedule、非候选已命中阶、异常阶及相邻阶扩展；输出路径独立，不改v4、全阶run目录或快照。该pilot只能用于fiber1 1nm阶段性几何诊断，最终仍需全五纤维父扫描完整/hash一致后执行v4。
- v1保留为未运行草稿，静态审查发现它返回的输入摘要字段名与继承runner期望不同；已创建修正版v2，代码`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v2.py` SHA256 `BB3CE1E2A48283200A4F2A26B24DBDCC9492E8CD1DD0DAF9216DF0BC28F3D3AF`，复现说明SHA256 `466D84D0DFD59DB866659B9DCB3B4CB505A85C70578860EBFA9CC776F9F0A7F5`。`py_compile`通过；尚未准备manifest或执行追迹，等待fiber1 200–600nm全201个2nm节点完成并冻结快照。
- 当前全阶扫描仍在fiber1约484nm、12,575/75,375；不运行pilot直到精确键完整门控通过。v2局限仍为离散1nm/16 NA方向、无连续误差界/实体遮挡/衍射/LSF验收。


## 2026-11-03 13:22 +08：p401部分芯点剖面增加至33点

- 活动p401 checkpoint推进至33/37芯点。使用不覆盖结果路径`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p401_partial_weighted_profile_audit_v1/partial_audit_node33.json`重算固定401²投影；FWHM 3602.836µm=0.66195027nm，目标0.020nm对应108.855µm；边缘功率0.99469%，未计算源面积权重0.108108。结果SHA256 `821246995E0233F42E3322EF42FA740C063512A154BF540338DD1CBE4CC195FB`。
- 31/32/33节点部分合成宽度分别0.66193677/0.66197830/0.66195027nm，极差0.00004153nm。由于尚缺4/37芯点、相同局部窗口交点近裁窗边界、尚未改变光瞳/像元采样，不能将此视作整体数值收敛误差界。
- 同时2nm全阶扫描14,575/75,375，fiber1约538nm；fiber1父级键完整门控未通过，1nm pilot v2尚未启动。


## 2026-11-03 13:24 +08：fiber1稳定前缀快照及pilot键门控复核

- v1快照器连续10次未冻结成功，因为它要求整个追加文件在全量复制期间大小不变；失败尝试原样保留。新增v2固定字节前缀快照器`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py` SHA256 `12B9AD6A7CDD1D750A22112A7640290F8E7200613B8DAA3DC318E8C16B0A9560`，可在父文件继续追加时复制并复核固定前缀哈希及稳定checkpoint。
- 稳定快照`.../stable_prefix_snapshot_v2_20261103T132436/attempt_02/`含15,252行/唯一键，无重复、格式错误或截断；checkpoint为15,250行、checkpoint滚动行哈希不绑定快照全部15,252行。完整fiber1阶对179个（200–556nm每2nm），对应13,425键；fiber1总共仅13,461键，558–600nm还有未完成键。其余4纤维只有部分seed行，不得误认已完成。覆盖审计分数在这179对均为1.0、无抽样方向缺口，仍仅离散几何局部证据。coverage audit SHA256 `6F9EDF8F0B77AD3BAE9C00DCA4D5EA53E5D0D9D8C746AFF70B4875526B0BC447`，snapshot manifest SHA256 `B0C903D8519E14EC44176ACC5DC1B503E2DE1B946B256DE5EA2348EFE5C72AC9`。
- fiber1 pilot v2要求15,075个fiber1父键，目前稳定快照少1,614键，故未生成pilot manifest/启动1nm追迹。此时活动父扫checkpoint继续到15,325/75,375、fiber1@560nm/m41；待fiber1完整的全201波长×75阶验证通过后再重拍稳定快照并启用pilot。


## 2026-11-03 13:31 +08：fiber1 1nm pilot v4通过独立任务审计并启动

- v1稳定前缀快照经固定字节v2方法重新核验，fiber1完整201波长×75阶，共15,075父键；快照共16,936行/唯一键，checkpoint为16,925且滚动行哈希不绑定快照末端11行，但冻结的JSONL前缀哈希经源回读一致。所有fiber1父键完整门控通过。
- 任务清单v2/v3发现来源标签与邻阶集合生成缺陷，均未启动追迹；v3另有独立manifest audit FAIL，保留清单/错误快照。v4按每波长重算assigned schedule order，并分别赋noncandidate-hit/exception roles。清单20,819键：897 assigned、74非候选hit角色、18,760异常来源角色、20,771邻阶角色（角色可重叠）。独立manifest audit v3按父数据和schedule重建精确键集/角色，通过：20,819/20,819、缺键0、多键0、标签不一致0。
- v4 runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4.py` SHA256 `AA8EC94F7B020A73512B751E18AF77464C52155B03A171E251E54EA001F3B702`；复现说明SHA256 `33286485EFDCE4FC8E46307C394963279E957ECA4AAE8BFF0C299A0E790E1204`。任务清单SHA256 `DB89397222445197871E8EE4723D15866E3BBF2F4F2E46CF30A4CA8CCCC8B04D`；独立manifest审计结果SHA256 `75D230117687F05B381F67B90C4E9ECA51121FE22BB4FFDDE6B1137B5922083B`。
- v4正式追迹已在独立目录启动，执行句柄session 6209；首个检查点25/20,819，fiber1@206nm/m106，18.1秒；预计12,324,848条射线。父级全五纤维2nm扫描仍单独运行，启动v4未改写任何父级/旧版文件。
- v4仍仅fiber1、1nm波长和16个NA方向、37芯几何筛查；无连续波长/NA误差界、实际实体阻挡、效率/衍射PSF，也不是全五纤维验收。


## 2026-11-03 13:38 +08：v4 fiber1 1nm pilot活动检查点

- pilot session 6209推进至400/20,819任务，更新到fiber1@238nm/m92；checkpoint SHA256 `AAB399049D0D2BAC79EA8A3E758F461243C3FE86AD262F10DC05B9DF96E578FB`，stdout最近已报400，stderr为空。JSONL已约85.6MB，按早期均值外推完跑约4.4GB；D盘空闲约324GB，容量充足。脚本每25任务保存检查点，独立输出目录可从该checkpoint继续。
- 父全阶扫描PID26816至18,275/75,375，fiber2@238nm/m87；p401 PID27076至34/37，仍运行。当前无停止/重启。


## 2026-11-03 14:38 +08：五纤维全阶扫描稳定前缀复核

- 使用既有固定字节快照器`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_stable_prefix_v2.py`冻结父扫描稳定前缀，输出目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T143754/attempt_01/`。快照复制期间父JSONL继续追加，但固定前缀回读哈希一致；快照31484行/31484唯一键，无重复、格式错误或截断。checkpoint记31475条，快照含9条之后追加记录，故checkpoint滚动哈希不绑定快照全体，不能标为完成扫描。
- 401个完整fiber-wavelength对：fiber1 201点覆盖200–600nm；fiber2 200点覆盖200–598nm。37芯面积加权×16 NA方向×75阶并集的离散几何采样最小覆盖分数为1.0，401对中采样方向缺口对数0。此为稳定前缀的有限网格clear-aperture几何证据；不含连续波长/NA误差界、实体遮挡、效率/串扰、衍射PSF或固定提取FWHM，不能判定全带PASS。
- 覆盖审计`coverage_audit.json` SHA256 `6C88CCE325C2BD5AA1BF420A2CB5E328A7F047DC017ECA8A46154F4AEB73B392`；snapshot manifest SHA256 `6D3E7291EAE7AACED9FB69B08D112DFC0DD8BC716F5E2D81BACC3BD34380AB4F`；快照checkpoint SHA256 `16F697C3B5A8A42EDEDCD73D9C63C7BE3883FF91A5613741DDEBEEBE30D50564`。
- 14:38实时进程核验：父全阶扫描PID26816到31575/75375（fiber3@202nm/m44）；fiber1 1nm pilot PID11580到6900/20819（395nm/m106）；node19高采样RS诊断PID19744仍运行，尚无结果文件。均未重启。


## 2026-11-03 14:40 +08：fiber2全带2nm离散覆盖完成

- 对父全阶扫描新增稳定前缀快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T144001/attempt_01/`。固定前缀回读哈希匹配，31894行/31894唯一键，无重复、坏行或截断；当时checkpoint记31875行，快照多19条，故checkpoint哈希不绑定该全前缀。
- 407个完整fiber/波长对：fiber1、fiber2各完成201个2nm点（200–600nm）；fiber3完成200–208nm的5点。37芯面积加权×16个NA方向×75阶次离散几何并集最小覆盖分数仍为1.0，407对中采样方向缺口对数为0。与上一快照相比新增fiber2的600nm端点及fiber3起始5点。
- 审计SHA256 `481E8B53459D2784B10BAD3EAE1A1AA9897B466260D1507EDA27C5C54709BAC9`；manifest SHA256 `CC32C88645A1B79BC6F99D20475643547249CCC23D731AC8B9C6FC2B48AEF190`；副本checkpoint SHA256 `92A3653CA29E6F5C9A4473D32D834836EDC648F718DFFF02673F95DD563D2045`。仍是有限网格clear-aperture几何证据，不含连续域误差界、实体遮挡、效率/串扰、衍射和固定提取FWHM。
- 14:40父扫描PID26816到31950/75375（fiber3@212nm/m63）；fiber1 1nm pilot PID11580到7075/20819（398nm/m110）；node19高采样RS诊断PID19744仍运行。


## 2026-11-03 14:43 +08：fiber3全阶覆盖扫描开始推进

- 父级2nm扫描稳定前缀快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T144324/attempt_02/`通过固定字节前缀复读校验：32526行/32526唯一键，无重复、格式错误或截断。checkpoint计32525行，快照多1行，checkpoint未绑定完整快照。
- 完整fiber/波长对增至416：fiber1和fiber2全波段各201点，fiber3从200至226nm完成14点。所有416对的37芯×16 NA方向×75阶次clear-aperture几何并集离散覆盖最小分数=1.0、采样方向缺口0。fiber3后续波长和fiber4/5尚未完成；此结果不提供连续域误差界、机械实体遮挡、效率/串扰或PSF/提取线宽。
- coverage audit SHA256 `BA0224C9523DD41DF2E89392CEBCA824FACD76AB4DBB3D4CDAD7FF2FF8007239`；manifest SHA256 `B2B9935D077B0E004BA00F04B34E5515A4E91EE7A65737FC7B51D8E360A85F56`；快照checkpoint副本SHA256 `5B26FAC4D51B06F81A1C2EDF5448BCDFA4E5147EAB8014B86D23CB1C431CA9FD`。
- 14:43核验时父级扫描PID26816到32500/75375（fiber3@228nm/m43），fiber1 1nm pilot PID11580到7375/20819（404nm/m63），高采样RS诊断PID19744仍运行。


## 2026-11-03 14:47 +08：node19瞳采样加密差分

- 单节点高采样运行PID19744已落盘，完成F5/365.5nm/m61、node19、64×128 pupil、p401方形ROI、9µm像元GL3积分。对比旧完整芯v6的node19（32×64 pupil）时，源点/像素索引/面积权重一致。新增只读配对审计输出`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_node19_pupil_grid_comparison.json`：32×64 FWHM 0.66008016nm，64×128为0.66161882nm，差+0.00153866nm（相对0.2331%）。符合3%相对门槛但不符合taskbook更严的绝对0.0005nm门槛，故瞳积分未收敛；归一化图RMSE 3.24e−6但归一化剖面L1差3.01%，半高交点移位且ROI边缘能量约0.98%→1.02%，不能只看整体图RMSE。
- 新审计代码`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_node19_pupil_grid_refinement_v1.py` SHA256 `26EF021D6F4EED198F9B7F6646FBF92EEC8BB4579B060A438FB0C6A2CBA5F13D`，复现说明SHA256 `CEA99869B90E6161DD4BBA5201152E90AD721D0B2AA31D58210E1AE873F1681D`；`py_compile`及实际比较运行通过。输出SHA256 `EC16EA40ECC839782A3DFE0BDA83E277EA86267274959FFF9930A0EE6CD3A7AB`。
- 继续同一node19/p401/GL3瞳积分到128×256网格，PID26872于14:47:19启动；新建独立结果目录，未覆盖旧级别。此为网格收敛诊断而非37节点全芯验收。
- 14:47进程核验：五纤维2nm父扫PID26816到33350/75375（fiber3@250nm/m109）；fiber1 1nm pilot PID11580到7800/20819（411nm/m75）。二者仍运行。


## 2026-11-03 14:50 +08：稳定前缀覆盖审计推进至fiber3 264nm

- 新稳定快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145029/attempt_01/`有33917行/唯一键，固定前缀在复制后回读哈希匹配，无重复、坏行或截断。checkpoint为33900行，快照含17条后续完整记录，故checkpoint行哈希不绑定全快照。
- 完整fiber/波长对435个：fiber1与fiber2全带各201个2nm节点；fiber3从200至264nm共33个节点；fiber4/5尚未开始。所有已完成对的离散37芯×16方向×75阶clear-aperture几何并集最低覆盖1.0，采样方向缺口为0。不是连续域/实体遮挡/效率/PSF/提取验收。coverage audit SHA256 `E42E9D903B0D4E1090AF5A9A2298F8C37D787AF1173D096124C26BD3D4A65CA4`；manifest SHA256 `A4B2CAEE359019ABE13D4CFEAE65E0B59938249EDCBB955E35062AE708A9903C`；checkpoint副本SHA256 `CB157A97EB56EA89A13F096E581C4E9AF71C31CF2019410E67E73F3CB5FE4995`。
- 14:50实时核验：父扫描PID26816到33900/75375（fiber3@266nm/m80）；fiber1 1nm pilot PID11580到8050/20819（415nm/m88）；node19瞳网格128×256/p401/GL3 PID26872仍运行，尚未完成首节点/checkpoint。


## 2026-11-03 14:52 +08：全阶覆盖前缀扩展到fiber3 274nm

- 稳定快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145215/attempt_02/`含34283行/唯一键，固定前缀回读一致，无重复/坏行/截断；checkpoint记34275行、快照多8条，checkpoint滚动哈希不绑定全快照。
- 440个完整fiber-λ对：fiber1/2各全带201点，fiber3为200–274nm共38点；离散全阶并集37芯×16方向下最小覆盖1.0且采样缺口0。fiber3后段与fiber4/5仍未完成，不代表连续波段或物理接收通过。coverage audit SHA256 `780FCDBE12CCE20EB06567F4190E9B73256D270DED87DA90B131AFF3BA6884F3`；manifest SHA256 `C2A75BD71AE615BE8C52BA1D738CF46CB6445507B8F5382F1563B5B2944A4D39`；checkpoint副本SHA256 `8171B2333C09785FC99328F371842EA83A5F997CA39FFF1F7F627F4F56B0C6A0`。
- 14:52活动核验：父扫描PID26816到34250/75375（fiber3@276nm/m70）；fiber1 1nm pilot PID11580到8200/20819（418nm/m58）；node19 128×256/p401/GL3 PID26872 CPU累计约288秒，未落盘首节点checkpoint。


## 2026-11-03 14:55 +08：全阶覆盖稳定前缀扩展至fiber3 290nm

- 新快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145518/attempt_01/`稳定固定前缀34818行、唯一键34818，无重复、坏行和截断；checkpoint为34800条、快照多18条，未绑定全前缀哈希。
- 448个完整fiber-λ对：fiber1/2各覆盖200–600nm全201点；fiber3覆盖200–290nm共46点。所有完整对的离散全阶并集(37芯×16方向)均无方向缺口，最小覆盖1.0；fiber3余下波段及fiber4/5未完成，且不含连续域误差界、实体挡光、效率/PSF/固定提取。coverage audit SHA256 `52DFE74E6EB00C7144F705F5B7C7AAE52FDBCA66DD7F6449071762658245A202`；manifest SHA256 `8B347A9E0DF58528CDC113629E96C146EA21589D187FABCA56F1A9C106875D88`；checkpoint副本SHA256 `C416700105FA7DF7D3D449557408DEEDCD80798B211B47064C79D989CB994EDF`。
- 14:55进程核验：父级2nm扫描PID26816到34800/75375（fiber3@292nm/m44）；fiber1 1nm pilot PID11580到8450/20819（422nm/m67）；node19 128×256/p401/GL3 PID26872 CPU累计约480秒，仍未写入首节点结果。


## 2026-11-03 14:57 +08：fiber3全阶前缀扩至298nm

- 新稳定快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T145732/attempt_01/`通过固定字节复读哈希校验，35142行/唯一键，无重复、坏行或截断。扫描checkpoint为35125条，快照多17条，故不能按checkpoint当成终态。
- 452个完整fiber-λ对：fiber1和2各全带201点，fiber3覆盖200–298nm的50点；离散全阶并集37芯×16方向最低覆盖分数仍1.0且无方向缺口。fiber3后段、fiber4/5未完成；几何有限采样不证明连续波段或最终物理接收。审计SHA256 `F18E5894FB1F7894D85410132D8FDC0297BC1B451D8FD984899510C68B63E0CE`；manifest SHA256 `8E4F1CD749EB5580BE33F5B9E65043D2BE877E5D00F9D39B90BA710C67643756`；checkpoint副本SHA256 `6E7A8D19BB692019318D27D3053A6D92FFA82D812E6470DA4902C3C5A4A7FEFD`。
- 14:57核验：父扫描PID26816至35125/75375（fiber3@300nm/m81）；fiber1 1nm pilot PID11580到8600/20819（424nm/m95）；node19的128×256/p401/GL3扫描PID26872累计CPU约581秒，尚未写出节点结果。


## 2026-11-03 15:04 +08：全阶稳定前缀扩至fiber3 332nm

- 新快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/`于两次尝试后取得稳定字节前缀；36380行/唯一键，无重复、坏行或截断。快照时checkpoint为36375项、比行快照少5项且哈希不绑定，故这是经源文件前缀复读验证的增量快照，不是扫描终态。coverage audit/manifest SHA256均为`E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`；checkpoint副本SHA256`A7F4EEEA86728EA6B4909AD3119F0FF39C070D6B1B3A2030D4EB0B8C2693573C`。
- 469个完整fiber-λ对：fiber1/2各全带201个2nm节点，fiber3为200–332nm共67点；完整对的有限37芯×16方向全阶几何并集覆盖率最小值1.0，未见采样方向缺口。fiber3后续、fiber4/5尚未完成；不构成连续域覆盖、真实实体遮挡、效率、衍射、固定提取或FWHM验收。
- 15:04实时核验：父级2nm全阶扫描PID26816为36500/75375，fiber3@338nm/m80；fiber1 1nm风险pilot PID11580为9175/20819，当前@434nm/m55；node19 128×256/p401/GL3直接传播复核PID26872仍运行，CPU累计约965秒，尚未记录节点输出。上述任务均未重启或中断。


## 2026-11-03 15:11 +08：全阶稳定前缀扩至fiber3 374nm

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T151136/attempt_01/`为重新审计的稳定固定字节前缀：37907行/唯一键，无重复、坏行或截断。快照checkpoint为37900条、哈希不绑定额外行；快照不是终态。coverage audit SHA256 `20B9677AE0F218E77C979A54BC8468DF749FF1FAF70C610861DBB329D310E573`；manifest SHA256 `C3BEB7563101934157E7A5EE57C6DBB468C842D9EB515A7C8636A5F6C58CE31A`；checkpoint副本SHA256 `F0D328F16F9BAD7048490B9DFAD98A486FAC6EAC351240F55C56BA59B7250363`。
- 490个完整fiber-λ对：fiber1/2各全带201点；fiber3为200–374nm共88点。所有完整对的离散全阶几何并集(37芯×16方向)最小覆盖率1.0、未见采样缺口。fiber3后段与fiber4/5尚缺；连续波长/NA误差界、实体挡光、效率/衍射、固定提取与FWHM仍未验证。
- 实时检查：父扫描PID26816为37975/75375，fiber3@378nm/m101；1nm fiber1 pilot PID11580为9775/20819，当前@443nm/m90；node19 128×256/p401 PID26872仍运行且未落盘新节点；自适应v3 PID28368已启动首个36组分片，尚未写首个group checkpoint。没有中断或重启既有进程。

## 2026-11-03 15:19 +08：稳定前缀几何最差点细化与v4续跑

- 只读稳定快照：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T150402/attempt_02/`，JSONL 36,380行/唯一键，checkpoint 36,375行，差5行；snapshot audit SHA256 `E442A67B1046FF258423EEC7448F4F0234102E7C88D40BBF917487889D49A552`，JSONL SHA256 `7DF8C5E30DAB5DE84D2BE17275479E044F314BC075391E1A375CB7EE361B994B`。469个完整fiber-λ对：f1/f2各201点，f3 200–332nm共67点；有限37芯×16方向、75阶几何并集最小分数1.0，无采样方向缺口。该证据不含连续域界、机械实体遮挡、效率、衍射或LSF。
- 从冻结schedule按坐标正确重算的当前前缀中心线最小边缘余量候选：f1 215.5nm/m102为0.5159px；f2 373nm/m61为0.3532px；f3（已完成范围内）274.25nm/m80为1.7919px。最近手递括区间分别约[215.25,215.5]（order102）、[373,373.25]（order61）、[274,274.25]（orders80/83）。下一层采用每个候选手递左右/四分点/中点、候选阶及±1邻阶，37芯和嵌套方向/独立留点；仍是有限几何复核，尚不证明连续全带。f3高波段未覆盖，不外推。
- 新版runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_v4.py` SHA256 `7D58A8F665E307356A181EF632AA8ADDD9E5AF386FF95E8733DF6EEA4FC26D4C`；`py_compile`及`--prepare-only`通过。v4 manifest SHA256 `02B563D75A252415705023D7BB870CBACE473F0A55BD82F88E90438DA0E2B45B`，选择78组（f1 21、f2 21、f3 36）。v4独立输出目录`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/`。
- v3首组[f1,215.5nm,m101]已核为完整行，37节点和5类角样本均齐全；与2nm全阶f1@216/m101的16方向接受mask全零一致（m101是m102最近handoff邻阶，不是assigned工作阶）。v3 runner在数据行持久化后因进度输出`json.dumps(...,flush=True)`错误退出；原始行/失败日志保留。v4用同任务键、roles/provenance、公共科学输入哈希、节点数与角样本schema核验后导入原始行，并在`imported_group_lineage.json`记录来源v3 runner SHA与目标v4执行runner SHA；lineage SHA256 `25769CB6729FE201D75A36D91537D1B0CF2CDAD7C51825295DEB04D1FF2F4868`。不得把该邻阶几何命中/未命中解读为光学接收/FWHM。
- v4分片PID16340，BelowNormal启动，当前checkpoint 1/78（1条为已导入v3组），CPU约62s；尚无新计算组完成。另不干预的父级全阶PID26816、1nm pilot PID11580、node19 128×256/p401/GL3 PID26872仍活动；node19当前未见输出/checkpoint，故没有收敛结果可报告。
- 任务状态仍未完成：五纤全带有限芯/方向覆盖、自适应误差界、实体遮挡模型，以及依据独立校准冻结的二维像元提取与完整芯PSF/LSF均未验收。

## 2026-11-03 15:24 +08 — v4首批相邻阶联合核验
- 稳定读取v4的3条完整group行，以同fiber/波长/芯节点/方向做m±1掩码并集。f1@215.5目标101/102/103中仅101/102可用，child finite union 27065/54464=49.69%，当前与assigned m102相同；f2@373目标60/61/62中仅m60可用，m60自身100%，assigned m61及handoff联合结果待新组。不能将部分阶并集当实际信号或接收PASS。
- 分析代码`audit_v57_v4_handoff_order_union_v1.py` SHA256 `394496E3ED88DBF5233F1EE0629F8697462E6AF3E86DC0A2922D72034126C688`；结果SHA256 `DEADA00A58FBA0E4AFBA91A9D3CAF96EDCD61B3D63E7E42B2D3872D0D49E96CD`。复现说明已落盘。



## 2026-11-03 15:27 +08：稳定全阶前缀扩至fiber3 460nm

- 新快照`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T152738/attempt_01/`固定字节前缀审计通过：41051行/唯一键，无重复、坏行或截断；checkpoint 41050项，哈希未绑定额外1行。audit SHA256 `A3F761CFE0C5764E20AA513E1553B4C0447BCD4CC31EF75DD1C6D01937236440`；manifest SHA256 `4A455954A5A2CEA01A02C2F8030BF3B791FBE61D79E98817DE1AE8BBA7098FAE`；checkpoint副本SHA256 `3BA0234C99BDD1BAC79FFDBEED6EE381166DD40463D5D8F285337EB0BEEB59DD`。
- 533个完整fiber-λ对：fiber1/2各全带201个2nm节点，fiber3 200–460nm共131个；已完成对的有限37芯×16方向全阶几何并集最小覆盖1.0、采样方向缺口0。fiber3剩余波段、fiber4/5未完成，连续域/实体遮挡/效率/衍射/固定提取与FWHM仍未验证。
- 15:28本地实时核对：父级全阶PID26816为41025/75375、fiber3@462nm/m84；fiber1 1nm pilot PID11580为10900/20819、当前@461nm/m62；node19 128×256/p401 PID26872仍运行、无新结果；自适应v4分片02 PID27472刚启动。

## 2026-11-03 15:35 +08：f1首个 handoff 邻阶逐ray并集结果

- v4稳定组JSONL现5行/5组，SHA256 `20D435ED0940FBE79917E9F90D2D96A01DBC179B772EE54581C63787CB813E82`；checkpoint 5/78，分片02 PID27472仍运行，BelowNormal，CPU约75s/RSS56MB，stdout已落1个新组(f1@215.5/m103)，stderr空。
- f1@215.5 schedule-assigned m102的child interior为27065/54464=49.6934%（方向面积权重49.6924%）；m101为0，m103为100%。同芯节点/方向m101–103有限几何并集100%，rho1/holdout层也100%。这显示邻阶几何可补充探测器落阵方向，但未模拟/确认m103的物理级次效率、任务order mapping或信号混合；assigned m102单阶部分几何被截切的风险仍需在固定源/NA物理定义和交接左右点复核，不能用几何并集算PASS。
- f2@373目前只有邻阶m60可用且100%落阵；assigned m61和m62尚缺。f3@274.25目前仅邻阶m79可用且0%落阵；assigned m80及另一交接m82–84尚缺。
- 本次审计输出`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T153500.json` SHA256 `973B0CF8B313EDC22637724C625ED2EAD70A0A847DCAFD43A0CA85FC5968EE01`，来源完整5行前缀和hash均写入JSON。
- 128×256 node19/F5/365.5nm/m61/p401/GL3进程PID26872仍活动，工作目录`.../f5_365.5nm_m61_nr128_np256_p401_s3_nodes19/`当前无节点checkpoint/结果；只能确认为运行中单节点诊断，不是完整芯/LSF或采样收敛结果。

## 2026-11-03 15:40 +08：f2 assigned handoff m61与邻阶m60

- v4稳定完整group前缀扩展为6行，SHA256 `F3F0A2276C2B037C38D160B51FD20A5E4A9164A33E8EAA83FB5B3EC4FBE7FA56`；审计输出`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_order_union_audit_20261103T154000.json` SHA256 `EC8CE5BDFF1F8DFA872114D516BABA6350D576D9A684A7BBAD9DA17122F9B7CB`。
- f2@373 assigned m61 child 26813/54464=49.2307%；rho1 49.0076%，holdout interior 48.7120%，min detector margin −130.206px。相邻m60自身100%，m60∪m61在当前child/rho1/holdout均100%；m62未到。只表明邻阶几何互补，不能把m60视为已授权工作阶/有非零效率。
- v4分片02 PID27472仍活动、BelowNormal，checkpoint 6/78、last `[2,373,61]`；下一个已排队f3@274.25/m80。



## 2026-11-03 15:36 +08：全阶稳定前缀扩至fiber3 512nm

- `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T153633/attempt_01/`快照42925行/唯一键，无重复、坏行或截断，且checkpoint记录42925、行数与checkpoint order-sample哈希一致。audit SHA256 `837DE4F3A599B4447864B91A36FED3E83FD8D3479A0D213D09C9BA110FD4D493`；manifest SHA256 `CF7EE243CD3065E087BCDC1AEB87FB23A91ACBA848CC48AAC719719EC755D12F`；checkpoint副本SHA256 `F8B666F0E134A2B785012AFBB46316917EB2DC3226DE98C4617F2E15B2054B95`。
- 559个完整fiber-λ对：fiber1/2各全带201点，fiber3 200–512nm共157点；已完成点的有限37芯×16方向全阶几何并集最小分数1.0且无方向缺口。该部分离散快照哈希与checkpoint绑定，但主扫描仅完成约57%，fiber3后段与fiber4/5仍缺；不含连续域界、实体挡光、衍射效率、固定提取或FWHM。
- 15:37实时：父扫描PID26816为42925/75375，fiber3@514nm/m79；fiber1 1nm pilot PID11580约11550/20819；node19 128×256/p401 PID26872仍未产出新节点文件；v4自适应分片03 PID27372运行中。


## 2026-11-03：checkpoint绑定快照修正与v4持续计算

- 新快照 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T154350/attempt_02/` 捕获44356行，但原checkpoint只绑定44350行；checkpoint记载行hash `FC245CDA0F96EBE6905DB9455A8263A5A2C4D5867F0E50C121D7081BD16343BA`。已在新目录建立不可变前缀 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T154350_44350/`，严格包含前44350行、排除后6行；prefix SHA与checkpoint完全一致。coverage audit SHA `212D5F747546385168733F160445E36D5320095AB8F336FE681A4DAD99A3A965`；manifest SHA `8BA4CD03F46C05980530FC3856062E2F0B0AE29492FBDE16711DD078810F0292`。
- checkpoint绑定前缀有578个完整fiber-λ组合：f1 201个(200–600nm)，f2 201个(200–600nm)，f3 176个(200–550nm)，f4/f5尚无完整组合。离散37芯节点×16方向×任意75阶次几何并集的578组中未见采样方向缺口。只限2nm/有限NA网格/任意级次几何并集；无连续域误差界、order效率、物理实体遮挡、固定信号提取或FWHM验收。
- 快照v2原脚本以文件大小/稳定状态冻结输入，没有按checkpoint行数与hash截断，故可能保留checkpoint之后的已写行。保留原文件和失败运行；新增checkpoint-bound builder v2及独立现有前缀finalizer。builder v1只在结束后多余flush关闭句柄而非零退出，但生成的44350行文件经独立hash核验有效；失败记录位于上述输出目录 `build_attempt_v1_status.json`。v2 builder和finalizer通过py_compile；finalizer实际校验前缀、快照全文件hash并生成清单。
- v4自适应全芯方向细化仍在进行，11/78组，groups SHA `43FB598BA1B9570C0B474E127FD2DEB28DF63E780F9609D93B6CD6A0816A68DF`，checkpoint由独立分片逐组落盘；当前PID27372，BelowNormal。邻阶同ray审计11行输出SHA `EE09B5D10175BECD2CFD5FB77C0B920077C7E891A7D5DDA11C6F09FE4D5A4560`；215.375nm f1仅m101/m102已得，assigned m102方向接受35.79%、邻阶m101 0%，m103尚缺；215.5nm f1和373nm f2当前三阶并集各100%，但仍属于有限几何mask。
- 128×256单节点RS PID26872仍在运行，输出目录尚无结果；旧64×128输出仅为诊断，未达任务书0.0005nm收敛标准。PID26816 all-order主扫、PID11580 fiber1 pilot及PID26872均未中断。


## 2026-11-03：第二份checkpoint-bound全阶前缀复核

- 新输入快照 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T155559/attempt_01/` 的JSONL有46589行，checkpoint绑定46575行，排除未绑定尾部14行。checkpoint hash `C254D28E607D0B5218C1B53B645708E6C5F3A34A8BC7B548544E82F702088181` 与 `v57_allorder_checkpoint_bound_prefix_20261103T155559_46575/order_samples_checkpoint_bound.jsonl` hash完全相同。checkpoint SHA `0DBDA1AF47EB2CFF61B8CADEDBC1F394BB0B377341B2716F8C1FDE16794B9409`；snapshot manifest SHA `FBF242B954DA7753717CF0D3ED83A00C6E67C713DE263F13539818115769B0B5`；snapshot原始全行hash `0294634169873CD1FEE39AE854F600F98453B46910DC6CC78D0A29DCEFA40617`。
- 609个完整fiber-λ组合：f1、f2、f3各201点覆盖200–600nm；f4 6点覆盖200–210nm；f5尚无完整点。37芯×16方向×m37–111有限几何并集无采样缺口。coverage audit SHA `229BF57EA532A08D05D55A87BEE922D983826A04C300F92529786BBFBF6B9AC5`。仍不含连续λ/NA误差界、预定级次/效率、实体遮挡或LSF/FWHM，不能视为系统接收通过。
- v4自适应组仍按早先冻结的f1–f3快照执行，不将第二份快照混入旧v4输入。后续待78组完成后，使用届时最新checkpoint-bound全带前缀另建五纤版本，含f3剩余高段及f4/f5。


## 2026-11-03：v4自适应分片03完成（19/78）

- shard03 PID27372正常完成12个新group，无stderr，BelowNormal；总计19/78（1条为已核lineage继承）。`groups.jsonl`与checkpoint都SHA `7F5927E734C04AE5D229CE1D6E0D38A65F2827A9B262E9DDE6D6F0B6EC0AF0BC`，19行/19唯一key，37芯与child/rho1/holdout/legacy五层方向schema全齐；checkpoint SHA `A5B8A7D8B66B7429239A164A0205EF553AC1CBCDBAC36B90525C069559CBF6DD`，stdout SHA `230A7DBB9C6B50D764547B99346696C9CB55FE3AF2521C47CB4C65C49A759438`，stderr为空SHA `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`。
- 19行handoff同ray OR审计SHA `CA5666A0A6C62D49FF915DC26A0C1E7637212F2B6210BABB94CE18C75F46D155`。f1@215.375和215.5均已有m101–103，离散并集100%，但schedule-assigned m102分别仅35.79%/49.69%，m103=100%填补几何方向；f2@372.9375和373.0 m60–62齐，m60=100%、m61=65.86%/49.23%、m62=0，几何并集100%；f3@274.125 m79=0、m80=37.51%、m81=100%，左侧方向并集100%；274.25 m80=49.89%、m81=100%。这些都是有限样点几何mask并集，未建级次效率或信号融合；f3 m82–84未直接算。
- 本分片之后v4进程已退出，下一分片尚待启动。主扫PID26816、f1pilot PID11580、128×256单节点RS PID26872均仍活动且未触碰；128×256输出目录未见结果文件，故只记为未完成单节点诊断。


## 2026-11-03：第三份checkpoint-bound全阶前缀

- 输入 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T161357/attempt_02/`：原snapshot 49733行，checkpoint绑定49725行，明确排除8行尾部。checkpoint SHA `412840A3C258384A5F3669ED485631FAD096CE87E746C1F83E5F6C0E1FFB65E9`、snapshot manifest SHA `75FE29A6D6C17C1617E4F0189370FC3C0950388539A5BBDA57F4F7BFC077617D`，checkpoint-bound prefix SHA `EE410114F7B8BC18AFC769825CB51C3DB8E02580756A8C749D05F3480A8A393C`；snapshot JSONL完整hash `9F6E907A07E4C6429411E722D0FC66BCE1D4346753C0D61A4D2454F4BC12D9A6`。
- 输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T161357_49725/`：653个完整pair，f1/f2/f3各201点全带，f4 50点为200–298nm，f5无。有限37芯节点×16方向all-order几何并集无离散缺口，coverage audit SHA `5583562AC54227426F01C58B5BB6E3B553392A20535E573A4D130ABE86747616`，manifest SHA `A491CF5536B59A44C01A1CDF9797E43F4CAB32585E409D3B783DA2D2972EE5D2`。不含连续域误差界、物理order效率、mechanical bodies或LSF/FWHM。
- v4 shard04仍按19/78旧冻结输入运行；本次新前缀用于后续扩展，不混入现有v4结果。


## 2026-11-03 GPU p401 extraction eligibility audit
- Read-only audit of `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fullcore_p401_365p5nm_m61_nr32_np64_p401_s3_gpu/`. Result SHA `597FCC30D34FFC9E2036E261E81A78E122AA3EF08FD3A5061A92B50109CF6547`; checkpoint SHA `435BF47349CE8F8613D1B74F82BAA7466AD284FFFB43BC037CCC15689A7B449E`; CPU/GPU comparison SHA `879B7A58A87CCF3DA7577457F7EB3269C11BC3369F479145546C3E6A867EAFAF`. Status is candidate-only / `not_acceptance=true`: 37/37 fiber-5 core nodes, 365.5 nm, m61, 401x401 square ROI, NR32xNphi64, 3x3 pixel area integration. Projected FWHM 3588.658 µm / 5442.758637 µm/nm = 0.659345 nm; ROI edge power 0.9956%.
- The square-crop profile and p51/127/201/401 width trend remain window-sensitive. The taskbook's frozen operator is rectangular cross-dispersion extraction with W from calibration-set 90% encircled energy; this result has no W90 and is not a valid local FAIL/PASS. Full details/limitations: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md`.


## 2026-11-03 fixed-extraction calibration progress
- Existing geometry-only schedule plan `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` SHA-256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78` binds candidate schedule SHA `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238`; it contains 25 nominal calibration fiber/wavelength rows (5 fibers × 200/300/400/500/600 nm), 1478 handoff-side calibration rows, and 794 holdouts. This is a plan only, not computed response coverage.
- Active calibration response pilot PID21112 is only f5/400nm/m56, 64×128 pupil, 201×201 crop, 3×3 pixel area quadrature. It has reached node 26/37 (latest `node_26.npz`, 2026-11-03 16:21:12; elapsed about 16538 s), with stdout `fwhm_projection_um` mostly null. No W90 or acceptance LSF is frozen from this single anchor. p601 is owned by the separate GPU agent; this worker has not launched a duplicate CPU calculation.
- Other live jobs at this checkpoint: v4 refinement PID18692 24/78; all-order 2nm PID26816 51375/75375; 1nm pilot PID11580 active; direct tilted-RS 128×256 PID26872 active without a result checkpoint. Do not infer completion from CPU time.
- p401 diagnostic interpretation and hashes remain in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md` (SHA-256 `419327AFDCF82E01138B24CEB0462194C5314EAC0B6642D8C4490F97F7155430`).


## 2026-11-03 p601 availability correction
- GPU agent could not sync a p601 checkpoint/result: alias missing, direct connection timed out, bounded read-only retry denied; no retries/submissions. Earlier partial PID/progress is unverified, not a completed p601 result. The local p401 result remains verified. GPU agent's read-only p101/p201 crop audit reports bitwise overlap and approximately 25.2% p201 summed power in central p101, so square-crop FWHM is strongly window-sensitive. Details: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/CHECKPOINT_gpu_p401_extraction_eligibility_audit_20261103.md`.


## 2026-11-03 fourth checkpoint-bound all-order prefix (independent verification)
- Snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T163147/attempt_01/`: 53065 source rows; checkpoint binds 53050 rows, excludes 15 post-checkpoint rows. Snapshot checkpoint SHA `C90A6B49716B45C5CE0373983746CC1D8777E0545A932910AB6E7BA079B0E14F`; full JSONL SHA `150F58A4D3EE7918B5A294EFD6B4EA1833B4EF1221393DD5DD0EBDE0D430E1CE`; full snapshot manifest SHA `CC04602E12B893252709FFD249932BC2F9B594111097D252001FF6B16B3D88BE`. I independently streamed the first 53050 lines: SHA exactly matches the checkpoint, 53050 unique keys, zero malformed rows/duplicates; last bound key f4/390nm/m111.
- Immutable bound output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T163147_53050/order_samples_checkpoint_bound.jsonl` SHA `1D15E0544EF100479E7A0A3669CD6A6293578597E0E1D974FFA2CF28499E8ED5`. Coverage audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T163147_53050/coverage_audit.json` SHA `A0B61EF16676CC2DC1408ECF55A14D0682A56E384A7A48BF92F81ED51C45F989`; manifest SHA `9D289F96302ED0DE47C7909C8B62A243B7587428B9360CA612AC647A0EAA838D`. It contains 699 complete fiber/λ pairs: f1/f2/f3 each 201 points over 200–600nm, f4 96 points over 200–390nm, f5 none. Across these completed pairs the finite 37-core × 16 interior-direction × all-order geometric union has zero sampled gaps and reported minimum 1.0000000000000016 (presentation should cap at 1 for floating-point roundoff). This is not continuous wavelength/NA proof, not physical obscuration/efficiency, and not optical LSF/FWHM acceptance.
- p601 remains unsynchronized/unverified: the remote runner was reported partially complete but no local checkpoint/result could be retrieved; SSH alias absent, timeout, one read-only retry authentication denied; no further attempts/submissions. The local p401 result remains the only independently verifiable GPU anchor.


## 2026-11-03 GPU cross-dispersion EE90 tool pilot
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/analyze_cross_dispersion_ee90_v1.py` and reproduction note; code SHA `8032779723E6E4D53F5CBF8F27198C385502A2C5A758DD8E031D0A647F46D1E0`. It computes exact geometric strip/pixel-square overlap fractions under uniform intra-pixel power, but this pilot used ROI-center approximation because p401 result metadata lacks calibrated PCHIP centerline.
- Output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/w90_pilot_p401_roi_v1/result.json`, SHA `3E88E0072BDEB9E6F9AE769BC439ACFF1EE6767E851F89FDA0411C914779840E`. f5/m61/365.5 nm candidate W90: p101 817.341 um, p201 1627.135 um, p401 CPU 3245.726 um, p401 GPU 3245.726 um; all report 90% of their finite ROI maps. Captured power relative to GPU p401 map is 6.333% / 25.128% / 100% for CPU p101/p201/p401. p401 edge-perimeter power is 0.9956%. W90 scales with ROI size, so this is ROI-sensitive and not a converged or frozen W.
- p601 status/results remain unverified: local p601 output absent; one direct SSH probe timed out and one bounded read-only retry failed public-key authentication. No remote command ran, no new attempt submitted.
- Fixed extraction calibration/holdout schedule remains uncomputed by this GPU branch; no full-band coverage or FWHM ≤0.020nm acceptance conclusion.


## 2026-11-03 最新运行与右半高交点勘误（16:47本机检查）

- 本次检查的六个进程均仍存在：PID 21112 固定提取校准响应（f5/400 nm/m56，NR64×128、p201、3×3像元积分）checkpoint为28/37；PID 9424 nested v3 checkpoint为250组；PID 26816 all-order 2 nm checkpoint为55,725/75,375；PID 11580 fiber1 1 nm pilot仍运行，checkpoint elapsed约11,532 s，schema未提供完成计数；PID 26872 direct tilted-RS单节点程序仍运行，已保存node19诊断文件但未见新的结果文件；PID 15696 adaptive v4 shard05（BelowNormal）仍运行。所有活跃作业均未重启/中断。
- v4基线checkpoint仍绑定旧输入，31/78→当前32/78，最新key `[f1,215.5625nm,m103]`；checkpoint SHA、runner及固定输入见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/checkpoint.json`。shard05独立stdout/stderr现为空且stderr为空；未完成组数以checkpoint为准，不将此有限筛查当全带验收。
- 全阶2 nm主扫描最新checkpoint 55,725/75,375；新bound snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T164147_54875/`包含54,875行、排除快照中checkpoint之后的3行，724个完整fiber-λ pair：f1/f2/f3各201点全带，f4从200至440 nm共121点，f5无。bound JSONL SHA-256 `87D8D09A49FA64315A27EAA81233228A3EA44A004460F0CECE54068E3DE79BC4`，coverage audit SHA-256 `47500596DA53F8ADF5128FC853C3BE1E9AC051D5B576C641D0F7FEAD8E1DB5FD`。有限37芯点×16个NA方向几何并集minimum=1.0、sampled gaps=0；不覆盖f5，也无连续域界、物理效率、完整实体遮挡或LSF证据。
- 新固定提取operator manifest：`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json`，SHA-256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`。扩展计划为1,519 calibration rows、794 holdouts、375 fiber/order branches；规定每支路`W_branch=max_i(W90_i)`，holdouts不用于调W。状态仍为`engineering_rule_pending_numeric_freeze`，不是已冻结的数值提取规则。
- 已确认v1/v2固定孔径校准脚本右侧半高插值旧公式错误：用了`(y[R]-h)/(y[R+1]-y[R])`，分母为负而导致交点落在下降括区左侧；正确写法为`(h-y[R])/(y[R+1]-y[R])`或`(y[R]-h)/(y[R]-y[R+1])`。不覆盖旧脚本/结果；旧报告FWHM标记`invalid-crossing`，从保存profile重新计算。检索到含旧表达式的代码：`v57_fixed_aperture_calibration_response_v1.py`、`v2.py`、`v3.py`、`v57_fullcore_direct_tilted_RS_extract_v2.py`至`v7_backend.py`、`v57_direct_tilted_RS_single_node_convergence_v1.py`和GPU compare脚本；也有控制脚本使用符号等价的正确形式，须逐文件判别，不能仅以关键词认定错误。
- CPU p101/p201 profile离线修正程序`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_fwhm_crossing_v1.py`生成`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v1/crossing_audit_20261103T164617.json`，结果SHA-256 `19F2B3DC21E908B6ED7A7491AB06B3226FD68667E95DA0C7320603DD80118AAA`。该快照p101为37/37、p201为28/37，checkpoint前后hash一致；共同节点1–28。旧式产生null/反向数分别为13/37和10/28，修正后均有交点；共同节点加权投影宽度p101=42.8510 µm、p201=47.0751 µm。它们是有限方窗内投影profile诊断，不是冻结W90提取LSF。
- GPU离线校核脚本`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fwhm_crossing_sign_v1.py` SHA-256 `B467C9408A2BB3EEA2E565F41AE9129A1A77793DAC61E282BF8DD72003261181`；结果`.../v57_gpu_migration_v1/fwhm_crossing_sign_audit_v1/result.json` SHA-256 `98F416066444547A4D4E5E4302FC04616F322E81CD029153845D3A28F52D7B89`。对已保存的方窗profile，修正后CPU p101/p201/p401 FWHM分别约0.166411/0.331713/0.661936 nm，较旧值增加约0.000851/0.000617/0.002591 nm；GPU p401也为0.661936 nm。ROI窗口敏感性仍未闭合，均不得判系统FWHM。
- calibrated-center W90 pilot `.../v57_gpu_migration_v1/w90_pilot_calibrated_center_v1/summary.json` SHA-256 `60F7CBB116497106FD875B2E79F344849F70A13A0929A3E813BD5BC5D871E0C3`只覆盖f5/m56/400 nm五个预期校准key中的一个：p101全37芯图W90=811.487 µm、9 µm像素全纳入宽度=819.992 µm，ROI边缘功率3.7655%，固定profile FWHM=0.00713344 nm。状态PILOT_ONLY，因缺其余4个校准行且ROI明显截断，不冻结W，也不能据此评价0.020 nm。
- p601远程结果仍无法同步到本机，标为unverified。既有远程GPU授权仍有效；此前两次只读连接分别超时和认证拒绝，因此在认证/外部连接状态发生变化前不重复同一失败尝试、不重复提交；状态变化后先只读核验GPU、数据盘和已有作业，再恢复计算。全带最终覆盖/分辨率仍未完成；所有几何结果限定有限采样，且实体遮挡、真实级次效率、W90收敛和fixed-extraction holdout仍待完成。


## 2026-11-03 v4 shard05进度更新（16:47）

- PID15696仍活跃，v4从32/78推进到34/78。最新完成组为f3@274.1875 nm / m80，37芯全节点及child angular grid已落盘。assigned/本次监测单阶的有限网格接受计数：child interior 23,969/54,464=44.01%；child rho1 2,194/4,736=46.33%；holdout interior 2,030/4,736=42.86%；holdout rho1 1,099/2,368=46.41%；legacy16 222/592=37.5%。正确面阵边缘余量最小−854.94 px。
- 这是所跟踪单阶在该 λ 的方向裁切结果；需同一λ/芯节点/方向与邻阶作逐ray并集、核查branch schedule和效率/提取，不能据此单独断言该λ无接收。保留`groups.jsonl`和runner的当前checkpoint/hash，不覆盖历史文件。
- 同一时间点其它checkpoint：fixed-aperture response v2仍28/37；all-order 2 nm为56,475/75,375；true-nested v3为250组；fiber1 1 nm runner checkpoint elapsed约11,532 s但未提供完成计数；direct-RS进程仍在，未写入比node19更新的result。全部活动进程保持运行。


## 2026-11-03 f3邻阶逐ray并集补充（v4，274.1875 nm）

- 当前v4同一(fiber, λ)下可配对的仅m79与m80。逐节点逐方向OR mask后，m79在child interior、rho1、holdout interior、holdout rho1、legacy16均无入阵样本；所以已计算的m79∪m80与m80自身接受比例相同：44.01%、46.33%、42.86%、46.41%、37.5%。m81未在当前v4该λ的group里，不能用已测两阶并集判定级次交接是否补齐，也不能形成波长级接收结论。


## 2026-11-03 16:48 CPU共同芯节点交点聚合复核

- 新离线程序`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_fixed_aperture_crossing_aggregate_v2.py` SHA256 `8699796751E1B9E126B1F9160D5004C461B87C6787F605537FEF9CE0506B4583`；复现说明`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_fixed_aperture_crossing_aggregate_v2.md` SHA256 `3EAB1DB1E73E47D6E52A12AD3CD7AE3D563A8704DE643760343F089F8C1FF875`。运行结果`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_fwhm_crossing_audit_v2/aggregate_crossing_audit_current.json` SHA256 `01E1EF3B909400830996B5E9348613374B330E0E1A328B070FFB47FA42958745`。
- p101与p201共同节点1–28，输入checkpoint读取前后哈希一致；旧式右交点落在下降括区外，旧加权profile FWHM均标为invalid。正确插值后的共同节点加权方窗投影宽度：p101 35.5386 µm，p201 47.0751 µm。与逐节点profile修正审计一致；不能当作W90固定提取LSF，窗口与全芯收敛仍未通过。


## 2026-11-03 第五份checkpoint-bound全阶前缀（16:53）

- Snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T165309/attempt_02/`原文件57,052行，checkpoint绑定57,050行并排除2行尾部。Bound输出`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T165309_57050/`：JSONL SHA-256 `322F90C03EB7D5C5FCEE8228A96996BE7A610DCA91584D579AE2A58ED13EFD80`；audit SHA-256 `160D6C03FDA7B0287644040A853B8DBE99B333E920C8F2A9EFA220F4FE2AB26A`。57,050唯一键，零重复/坏行，753完整fiber-λ pair：f1/f2/f3各201点覆盖200–600nm，f4共150点覆盖200–498nm，f5尚无。有限37芯×16方向×全部order几何union最小1.0000000000000016（舍入显示封顶1.0），sampled gaps=0；无连续λ/NA界、实体挡光/级次效率或光学接收/FWHM结论。
- 同时刻live checkpoint：all-order PID26816 57,375/75,375；adaptive v4 PID15696 36/78，最新f2@373.125nm/m62；fixed-aperture response PID21112仍28/37；nested v3 PID9424为255组。其他已核PID11580与PID26872仍活、无新result。所有作业未重启/中断。


## 2026-11-03 v4相邻级次同ray联合补充
- 新增分析：`work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v4_handoff_union_v1.py`；输入路径 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_prefix_adaptive_fullcore_refinement_f1_f3_v4/groups.jsonl` 与 `checkpoint.json`，脚本强制hash绑定。复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v4_handoff_union_v1.md`，输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f3_274p1875_v1/result.json`。
- f3@274.1875nm/m79–81，37芯节点的五种角采样层同ray联合几何接受率均为100%；m80单阶44.01%/46.33%/42.86%/46.41%/37.50%，m79为0%，m81为100%。m80最小边缘余量−854.94px，m81为+3056.11px。
- 这是级次交接处的一点局部离散几何证据，不具备连续波长/角度误差界、衍射效率/实体遮挡、全带接收或固定提取FWHM证据；主目标仍未完成。
- 当次脚本SHA256 `47032F67AB901E9CDAD04A3B813D133FF6C9873EBB52572833159B4BD4389AE8`，结果SHA256 `2AD2C27D363B40F9C39AB6A067C72CA68EA85611FEE2554E3BBDEDF6BFCF20F4`；分析实际完成并检查checkpoint hash绑定。


## 2026-11-03 17:06 all-order checkpoint-bound snapshot
- Live PID26816 all-order 2nm full-core scan was at 59,600/75,375 rows for snapshot `stable_prefix_snapshot_v2_20261103T170550/attempt_03`; the immutable capture held 59,602 rows, so two post-checkpoint rows were excluded.
- Bound prefix `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T170550_59600/`: 59,600 unique rows, zero duplicate/malformed rows, SHA256 `930BC9D31BF6CECA25877BCC18775FFD684EA19E0C87646B2E630C5CF9912FA4`; coverage audit SHA256 `333CCA8100BAC4C09A94C4F74AB1C31C91E55067FF0CDCC80277D6AEA441A568`.
- 788 complete fiber-wavelength pairs: f1/f2/f3 each 201 nodes from 200–600nm; f4 185 nodes from 200–568nm; f5 none. Finite 37-core-node×16-direction all-order union minimum `1.0000000000000016`, sampled direction gap pairs 0. This remains 2nm finite-grid any-order geometric union only, without assigned-branch/efficiency, body obstruction, or continuous-domain error bounds; does not prove receiver acceptance.
- Paired live work at this checkpoint: PID21112 p201 fixed-aperture remains 29/37; PID15696 adaptive v4 41/78; PID9424 true-nested v3 270/722; PID11580 f1 1nm pilot 17,225/20,819; PID26872 direct-RS node19 has no result file. All were reported responsive, no runner was restarted.


## 2026-11-03 p101/p201共同像元嵌套ROI审计（partial）
- 脚本 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_nested_roi_pixel_maps_v1.py`、复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_nested_roi_pixel_maps_v1.md`、结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_nested_roi_pixelmap_audit_v1/result.json`；脚本SHA256 `373302DF24F71EE43B8C2F01FBBE49BD8DCE4BDFB088E80F6D236442585D4854`，结果SHA256 `E58C75CC011B460651AF46A96B7027EAA39428EC066F489A34068C366D9B7239`。输入p101/p201 checkpoint SHA256分别 `EE18AD63B917C361657397BF92B4C2ACA3EE9DA7C1D7E5496ED06B890CC87FCA` / `14FD677D468A12E70D669CD9675ADEF972C0B280D17D8AC1339162170E07AF66`。
- p101 37/37、p201 30/37；同一30芯节点公共像元306,030个，映射逐点最大绝对差和相对差均0。面积权重p201能量中25.3068%在p101中央101²、74.6932%落于中央窗外环；p101/p201边缘像元能量均值3.7705%/1.9969%。
- 结论限于共同核心ROI一致性与裁切诊断：中心映射一致，p101截取能量显著；201²图外能量未知。不能冻结W90或评估最差FWHM。p201仍在运行，达到37/37后另作final对照。


## 2026-11-03 自适应级次交接局部结果
- 新checkpoint-bound分析：f1@215.3125nm/m101–103五类角采样的同ray几何并集均为100%；m102单阶26.58%–38.22%，m101=0%，m103=100%。结果见`work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_v4_handoff_union_f1_215p3125_v1/result.json`，SHA256 `D48CA6566E494F07C913164BE4BF2969871061CAF8E6695F91CE7136D1171036`。
- 该离散点结果仅作为级次交接定位证据，尚无连续波长/角度误差界、效率或FWHM收敛证据。

## 2026-11-03 partial ROI诊断重复产物
- Duplicate partial diagnostic (kept, not canonical): `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p101_p201_nested_roi_pixel_maps_v1.py` SHA256 `178A6C24163EBC7DDBD4CC1F8294975EC6BB9A25F7A8D1376D17C3B0427EC503`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p101_p201_nested_roi_pixel_audit_v1/partial30_20261103.json` SHA256 `BF5C189C914BF5A3B112EF04403D464ADB538B68F13DEBA8B0765E1E09930FAB`. Confirms same 30-node zero pixel mismatch and ~74.69% outer-ring share; retained as duplicate, canonical remains `audit_nested_roi_pixel_maps_v1.py`.


## 2026-11-03 17:12 — v4 adaptive refinement resume
- v4 shard05 completed normally at 43/78. Shard06 was launched only after confirming no v4 Python process remained and that the existing JSONL SHA matched the 43-group checkpoint. PID 9932 resumed the same frozen manifest with `--max-groups 12`; first new row reached 44/78 (f1@215.625nm/m101, elapsed 73.1 s, minimum corrected detector margin −4654.44 px).
- Current v4 checkpoint SHA `5C13C5E072A477FE817422147704FA529FF3E224BFA3369E9964D8B38AC2DEEF`; rows SHA `A811A46E09A7B41D35C93E3108AE1FE1219CA29796FB58A54C08A2BF14F1221D`; runner SHA `7D58A8F665E307356A181EF632AA8ADDD9E5AF386FF95E8733DF6EEA4FC26D4C`. This is selected finite-grid geometric refinement; no continuous wavelength/NA bound, optical efficiency, mechanical obstruction or fixed-extraction FWHM conclusion. Other active jobs continue; do not duplicate their inputs.


## 2026-11-03 f5全阶扫描增量证据
- 新审计 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py`，复现 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_live_f5_allorder_checkpoint_prefix_v1.md`，输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result.json`；检查点绑定行数61,225、JSONL前缀SHA `98F50DCAB82F56C10947CA858225F9ABF3189B75E600B385E3BCC0F322346588`，checkpoint SHA `A6ED60019D0D6CA9EDE528E9E2643BCA6E03884C6835A6527E8C8C70DFE0AA98`，审计结果SHA `97A3E73E34E8E547ACF41CACC17E186855091A8E28B298578A784C8AC0E894E5`。
- f5@200–210nm六个离散波长各有75阶完整记录；37芯×16 NA方向any-order几何并集均1.0、sampled gaps=0。仅低端离散几何点；f5其他波长、连续域边界、光学效率/物理遮挡及FWHM仍未验收。


## 2026-11-03 f5低端增量到216nm
- 输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_61400.json`（SHA256 `09ED8FACA8FE0AAB9427939F646D719E1357DD9A991239286F61556D4EF5B181`）绑定全阶输入61,400行前缀，SHA256 `708FB6389CEAA04FFFBB5CC8F21AC1DF44A11BA0EED56DEC48FB665196DDD7BA`。检查期间live checkpoint虽推进，但该前缀hash与启动时checkpoint一致。
- f5完整的9个波长点为200–216nm、2nm间隔，各自75阶次37芯×16方向any-order几何并集分数1.0且无采样方向gap。尚不足以代表其余f5谱段或连续域，级次效率、物理实体挡光与固定提取FWHM也未验证。


## 2026-11-03 f5低端扫描到222nm
- 追加结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_03.json`（SHA256 `0EFEDDF0C6C90BD4879F0E94D0464E76493C42BE7AEBDAA8CF991650142D5ADD`）：61,625行checkpoint-bound前缀SHA256 `A4975E77BAC0E6440136BF7F325E82A8C931876AD00FEDB02A725A69AC76CE16`。live runner在读取期间推进，但捕获前缀hash与启动checkpoint绑定。
- f5完整点200–222nm（12个，2nm间隔），每点有75阶；有限37芯×16方向任意级次几何并集=1、sampled gaps=0。全带扫描仍进行，其他f5谱段尚未完成；仍无连续域误差界、级次效率、机械遮挡或FWHM结论。


## 2026-11-03 f5全阶扫描增量审计至252nm（checkpoint-bound）
- 使用既有脚本 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_live_f5_allorder_checkpoint_prefix_v1.py`，对活跃run在审计启动时checkpoint绑定的62,725行JSONL前缀执行审计；运行期间live checkpoint推进，但前缀SHA与启动checkpoint内记录一致。结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_04.json`，SHA256 `DDDE33B9DCAA32D4E8A35819196C96D6B48B1E8A15E91C71E298DBB630FF7C7A`；输入前缀SHA256 `4DB8DC19A29FB25A6AE2F0F31A0293A3EF6F18E5875682077AFC6301E171E252`，启动/结束checkpoint SHA256 `89719C0D2784B96651FF2782B6C0986E73396BBC982368CAB2CED68BFEB6D94B` / `FD767B47FCC159385FA528AAD328E3F288FF187EB05AA11B3086BEA90F6F1CF1`。脚本SHA256 `AA923DD2BB0B83A58A70848EF3269A401969E503A4F3C6CB8BFD18D37BCCFA08`。
- f5有27个完整离散波长点，200–252nm、2nm步长；每点含37–111共75阶、37芯×16方向。任意级次几何并集面积权重分数最小值 `1.0000000000000016`，采样方向gap最大值0；重复/坏行均0。
- 结果仅支持该有限离散网格上的任意级次几何可达性，不含级次效率、实体遮挡、连续波长/NA误差界或固定提取FWHM，不能作为全带验收。


## 2026-11-03 17:22 snapshot (audited at 17:24) — all-order bound prefix through 62,500 rows
- Stable snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T172211/attempt_02/` captured checkpoint count 62,500; snapshot included 62,504 rows and the 4 appended post-checkpoint rows were excluded. Bound prefix `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T172211_62500/` has 62,500 rows, 62,500 unique keys, zero duplicates/malformed rows; actual prefix SHA256 `57484F149D646D45DEDD46B5846F85E56490A1DB20D623195A8D06F3D0A89A4E` equals expected checkpoint prefix. Coverage audit SHA256 `E77F253A58EA3F758051B2CF2D237C63EE5C25E9E974A83EF17F9F0C55D7F6C2`; manifest SHA256 `5D9E65FCC2BEB3F10170172A9DA205574F3ABA46CC758760E3D42C534F7DEE67`.
- Contains 828 complete fiber-wavelength pairs: f1–f4 each 201 points across 200–600nm; f5 24 points across 200–246nm. Any-order 37-core×16-direction finite geometry union minimum `1.0000000000000016` (serialized audit rounds/represents as 1), sampled gap pairs 0. Separate f5 audit `result_incremental_04.json` binds 62,725 rows and reaches 27 complete points through 252nm.
- Live state checked 17:24:26: all-order PID26816 at 62,850/75,375, f5@258nm/m64; adaptive v4 PID9932 at 53/78; p201 PID21112 at 31/37 with node31 last written 17:18:15. Other active local jobs: nested PID9424, 1nm f1 pilot PID11580, direct-RS PID26872 (no target output yet). Processes were live and CPU counters increased.
- Scope remains finite sampled any-order geometry only; no assigned-branch/efficiency/solid-body obstruction or continuous-domain bound, and no converged fixed-extraction FWHM. Continue scan; after 5-fiber all-order completion construct a new five-fiber adaptive manifest (v4 is f1–f3 only).


## 2026-11-03 17:26 live-run check
- Live checkpoint: all-order PID26816 at 63,175/75,375, f5@266nm/m104; v4 adaptive checkpoint 55/78. Its shard06 stdout ended normally after the requested 12/12 groups (`shard_finished`), stderr empty, and no v4 runner remained; shard07 resume requested after rechecking the unchanged frozen inputs/checkpoint. p201 remains 31/37, latest NPZ node31 at 17:18:15; process CPU continued increasing, so it is still running and was not restarted. Other running PIDs 9424 (nested), 11580 (f1 1nm pilot), 26872 (direct-RS; target output still pending) were responsive.
- No full-band FWHM or continuous coverage bound is available.


## 2026-11-03 17:29 — f5 checkpoint audit extended to 276nm; v4 resumed
- Existing `audit_live_f5_allorder_checkpoint_prefix_v1.py` generated `result_incremental_05.json` from a captured 63,550-row checkpoint prefix; the JSONL prefix hash `E807082465ECB1DFC296CBEC5C6D0E0FD21A45B2EFEDDCF82CF81F3B19AEF978` matched the checkpoint, and the live checkpoint advanced during the audit. Audit result SHA256 `D129A33DB034246169ECF628ED2629589AFC00FC8FCAF155607B95E411903EE2` (actual file hash: `D129A33DB034246169ECF628ED2629589AFC00FC8FCAF155607B95E411903EE2`). It contains 39 complete f5 points, 200–276nm by 2nm, 75 orders each; minimum finite any-order union fraction 1 and maximum sampled gap count 0; duplicates/malformed rows 0.
- After confirming v4 shard06 had ended normally at 55/78, stderr was empty, no v4 Python process remained, and `groups.jsonl` hash matched checkpoint `EB34DA3AC68851C73C3020CA334CA201D160513A2F2E64D7D78EE58B04B8E609`, resumed same frozen v4 runner with `--max-groups 12`, new stdout/stderr files, PID1000 at 17:28:16. Process verified alive; checkpoint still 55/78 at 17:29:12 while first group computes.
- Live all-order checkpoint at 17:29:12: 63,625/75,375, f5@280nm/m47. p201 remains 31/37 (node31 last 17:18:15) with live CPU process; no restart.
- f5 result is finite 2nm any-order geometric sampling only; it does not establish continuous coverage, assigned-order acceptance, efficiency, physical-body clearance, or FWHM.


## 2026-11-03 17:30 — p201 node32 checkpoint
- p201 fixed-aperture 400nm/m56 response reached 32/37 source-core nodes. `node_32.npz` SHA256 `4717F4E9957EF697D10ECCDB98CA289609F09544734AA67DD2F620AFF773C5B7`, 307,844 bytes, written 17:29:13; checkpoint SHA256 `A0BE28A94AB5B43CE70BE8B27D1B20E9504DB88564CE253D821DEF2A8A12EC08`; checkpoint lists 32 completed nodes and matching 32 NPZ files. PID21112 remained CPU-active. No `result.json` yet; this remains a single 400nm/order pilot and does not qualify full-band FWHM.
- Concurrent live counts at 17:30: all-order 63,825/75,375; v4 adaptive 56/78, PID1000 active; full-order PID26816 and other local runs remained active.


## 2026-11-03 17:33 — f5 checkpoint audit to 296nm; live counts
- Incremental f5 audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_06.json` binds 64,275 rows and prefix SHA256 `89A1D786E56065FA8CC2AFD1E315BF25EC07BD28443EEFA17A28A0EF982C8350`; checkpoint advanced during audit. Result SHA256 `44541FF2C598F64E958D13958342BDF2C193D6D07A050E11B3CC04DA48EEA0BB`. f5 complete 49 points 200–296nm at 2nm; each 75 orders, union minimum `1.0000000000000016`, sampled direction gaps=0, duplicate/malformed rows=0.
- Live check 17:33:55: all-order scan 64,400/75,375, f5@300nm/m102; v4 adaptive PID1000 at 59/78; p201 fixed-aperture remains 32/37, node32 at 17:29:13, PID21112 CPU-active. Other running workers: nested PID9424, f1 1nm pilot PID11580, direct-RS PID26872 with target node output pending.
- The f5 result is finite 2nm any-order geometric sampling only. No continuous wavelength/NA error bound, efficiency/body clearance, or full-band fixed-extraction FWHM conclusion.


## 2026-11-03 17:35 — f5 checkpoint audit through 302nm
- Audit `result_incremental_07.json` binds 64,550 rows; exact prefix SHA256 `9A323C8F871F2BD1DCDFE8C06FB612B58FD37A16DA66DB46AB8A0F4B9A269A06`, result SHA256 `556353BF0ABE75B7802DE6317AE3F6B04692B58837B90158B529679B394D6B28`. The live checkpoint advanced during audit. 52 full f5 wavelength pairs, 200–302nm at 2nm step; 75 orders per pair; any-order finite geometry union minimum `1.0000000000000016`, zero sampled gaps, duplicate rows or malformed rows.
- Live at 17:35:32: parent all-order run 64,600/75,375, f5@306nm; adaptive v4 60/78; p201 32/37. Processes remained active.
- This remains finite-grid any-order geometry, not continuous coverage, efficiency/obstruction or extracted FWHM acceptance.


## 2026-11-03 五纤自适应准备检查点
- 仍以 v57 independent Python validation 为目标；本阶段不宣称完成覆盖或FWHM。新增准备器 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/prepare_v57_fivefiber_promoted_adaptive_manifest_v1.py`（SHA256 `9F87F2E4083222619EB8931D99B0C7F0BF5D73E71716AFD2882B336EA6DB13F8`）、复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_prepare_v57_fivefiber_promoted_adaptive_manifest_v1.md` 与输出 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_promoted_adaptive_manifest_prep_v1/selection_manifest_prep.json`（SHA256 `2AE3BA1813FAA3B28F8FC34C24B6F5810B071AD38A25983B2E33879A1579D9BB`）。
- 输出基于v5选择器35个五纤键；每纤7个，原有3个full37、4个sentinel5；20个sentinel仅列为待promote full37。加入工作级次的m±1后共105个任务键。全阶主扫完成前该清单不代表最终覆盖集合，扫描结束后须从全量order masks中加入在阵的非候选阶及邻阶并重新生成冻结manifest。
- 检查时运行状态：all-order 64,650/75,375，f5@308nm/m60；v4 60/78，shard07 PID1000活动；p201 32/37，PID21112活动。以上进度是检查时快照，恢复前需重新读盘核验。v4仅旧f1–f3候选细化，p201尚未完成；不把有限网格any-order几何并集当连续接收，也不以ROI投影值作FWHM结论。


## 2026-11-03 17:37 — f5 checkpoint audit through 312nm
- Audit `result_incremental_08.json` binds 64,900 rows, prefix SHA256 `77E68112AA6907AE9AF5E9AABF013CC271B8B3B28AD4EB7FAD92648B98B8B2CB`, output SHA256 `D7920A89B44FE1503EE6BD10615C98344CF332E7380F7E01213C1F59B541F8C1`; checkpoint advanced during audit. It contains 57 complete f5 pairs 200–312nm by 2nm, 75 orders each; any-order union minimum `1.0000000000000016`, sampled gaps=0, malformed=0, duplicate=0.
- Live check 17:37:38: all-order scan 64,950/75,375 at f5@316nm; v4 adaptive 62/78; p201 32/37 with no new node since 17:29:13.
- Finite 2nm / 37-core / 16-direction any-order geometry only; no assigned-order continuous bound, efficiency/body losses, or extracted FWHM convergence.

- 新建后续五纤全阶后处理器 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.py`（SHA256 `206B703F279BA8E767C2BB836E1FC5445E21E3B9C57D7B809F291BDC36720534`），复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_build_v57_fivefiber_adaptive_selection_from_bound_prefix_v1.md`；仅静态编译/CLI检查通过，未运行。运行需完整75,375条immutable checkpoint-bound输入，当前扫描尚未完成；明确拒绝旧`min_edge_margin_px`并从探测器坐标重算margin。


## 2026-11-03 17:41 checkpoint-bound f5 audit incremental_09
- Audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_09.json` binds exactly 65,500 JSONL rows. Captured checkpoint SHA256 `C46FB964A4AEE2FC8FF10756C8B277604865F33DC452B12B2206E4815230F532`; scan checkpoint advanced during audit to SHA256 `2F53E761C563C430355BDEA9E576C88782D4C36D31879BD781B91F9FD12D6B85`. Exact prefix SHA256 `3E383B76115EDC61BB616DDD3499E7F13B5987E1EC0D0614071CB2EC7CEBA88C`; result SHA256 `679E3908A68BC79E9154D91F0F837EC85D764E383CB76AEE7A1F5504F739873D`.
- f5 has 66 complete 2nm wavelength groups from 200 to 330nm, each with all 75 orders and the 37-core-node / 16-direction finite masks. The sampled any-order union minimum is `1.0000000000000016`; maximum sampled direction gaps=0; malformed=0 and duplicate=0. Source node table SHA256 remains `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`.
- Live check 17:41:06: parent all-order scan 65,575/75,375 at f5@334nm/order43; adaptive v4 64/78; fixed-ROI response 33/37. Relevant Python processes were responsive and CPU-active. This audit remains finite-grid any-order geometry only; it proves neither continuous full-band coverage nor obstruction/efficiency nor extracted FWHM.


## 2026-11-03 17:42 live continuation
- Rechecked the active all-order scan at 65,800/75,375, current f5@340nm/order51, checkpoint SHA256 `A06798284C007549CCF767FEF1B9B984C1BBBDE8BD3FB9E0661F398960335DEF`. Fixed-aperture response remains 33/37, checkpoint SHA256 `9994E50F6BE2FD93F278AF90028DBD3D61E07EB718692DE5DD1DE44CA935A68B`. PIDs 26816, 21112 and 1000 were responsive; CPU time had increased.


## 2026-11-03 direct tilted-RS p401 node19 audit
- PID 26872 is absent. Its target output directory, initially reported empty, now contains `checkpoint.json`, `node_19.npz`, and `result.json` written at 17:45:20–21. Node 19 completed (1/37); result status is `SELECTED_NODE_DIAGNOSTIC_NOT_FULLCORE`. No dedicated stdout/stderr or exit-code record was found, so the OS-level exit mode cannot be proven; the selected-node numerical result is persisted.
- Immutable source artifacts: p401 result SHA256 `7C4FFF20941CB6463AC91DC54AD982830FC3D36F02A464C6B83148116EA2464A`, checkpoint `2E88F4F2999103DF204EC1BD77BE3F00F90D6903349DF5E11192DA67A69847F2`, NPZ `AB3688038699520AC2BFEE6C7A7FE1E4B14C7A28DFD9E96E1035C0DDB0BCF9B0CD`; p64 result SHA `85842CBBE096E87DEFB94E1F4605E4D87F78A291D7362301B49DCB6DC6B2321C`.
- Offline audit used the corrected falling-edge interpolation on unchanged saved profiles. p64→p128 corrected widths are 3601.032→3588.880 µm; the difference is not convergence evidence: peak shifts by −1269 µm, absolute pixel-map integral ratio is 0.250674 (−74.93%), and both crossings are near the fixed ±1804.5 µm ROI edge. p128 perimeter energy is 0.99575%. Classify as ROI-limited selected-node diagnostic, not full-core/optical FWHM or pupil convergence.
- Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_direct_rs_p401_node19_profiles_v1.py`; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_direct_rs_p401_node19_profile_audit_v1/result.json`; see its REPRODUCTION file. Script/result are L1 post-processing; no acceptance conclusion. Do not repeat this calculation. Next useful optical step is to resolve the frozen calibrated-center/cross-dispersion extraction extent and ROI capture before any further pupil-grid run.


## 2026-11-03 17:49 live continuation after profile audit
- All-order scan checkpoint advanced to 67,150/75,375, f5@376nm/order95, checkpoint SHA256 `159719BDE07C9264185BD761C04C3C12C00AB4CD8FB956388BF508A90EB1490F`. p201 remains 33/37 (checkpoint SHA256 `9994E50F6BE2FD93F278AF90028DBD3D61E07EB718692DE5DD1DE44CA935A68B`); nested v3 is 310/722, status running, checkpoint SHA256 `4946DA2BA594584CF2EBA1F9B2E984261DDD7B9C4ADB756ED0D253E9A9523C16`. PIDs 26816, 21112, 9424, 11580 were responsive with CPU time increasing.
- The completed node19 direct-RS profile audit is now recorded in sources/log and the analysis-code index. It is diagnostic only because the line crossings are crop-limited and the two pupil levels disagree in peak position and captured integral.


## 2026-11-03 fixed-extraction definition and live recovery checkpoint
- Formal source review: `wiki/01_Projects/TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01.md` P3 requires an independent calibration to produce and freeze extraction window and wavelength solution before test spectra; it provides no numeric cross-dispersion width, fractional-pixel rule, W90 criterion, or handoff blend. The candidate rule in `wiki/01_Projects/MULTIFIBER_ECHELLE_FIXED_EXTRACTION_RULE_V1.md` is therefore reproducible but conditional, not a taskbook-prescribed operator.
- Operator manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fixed_extraction_operator_manifest_v1/manifest.json` SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`: branch key fiber/order; independent chief-ray centerline and monotone PCHIP; smallest symmetric cross-dispersion strip capturing ≥90% of each calibration response; freeze `W_branch=max_i(W90_i)` across calibration rows only; holdout 794 rows cannot tune W; retain edge/outside-ROI losses; no response renormalization. Schedule: 41 nominal-expanded + 1,478 handoff-side = 1,519 calibration rows, 794 holdout, 375 branches. Numeric freeze remains pending (`frozen_W_um=null`, ROI progression p201/p401/p601+, W90 convergence tolerance null); 90% and max-over-calibrations are explicit engineering choices, not pre-existing project acceptance thresholds.
- Live p201 run `.../v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3/` is at 34/37; checkpoint SHA256 `644E2B1F8B57D0FA9D865A9FD1BECAF1637BFC859C839C460E6EE7AFA53C6E5`, 34 node NPZ files, PID 21112 active. Most recent two node durations imply roughly 27 minutes for the final three nodes, highly approximate. No p201 final result yet; do not restart. After 37/37, verify hashes/input identity against p101, run the canonical nested ROI audit, then decide whether p401 is needed based on W90/capture change.
- Live all-order scan checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/checkpoint.json` SHA256 `5A8F0672C231E1CF6E84A87DDA93DC175EE7F8FDF80C83B2D60CE907653096`; 67,500/75,375, current fiber5/386nm/m80, PID 26816 active. Nested handoff v3 remains 310/722 (checkpoint SHA256 `4946DA2BA594584CF2EBAA0D7AD8F9E261DDD7B9C4ADB756ED0D253E9A9523C16`, PID9424 active). These remain finite-grid geometry evidence, not optical acceptance. Do not build final selector against live JSONL; wait for completion and exact-bound immutable snapshot.


## 2026-11-03 live update after formal extraction-rule review
- No acceptance operator is numerically frozen. Taskbook P3 mandates independent calibration/freeze but no numeric aperture. Candidate manifest SHA `4107687B...AEB95B4` defines W90 and branch maximum over calibration responses; status remains pending, W fields null.
- Live checks: all-order 2nm 68,400/75,375 at f5/410nm/m105, PID26816, checkpoint SHA `BE8EA6AB...40D914`; p201 f5/400nm/m56 remains 34/37, PID21112, checkpoint SHA `644E2B1F...53C6E5`; nested finite-grid handoff is 320/722 at f3/232.375nm, PID9424; f1 1nm envelope pilot v4 is 20,025/20,819 at f1/590nm/m67, PID11580. All are active; no task was restarted. The p201 run has CPU growth but no new node since 34, so node35 remains in progress; there is no p201 result.json yet.
- Prepared next actions only: after p201 completes, verify all 37 NPZs/checkpoint/input hashes and run `audit_nested_roi_pixel_maps_v1.py` into a new output path; decide p401 only from full-response W90/ROI residual. After all-order scan completes, make an immutable checkpoint-bound snapshot and run the prepared five-fiber selector; never use live JSONL or the f1 pilot as final full-band coverage.


### Hash clarification for 17:55 live update
The abbreviated hashes in the live update above are only shorthand. Exact checkpoint SHA256 values at the same read were: all-order `be8ea6abb69ac5f7b10fab5215bd071277a41aab27ac1cb1fdde904beb40d914`; p201 `644e2b1f8b57d0fa9d865a9fd1becaf1637bfc859c839c460e6ee7afaa53c6e5`; nested v3 `4400f3e4d5c4d5cd9c8616600229c6dbbac837b4e8d4ccc6c6300169463300ff`; f1 1nm v4 `9479c20e3db07f703f801e2f7dcc393df900f474b03c6cadd72822cbf649ed36`.


## 2026-11-03 17:56 checkpoint-bound f5 audit incremental_10
- Audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_10.json` binds 68,625 JSONL rows; captured checkpoint SHA256 `B90F76D1C3904D9D90E01A4F1C5F4894D22A9CC90B863738B389CCC8BF3A85C5`; end checkpoint SHA256 `624EE82A9FDCB9D4B52E757B7156306CB88C6A397AF02457C22717F3C6F2CF9F`; exact prefix SHA256 `201151D0E512E4396E1F5A38025582FBAB596349C4EA1C61B31FC7CCB21F10BE`; output SHA256 `4F6395C16BA8940851E63F112BB20811C2639932A519DC464F8418097A0DA2BD`.
- f5 has 109 complete 2nm groups, 200–416nm; each has 75 orders. Finite sampled any-order geometric union minimum `1.0000000000000016`, sampled gaps=0, duplicates=0, malformed=0. This does not establish assigned-order continuous coverage, efficiency, obstructions, or FWHM.
- At 17:56:31 the live all-order checkpoint advanced to 68,700/75,375 (f5@420nm/order38). p201 remains 34/37; the f1 1nm pilot is 20,125/20,819. Corresponding Python processes were active; no rerun was started.


## 2026-11-03 f5 checkpoint-bound all-order increment 11
- Verified existing output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_11.json`, SHA256 `0E659FAD8DC590A9D495C8E7EACBFC1E43DDFE82D807F4AE307EE7390C14D4D2`. This audit binds exactly 69,450 rows using prefix SHA256 `07F428578A61C6DF719871B43D34624EF634C943848CA932C4E05D106B515F62`; the live checkpoint advanced during the audit (start/end checkpoint SHAs are in the result).
- It contains 120 complete f5 wavelength pairs from 200 to 438 nm, each with all 75 orders and the finite 37-core × 16-direction sample. Sampled any-order union fraction is numerically `1.0000000000000016` (roundoff above 1), with zero sampled direction gaps; do not report >1 physically. The remaining 81 wavelength groups in this prefix are incomplete because scanning had not reached them. This is finite-grid geometric any-order union only; no assigned-branch, continuous λ/NA, physical-body obstruction, efficiency, extraction, or FWHM qualification.
- Existing live scan is preserved and continues.


## 2026-11-03 recovery checkpoint 18:01–18:02
- The earlier root checkpoint at 69,650/75,375 (f5@446nm/order38) advanced while being read. Current authoritative all-order checkpoint is 69,775/75,375, current f5@448nm/order92, mtime 18:01:38, SHA256 `2409db9826b280ae0475bd3eb6950119108585168213a99830757870a03695e8`; PID26816 is active.
- p201 is still 35/37, checkpoint mtime 17:57:59, SHA256 `0b75cde328def64680e3fbae3ba443f18b472efdab24cd83b5e66b34d7bc4493`; PID21112 remains active and CPU time is increasing. No final result is present. Do not restart.
- Nested finite-grid v3 remains 325/722, PID9424 active. f1 1nm candidate-envelope pilot v4 is 20,425/20,819 at f1@595nm/order92, PID11580 active. Both are pilots/finite screening, not full five-fiber acceptance.


## 2026-11-03 f5 all-order incremental_12
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_12.json`, SHA256 `E9DF35BF1125AA739BF0866D4CB5B18B8668283B271CD2FC6461F65497167FDD`. It binds exactly 70,000 rows with prefix SHA256 `CF3833F46887DEED9795843386A6EA3AB239BC67AF88C536DC269999A9AAF283`. There are 127 complete f5 pairs, 200–452 nm; 74 subsequent wavelength groups remain partial in this checkpoint. Duplicate and malformed row counts are zero.
- For complete pairs, finite 37-core × 16-direction any-order geometric union minimum is `1.0000000000000016` from floating-point roundoff, with zero sampled direction gaps. Clip display at 1.0; this is not branch-assigned coverage, continuous λ/NA, physical obstruction, throughput, or FWHM evidence. Checkpoint advanced during audit.


## 2026-11-03 f5 all-order incremental_13
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_13.json` SHA256 `D43850F7EFAE703F71D94E7D98E3261AD21162F690636249F59BD568B30B6F02`. It binds exactly 70,300 rows with prefix SHA256 `E2D432F2A4B283B5D98189964607B07AC37A20486A00740CA8A9E10F51382E64`; 131 complete f5 pairs cover 200–460 nm, with 70 subsequent wavelength groups partial at snapshot time. Duplicate/malformed counts are zero.
- The sampled 37-core × 16-direction finite any-order union minimum is `1.0000000000000016` (roundoff; cap displayed value at 1.0), maximum sampled direction gaps 0. This remains geometric finite-grid any-order evidence only; no continuous λ/NA, assigned-branch, physical obscuration, efficiency, or fixed-extraction/FWHM conclusion.


## 2026-11-03 f5 all-order incremental_14
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_14.json` SHA256 `47AF0AD225CC1E70EC014B77965BAACC82B77E828778BA5B13118090554598A0`; exactly 70,750 checkpoint-bound rows, prefix SHA256 `95EC679FB22D32AAB2E2EE36103D8CB14F2575E031EB158379A1F401FD222DCF`. It covers 138 complete f5 pairs, 200–474nm; 63 later wavelength groups are partial at that prefix. Duplicate/malformed counts are zero.
- Finite 37-core × 16-direction any-order union minimum remains `1.0000000000000016` (floating-point roundoff), with zero sampled direction gaps; this is only a finite-grid geometry result.


## 2026-11-03 f5 all-order incremental_15
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_15.json` SHA256 `0F47155D0532A22CF5E0A25740D5E9A9D8F87F0BCC9BDA8D0FC0E6E1001F0426`; it binds 71,250 rows with prefix SHA256 `A32AE160EA84505C0ABB46BCB580CDB98D9109FF882A5229F5691B7101CAB63E`. The bound prefix has 144 complete f5 pairs (200–486nm) and 57 later partial wavelength groups; duplicate/malformed rows are zero.
- Finite 37-core × 16-direction any-order union minimum is `1.0000000000000016` (floating-point roundoff) and sampled direction gaps are zero. This remains finite-grid geometric screening only, not continuous band/NA or taskbook A/B acceptance.


## 2026-11-03 f5 all-order incremental_16
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_16.json` SHA256 `A56D46D1BD89AD2FE660D842E5F76BF4907CCA22929AE3C632E958E46E04B18B`; it binds 71,525 rows with prefix SHA256 `54066957E0A01777FDDC07769EDF02D3800C405CE32F5C9A6E2B8ACD41D30E65`. There are 148 complete f5 pairs (200–494nm) and 53 subsequent partial wavelength groups; duplicates/malformed rows are zero.
- Finite 37-core × 16-direction any-order union minimum is `1.0000000000000016` (roundoff) with zero sampled direction gaps; this is geometry screening only.


## 2026-11-03 f5 all-order incremental_17/18
- Incremental_17: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_17.json`, SHA256 `26287C3262D4CC79C9C7B676B6A57DF828588070B0120AF76AA82E58F5B2987F`; checkpoint-bound prefix 72,475 rows, SHA256 `72569A6A9A363E1E8F1E11B76FA33459405BD11CCB4D90BA630564A14C5FA7C1`; f5 has 161 complete 2nm wavelength pairs (200–520nm), 40 trailing partial groups.
- Incremental_18: same directory `result_incremental_18.json`, SHA256 `64EEF9DFDBA260EB837DFA38B953B9B713AEC6449E40FAA301C63AD31A356292`; bound prefix 72,950 rows, SHA256 `0E60B815D1E005EF790E3A35B05391CE64D20D7436DADBF1771C93DB130482C6`; f5 has 168 complete pairs (200–534nm), 33 trailing partial groups. Both report zero sampled gaps, duplicates, and malformed rows; minimum any-order union `1.0000000000000016` is roundoff and should display as ≤1. This is finite-grid all-order geometry, not assigned-order/continuous-NA/obstruction/efficiency acceptance.

## 2026-11-03 f1 1nm finite-geometry pilot integrity audit
- `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_1nm_pilot_v4_completion_v1.py` SHA256 `3C868E685ED202C0A46AA323E5549F4240C3138BD9E6B38994519C225C8B607B`; execution result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_f1pilot_v4_completion_audit_v1/result.json`, SHA256 `9110D306E26093B2BCDDAA572BFB5A7D24643CCFED312D93DC116D792337095E`; all audit checks passed. The f1 pilot binds 20,819/20,819 order rows (4,729,076,176 bytes; raw SHA256 `69878312682C20B558DF140246281D024883D6382A1F7FEF7D4B3A891E7DE952`), 401 one-nm cells from 200–600nm, coverage SHA256 `3B4820110556F946F3E058EBE74676E9F7FBEFC7F0733837433807EE9A9040AA`; assigned and expanded union fractions are all 1.0 on the finite 37-core-node ×16-direction grid. 12,324,848 rays include 11,086,976 classified nonpropagating-order rays; unresolved/recovered exceptions are 0. This is f1-only geometric screening: no continuous interpolation bound, physical bodies, order efficiencies, PSF, frozen extraction, or FWHM.

## 2026-11-03 f1 adaptive geometry refinement plan and run
- Plan builder `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/build_v57_f1_adaptive_refinement_plan_v1.py` SHA256 is recorded in the current code index; its manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_1nm_adaptive_refinement_plan_v1/selection_manifest.json` SHA256 `902B56BF2E01D47160E6B57B59400E6E9294E298B309D2BB89525CEB03A22E77`. It derives 24 priority f1 handoff brackets (from 148 available), the 15 lowest corrected schedule centerline margins, and endpoints; direct 0.0625nm samples include each selected order and m±1. Lowest corrected centerline case: f1/m102/215.5nm, 0.51587px, using detector XY and `(36.864-max(|x|,|y|))/0.009`, not legacy margin fields. 520 unique task keys are planned.
- Runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_f1_adaptive_refinement_v1.py` is syntax checked and running as session 58289; latest observed 90/520 tasks at 57.9s, output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_v1/`. Do not count this partial run as a result; it is f1-only finite geometry.

## 2026-11-03 p201 full-core ROI audit
- p201 f5/400nm/m56 completed 37/37; `result.json` SHA256 `CD19DDE08BD17CD6324AF5D493CE1567ACF68D06C58861E250520638FBF2FCE1`; checkpoint SHA256 `3ECB8FDF88412239721A9C0F73DDF1486F6067F4A0CB6159FD2ED42522CA90D0`. Result status `FULLCORE_PIXEL_INTEGRATED_CANDIDATE_ANCHOR`, `not_acceptance=true`, projected profile FWHM 44.32182um, ROI edge fraction 1.99692%, 201×201 pixels.
- The 37-node nested ROI audit output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_nested_roi_pixelmap_audit_v1/result_p101_p201_complete_20261103.json`, SHA256 `1CFB1ADEB66F2860E745FA00314BBACC0E75FA2472D3083B58D0E1616E84D4E8`. It confirms all 37 common nodes, 377,437 common pixels bitwise equal; only 25.3249% of p201 weighted energy lies inside p101's 101×101 ROI and 74.6751% is in p201's outer ring; mean p201 border pixel energy 1.99693%. p201 still has material response at ROI edge and energy outside p201 is unbounded. This duplicate locally generated result has identical SHA to the independently generated canonical root result; canonical path above. Do not freeze W90 or use this projection width as instrument FWHM. Prepare p401 but coordinate with GPU agent before launching any duplicate CPU run.


## 2026-11-03 f5 all-order incremental_19 and live status
- Incremental_19: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_19.json`, SHA256 `CD3E2D473B2D11BFF458ECCF797C637D54A0BAED7C85BB17948E9DD6B93E85BC`; it binds 73,600 rows, prefix SHA256 `3B45B98D26F037D527422B9AC7CCAC06BE31285ABE14BBBC4D726F1550577A16`, 176 complete f5 2nm points through 550nm, 25 later partial groups. Minimum finite any-order union `1.0000000000000016` is roundoff; zero sampled gaps, duplicate rows, and malformed rows. This remains a finite-grid all-order geometric checkpoint, not a full-scan result.
- Latest all-order checkpoint independently read after incremental_18 was 73,625/75,375, at f5/554nm/m54, SHA256 `D0289A604F2DC64371BD057313E622BF4FE7271841C246D6D829AFFB2AD505B5`; later root checkpoint-bound audits may supersede it.
- f1 adaptive run is active under execution session 58289; latest observed 170/520 tasks, elapsed ~108s, with output/checkpoint in `.../v57_f1_adaptive_refinement_v1/`. This reports interim finite-grid geometry only; wait for 520/520 and hash audit before analysis.


## 2026-11-03 f5 all-order incremental_20
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_20.json` SHA256 `141ADAE877A55332EDF60142FFFD582A72AA634D1733752679E5049013A579E5`; bound prefix 73,925 rows, SHA256 `D742104BFAAFD4118A155D04891009EB27FA047CF7DFB1ABD73D9207CD7B0FFB`, with 181 complete f5 pairs (200–560nm) and 20 trailing partial groups. Finite any-order union minimum 1.0000000000000016 is roundoff; zero sampled gaps/duplicates/malformed rows.


## 2026-11-03 f5 all-order incremental_21
- Verified `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5_live_allorder_prefix_audit_v1/result_incremental_21.json` SHA256 `CC18C00BAE215D4B09B32C76D64FFAD09D572F6FDDDF2A6602D1525CFD8054B7`; checkpoint-bound prefix 74,450 rows, SHA256 `6DADA09F66A94B8E67828A715F76A14FDD20A7A11CB52E877BC32DE979D5BF98`, f5 188 complete pairs (200–574nm), 13 trailing partial groups.


## 2026-11-03 f1 adaptive 0.0625 nm verification and p401 launch
- The f1 adaptive runner completed 520/520 unique tasks. Audit code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_f1_adaptive_refinement_v2.py` SHA256 `9708AA697A05A493F966EDA8A127A761E048A786A62B1D0874BD06E67682B27D`; audit result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f1_adaptive_refinement_audit_v2/result.json` SHA256 `AA73667CC631555375B748F84360F39EAA502A26C6CD6F5D8CCD7926E37AE545`. Exact 520 keys, 37 core nodes ×16 directions (307,840 rays), state totals valid; unresolved exceptions=0. Selected-order unions were 1.0 in all 174 sampled wavelength groups. Single-order fractions range 0–1; several neighbor orders are wholly outside-array/aperture-clipped near transitions. Integer-wavelength comparison to the f1 1nm pilot is complete only for 8 of 16 overlapping groups with all assigned orders present; those have zero union delta. Eight incomplete order sets were excluded, not counted as gaps. No per-ray XY/margins were retained, so this does not bound refined edge margin. Finite f1 geometry only; no continuous λ/NA bound, bodies, order efficiency, diffraction, W90 or FWHM. Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_audit_v57_f1_adaptive_refinement_v2.md`.
- Started the authorized independent CPU p401 response using `v57_fixed_aperture_calibration_response_v2.py 64 128 401 3`, BelowNormal, PID 14836, at 2026-11-03 18:25:58. New output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`; launch stdout/stderr under `.../v57_fixed_aperture_calibration_response_v2_p401_cpu_launch_v1/`. At launch check it was alive, CPU 33s/RSS 145MB, logs empty and no result/checkpoint yet. It is a continuation of the p201 crop-convergence diagnostic; p201 was not ROI-converged (border response ~1.997%), so W90 remains unfrozen.
- Current all-order scan remains live. Latest authoritative message read 75,325/75,375 at f5/600nm/m61, PID26816. Do not freeze a full snapshot until complete 75,375 and the output/checkpoint hashes and task key coverage are independently verified. This scanner is finite-grid geometry only.
- True-nested finite handoff runner remains live at 360/722, PID9424, last key f3/300.375nm/sentinel5; it is a wavelength/NA screening layer, not full-core acceptance.


## 2026-11-03 latest recovery status 18:28
- The all-order trace rows reached 75,375/75,375 at f5/600nm/m111. Checkpoint-bound raw SHA256 is `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`; resume stdout reaches the same final count, and resume stderr is empty. PID26816 remains alive in finalization (RSS about 3.17GB); `coverage_by_fiber_wavelength.jsonl` has just been created but is still 0 bytes, and no final summary/exit was yet observed. Do not treat the scan as fully finalized or snapshot it until writer exits and row count/hash/schema and all 75×201×5 keys are checked. The directory's older `stderr.log` records an earlier attempt's permission error; it is not the current resume stderr.
- PID14836 is active on the separate authorized CPU p401 run (64×128 pupil, 401² ROI, GL3), launched 18:25:58 BelowNormal. The target directory exists but has no node files/checkpoint yet; launch logs are empty at this read. Do not restart. p201 remains the prior nonconverged diagnostic: nested audit showed 74.6751% of p201 energy outside the p101 inner crop and ~1.997% p201 border energy. W90 remains unfrozen.
- PID9424 true-nested handoff screening remains live at 360/722 groups, latest f3@300.375nm/sentinel5, finite screening only.
- f1 adaptive v2 audit is complete and indexed; it does not replace five-fiber full-band work. Overall acceptance remains pending: no continuous λ/NA bound, no physical body model or order efficiency, and no accepted fixed-extraction LSF/FWHM across the band.


## 2026-11-03 completed all-order 2nm scan, independent audit and five-fiber selection
- Full scan exited after writing 75,375/75,375 order rows and 44,622,000 compressed ray traces (5 fibers ×201 wavelengths ×75 orders, 37 core nodes ×16 directions); 1,005 fiber-wavelength cells cover 200–600nm at 2nm. Immutable snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_fullcore_primaryNA_2nm_v1/stable_prefix_snapshot_v2_20261103T183120/attempt_01/` binds all rows and checkpoint (no excluded tail); snapshot coverage audit SHA256 `71759545F92B2371246B2859062E46D1FA1043EA0E533DCDB598646DF24F8AF2`. Bound copy `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_checkpoint_bound_prefix_20261103T183120_75375/`: exact 75,375 rows, prefix SHA256 `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4`, zero tail rows; bound coverage audit SHA256 `8FB5B419501B0A2311BC898B10BC6FB308E6B3921BB3635F0F1DAA237C6F82F3`.
- Independent audit runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_allorder_complete_integrity_v1.py` SHA256 to be recorded after final hash; result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_complete_integrity_audit_v1/result.json`, SHA256 `1737A1C2A5C98D6BE319F112E58A6899A171398C8B6C6F3F17E49E1C2AE051D3`. Audit verified exact 75,375 keys, all 37×16 masks/counts, zero malformed/duplicate/unexpected records, 44,622,000 trials, and raw/checkpoint/summary/coverage SHA binding. Mask-based recalculation found finite any-order union=1.0 and candidate-schedule union=1.0 in all 1,005 cells (0 sampled gaps). This is not a continuous λ/NA proof, not physical obscuration/efficiency, and not diffraction/LSF acceptance. It deliberately ignores legacy `min_edge_margin_px` fields because those units are known invalid.
- Five-fiber adaptive selection was generated from the full checkpoint-bound copy: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_selection_from_bound_prefix_v1_20261103T183120/selection_manifest.json`, SHA256 `3743C0487BDE36648B36DBDF2547A2B9FA84333832474135532C49A97B63E0B7`; it selects 19,920 unique full37 fiber/λ/order tasks, covering 722 handoff brackets and 685 2nm mask/transition cells. This is a task manifest, not executed refinement. Manifest marks 27,773,440 legacy exception directions as unclassified; those remain unclassified pending the separate exception retrace/classification runner. Do not report them as proved obstruction or accepted paths.
- p401 is active separately under PID14836 (64×128 pupil, 401² ROI, GL3, f5/400nm/m56), launched BelowNormal at 18:25:58; target directory `.../v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`. It has not emitted the first node checkpoint at latest read (CPU ~402s/RSS ~147MB). p201 was not ROI-converged, therefore W90 is still not frozen.
- Nested handoff v3 remains active at 360/722 groups, PID9424. It is finite wavelength/NA screening only. Fixed-extraction FWHM across full band remains uncomputed; overall result is not a PASS/FAIL determination.


## 2026-11-03 audit hash correction and active follow-up runs
- Exact SHA256 for `audit_v57_allorder_complete_integrity_v1.py` is `2B3AB63F0E93DA5F986E2A0DE07556B7B3F7B4342F6BF88A87A442D17796E2DC` (the earlier log phrase “to be recorded after final hash” is superseded by this line).
- Five-fiber adaptive runner v1 was preserved after a preflight-only failure caused by exact status-string matching; no rays were traced by v1. Corrected v2 runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_fivefiber_adaptive_refinement_v2.py` SHA256 `C45170D105DBACB3C61CB66F6A809953D1CB1364DE2042C5A4687E9B5BCA608D` accepts the documented status prefix and verifies the bound manifest and data hashes before tracing. PID19976, BelowNormal, started 18:35:33; output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fivefiber_adaptive_refinement_v2_20261103T183120/`. Latest verified checkpoint 75/19,920 tasks, 53.5s; stdout and stderr clean. Rough ETA is several hours at the measured pilot rate.
- Full legacy exception re-trace/classification is active as PID10668, BelowNormal, started 18:36:24 using existing `audit_v57_allorder_exceptions_v1.py --classify`; output is isolated in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_allorder_exception_classification_v1/` and logs in `.../v57_allorder_exception_classification_run_20261103T183700/`. At last check it was still streaming the input and had not written its first 10-group checkpoint. The exception count is not interpreted as physical obscuration pending this classification.
- p401 remains active as PID14836, BelowNormal, no result/checkpoint yet; about 10min elapsed, ~149MB working set, consistent with a large first 401² node. Do not restart. Nested v3 PID9424 continues.


## 2026-11-03 follow-up live checkpoint 18:38
- Five-fiber adaptive v2 PID19976 advanced to 200/19,920 selected tasks after 140.7s; JSONL prefix currently SHA256 `92095929029E51139605B1118F45ACD461A86A7B31F07F1FF265DBC02049064D`, no stderr. Measured pace is about 1.4s/task at this early stage; total ETA now estimates about 7.8h, subject to order/state variation. Keep the process and checkpoint; do not duplicate.
- Exception classifier PID10668 completed its initial scan of the static JSONL and found 46,915 exception-bearing groups (27,773,440 direction records); it has re-traced 390/46,915 groups in 76.6s, first-classification log is clean. Rough initial ETA ~2.6h; update after seeing mixed/unclassified groups. These are legacy exception tags, not physical blockage until classified.
- p401 PID14836 remains active, CPU ~683s/RSS ~150MB, no first node file/checkpoint yet. About 11min elapsed; expected first node is much heavier than p201 due to the 401² crop. Leave it running.
- Nested handoff v3 PID9424 remains active. All-order full scan is complete and immutable; no scan rerun is pending.


## 2026-11-03 checkpoint 18:42 — adaptive, exception classification, and calibration path
- Re-read live processes: PID19976 five-fiber adaptive v2, PID10668 all-order exception classifier, PID14836 p401 calibration response, and PID9424 nested-v3 are all alive. No job was restarted.
- Adaptive v2 checkpoint: 625/19,920 tasks, current f1@227.5nm/m99; checkpoint SHA256 `0832942DE5591B61648B1EE5C299364BB9B5A7C6B4A48007113FFFF3403E2AEE`. Its checkpoint-bound 625-row JSONL prefix hashes to `A2797EA84E59611E5AFE5602A01EEBC6655090834FC842E5AEA5A9FF1C03ECB6`, matching checkpoint; six later JSONL rows are not counted.
- Exception classifier checkpoint: 1,870/46,915 groups, current f1@354nm/m78; checkpoint SHA256 `273D4E27E0AD51BC510E2F1FA994565EDFA9F6CA5AB2E4C31414815FD3B12B70`. Bound prefix SHA256 `B7315AC01465743B6C63B8B54A264639D94479FF95AE0DFFE7B5147B8E0DBE7D` matches checkpoint; all 1,870 committed groups classify as `nonpropagating_order`, not detector/aperture clipping. The remaining 45,045 groups are unclassified.
- Nested-v3 checkpoint: 385/722, last f3@361.125nm/sentinel5; SHA256 `F97B22583D8626E34F2AAADD487AF62B7C08E668C301C6E2CF695D5909F83FE4`. This remains finite-source/angle screening, not full-core or continuous-domain evidence.
- p401 PID14836 (f5/400nm/m56, nr64×nphi128, 401² ROI, GL3) is alive at 1,014s elapsed, ~123MB working set; no node file/checkpoint yet, launch stdout/stderr empty. No output is available to audit; preserve process. p201’s ROI was not converged, so W90 remains unfrozen.
- Fixed-extraction schedule exists at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` (SHA256 `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`): 25 nominal wavelengths expand to 41 branch rows; plus 1,478 handoff-side rows = 1,519 calibration responses across 375 fiber/order branches; 794 independent holdouts. Operator manifest SHA256 `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4` specifies per-branch W90 from calibration only, max over calibration responses, holdouts never tune W. This remains a conditional engineering rule, not a numerically frozen taskbook operator: ROI convergence, efficiency/branch blending, and subpixel overlap sensitivity are unresolved. The active p401 job is the first expanded-ROI anchor; do not duplicate it.
- Overall state remains incomplete: the all-order 2nm finite-grid scan is complete; adaptive refinement, exception classification, nested screening, and p401 are still running. Geometry finite-grid union is not physical obscuration/efficiency or optical FWHM acceptance.


## 2026-11-03 ROI warning: separate f5/365.5nm/m61 p401 diagnostic
- A prior, distinct f5/365.5nm/m61 selected-node diagnostic (`v57_direct_tilted_RS_single_node_convergence_v1/f5_365.5nm_m61_nr128_np256_p401_s3_nodes19/`) has half-height crossings near −1802/+1799 µm, essentially the ±1800.5 µm boundary of its 401×401, 9 µm pixel ROI. It is `ROI_TRUNCATED_NOT_CONVERGENCE`; the apparent 64→128 radial-grid width difference ~0.34% does not establish pupil convergence because peak position shifts about 1.269 mm and captured integral changes to about 25% of the comparison map. This is an ROI/truncation alert only, not an instrument FWHM or acceptance failure.
- Keep this 365.5nm/m61 selected-node result strictly separate from the currently active f5/400nm/m56 full37 p401 calibration response (PID14836). Neither can substitute for the other; the latter currently has no first node output. Fixed extraction must detect ROI-edge half crossings/peak drift and refuse to treat an ROI-limited width as physical FWHM.


## 2026-11-03 exact-kernel acceleration pilot
- Added `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py` (SHA256 `93846F2D08651EDA2E82698065765030C97FC666EBC2510608D001C95058B0AD`) and reproduction file `.../REPRODUCTION_accelerate_v57_tilted_rs_numba_v1.md` (SHA256 `CA0A67C30DE365483E59274564342DC4894EC77F62E6B4846EC2ED3A3BE4E0AB`). It fuses the existing scalar direct-RS integral in Numba while preserving the same phase, curved pupil points/normals, obliquity, detector XYZ, and 3×3 pixel-area quadrature. Installed environment already has Numba; no dependency was installed.
- Syntax check passed. Twelve representative pixels from saved p201 f5/400nm/m56 node01 were recomputed using the same detector samples and input ray/pupil model; maximum relative map difference `6.420262448908216e-15`; smoke output SHA256 `B0946F82B84ABFF4498FF4C8EC770A6BA6AE5601A2BA97FF46710ADC7A08AAD6`. This is only a local equivalence sample.
- A complete 201×201 node01 pixel map replay was launched BelowNormal, PID9432, two Numba threads, checkpoint every four rows. Command: `python work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/accelerate_v57_tilted_rs_numba_v1.py --mode node1 --node 1 --threads 2 --rows-per-chunk 4`; launch log and arguments are under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/launch_node1_p201/`. The result is isolated at `.../v57_numba_exact_rs_speed_check_v1/node01_p201/`; this is a replay of p201 ROI, same central pixels as the active p401 ROI but not a full p401 map. At first status read it was in Numba compilation/initial block, with no checkpoint yet.
- This is not an FFT/CZT approximation. The detector is about 32 degrees oblique to the chief ray and the pupil is curved; a simple paraxial parallel-plane Fresnel transform would change the geometry. A nonuniform/tilted-plane FFT route still needs a same-anchor map/profile error bound. Full pixel-map, profile and corrected-crossing FWHM error plus measured throughput are pending.
- Failed launch attempt 01 used unsupported `Start-Process -Priority` and spawned no process; attempt 02 successfully started PID9432 and then set BelowNormal priority. The failed attempt metadata is retained in its isolated launch directory.


## 2026-11-03 Numba exact-kernel p201 closure and p401 replay
- Completed Numba p201 node-01 replay for f5/400nm/m56, pupil 64×128, 201² ROI, 3×3 pixel-area quadrature. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p201/result.json` SHA256 `95A3D8E7759B3E76774F4D3CCCEC8C4500E100CBBA11A9C2BBE2F16CAD05FAB2`; map NPZ SHA256 `1E304ED538156BB2D4584A8739F35894BF7DDDDD946F6FF0AC9B354BCC5D94AA`. Against the saved direct-RS p201 node map: max relative error 1.6711e−13, p99 2.5021e−14, RMS 7.7033e−15, integrated power ratio 1.0. Offline profile audit `.../profile_audit_v1/result.json` SHA256 `EEF3FA179843E9E09D047D81577FBBDB850BBAF35935EFEA3F4A5090EC00AAF2` gives 203-bin max relative profile error 3.4029e−14 and corrected FWHM delta −7.1054e−15 µm. This is local implementation closure only; p201 itself remains ROI-truncated and cannot freeze W90 or instrument FWHM.
- Measured elapsed time: direct p201 node01 618.12 s versus Numba 73.33 s (about 8.43× faster for this measured run). Treat as a local throughput observation, not a guaranteed full37/whole-band speedup.
- Numba p401 node01 replay is running as PID12376, BelowNormal, two threads, independent output `.../v57_numba_exact_rs_speed_check_v1/node01_p401/`. At the latest checkpoint it had 68/401 rows, elapsed 51.82 s, prefix SHA256 `9F8129860E5A767D95C102F28CC76CD8F3C936EB4468B340E58D8F14A62BCECA`; checkpoint SHA256 `78922D52EAD226F96E638A83C01B02F0740C0D3049D917809718EC0652CF4758`. Checkpoint binds source table, wavefront, ZMX, p201 source node, and Numba runner. The parallel original CPU direct p401 PID14836 remains active and has not yet emitted a node-01 file/checkpoint in its expected directory. Do not compare different ROIs/old wavelength anchors; p401 equivalence audit is gated on both exact same-key maps.
- Prepared audit code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_p401_direct_rs_v1.py`, SHA256 `E3335C19F90135A45AC3DB6AFFAC2B6CAB15E9C0022987350A2CA5E3AE9065EB`, syntax check passed; reproduction `.../REPRODUCTION_audit_v57_numba_p401_direct_rs_v1.md`, SHA256 `4FA3FF183AA3E8018C7EA72F94FE72D49EE4B2601F6291638A9A7B50261241D9`. It will compare full 401² maps, the same fixed detector projection profile and corrected crossings; not run yet because the independent direct p401 node is absent. No active process was restarted.
- The exact-kernel path is fused direct RS in Numba, not an FFT/CZT substitute. It retains the v2 curved pupil, detector geometry, phase and obliquity. Broader p401 replay/full37 use remains gated on same-anchor pixel-map/profile/FWHM agreement plus ROI/pupil convergence; no instrument acceptance or full-band resolution result follows from p201 closure.


## 2026-11-03 p401 exact-kernel replay checkpoint
- Numba p401 node01 replay completed 401/401 rows for the same f5/400nm/m56 source node and 64×128 pupil, 401² ROI, GL3 pixel-area integral. Isolated output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/node01_p401/`. Checkpoint SHA256 `FAF0EE1DC207E89A279F074E8C11B29E6396C6522D62717B334A945B17E1F24F`; checkpoint NPZ / completed `pixel_map_numba.npz` SHA256 `B432821CC7BAAD09F297562D87CD753169A39D73D763FC1F7181313CBFD9D1E9`; result SHA256 `2AD30A8A44C4B4B5F73883BD8AE0B936AEA1E25618409CC30C27608C56C7124B`. Result status is `NUMERICAL_MAP_PENDING_REFERENCE_NOT_ACCEPTANCE`; no direct p401 node01 output exists yet for same-ROI comparison.
- Numba runtime was 289.82s with two threads. The original direct p401 CPU process PID14836 was still alive at the latest check (CPU ~1703s, working set ~156MB), with no checkpoint/node NPZ in its expected output directory. The direct runner writes at node completion, so preserve it; do not duplicate, terminate, or replace with another anchor.
- The p201 exact-map/profile closure remains the only completed direct-vs-Numba comparison. p401 replay completion alone is not a cross-check. The prepared auditor `audit_v57_numba_p401_direct_rs_v1.py` should run only after the same-key direct node file and metadata are present. If this closure passes, next gate is a separately versioned full37 Numba p401 runner with per-node/per-row resumable outputs and area-weighted summary; do not launch before the same-ROI comparison is verified.


## 2026-11-03 prepared full37 Numba p401 continuation (gated, not started)
- In response to the same-anchor p401 closure request, prepared a separate resumable 37-node Numba batch runner and fullcore profile auditor; neither was launched. This avoids spending the 37-node cost before the direct-vs-Numba node01 p401 comparison passes.
- Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p401_v3.py`, SHA256 `94156C3FBC5220C7CD8C5E3EB1EE125C47E3AE083CF8A3EE93001DA7C96A78AD`; reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_run_v57_numba_fullcore_p401_v3.md`, SHA256 `1D34B90845BF606EC7FAC98C0AE5B624F1DE355FE2E5059D7EE69FB93D33169D`. Static py_compile passed. It binds the 37 v60 source nodes and their area weights, v57 ZMX, wavefront model, p201 reference, and exact Numba kernel. It holds a common calibrated sensor ROI/pixel indices/projection axis, saves each node and per-node row-prefix checkpoint, and refuses inconsistent geometry or checkpoint hashes. Intended output is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/`.
- Aggregator/auditor: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_numba_fullcore_p401_v1.py`, SHA256 `33977715350838B3D32C4D57B6E3D90A38E4FD41F3E1ACC626198E9D80A640BE`; reproduction SHA256 `1FD739E931A3BEBEF91A53A1DC122922721BB3F0418F8FE01DF8BBAE8EEDC07F`. Static py_compile passed. It requires all 37 complete/hash-matched maps, checks source weights and shared pixel/projection coordinates, recomputes the noncoherent weighted map/profile and profile-power closure, then reports corrected-crossing FWHM and ROI-edge fraction as diagnostics only.
- The active direct CPU p401 PID14836 (f5/400nm/m56, 64×128, ROI401², GL3) remains alive and has not emitted node01/checkpoint in the expected output as of the latest read. The Numba same-key node01 replay is complete at `.../v57_numba_exact_rs_speed_check_v1/node01_p401/` but its result is `NUMERICAL_MAP_PENDING_REFERENCE_NOT_ACCEPTANCE`; do not launch the full37 runner until a matching direct node01 NPZ/metadata permits a same-map/profile comparison.
- Full task status remains incomplete. The p201 Numba exact replay passed implementation closure at its single node, but p201 ROI energy was not converged. No full-core p401 or fullband fixed-extraction FWHM acceptance has been established.


## 2026-11-03 live follow-up after Numba p401 replay
- Direct f5/400nm/m56 p401 runner PID14836 is still active; latest inspection found no node01 NPZ/JSON or checkpoint in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/`. CPU time ~2032s, working set ~154MB. The direct runner writes only after a complete source node, so preserve it. The completed Numba p401 node map remains reference-pending, and no p401 AB audit/full37 Numba run has been started.
- Other active jobs, latest disk checkpoints: adaptive PID19976 2,375/19,920, checkpoint SHA256 `ADB9631B5CE3D957B292C487AA9113B278412ABFE268319BC55E00EFDACF6D00`; exception classification PID10668 7,630/46,915, SHA256 `DBF4A159510C844B7FA3701578280B7723447F48923EE77578F38317ED2CA45F`; nested-v3 PID9424 425/722, SHA256 `25A371A8BA70B91416B15741635C6EDCE647416B47A7517F7C21D9435B7393CE`. They remain finite-geometry/classification screening and do not establish continuous coverage, physical obscuration/efficiency, or fixed-extraction FWHM.


## 2026-11-03 same-anchor p401 closure and full37 Numba start
- Direct CPU p401 node01 appeared at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p401_s3/node_01.npz` (SHA256 `ABC81DAFB120FF8DEFBE4F5027768ABD520B1983A9F4C82417B0DCB670081EA5`); its checkpoint at comparison was SHA256 `86609BA5D1C26891633240079BC5E3C14890EC0B3029FB5288A69BA5E41C2EE8` and bound metadata includes f5/400nm/m56, node1, 64×128, 401², GL3, dispersion 4575.055345 µm/nm.
- Ran prepared p401 map/profile auditor. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/result.json`, SHA256 `EFD9A049468734F05EB5820A1BFB88267FD4F168A8F5A368E10747E3C52576FE`; profile NPZ SHA256 `686083A49C4B7F90986A24CF0F927DD1011E1B3BE4E2BDE9C2233B417D6C9354`. Same 401² map: maximum relative difference `1.6711249e−13`, p99 `4.7441394e−14`, RMS `1.4485801e−14`, integrated-power ratio 1.0; 405-bin profile max relative difference `3.3473264e−12`, integrated ratio 1.0000000000000004. Corrected profile FWHM was 27.954487271559547 µm (direct) and 27.9544872715583 µm (Numba), difference `−1.2470e−12 µm`. This establishes numerical implementation equivalence for this one fixed source node, pupil, and ROI; it is not ROI/pupil convergence or full-core optical acceptance.
- After this closure, launched the prepared 37-node Numba p401 replay as PID2760 at BelowNormal, one thread, checkpoint every four image rows, to avoid adding high priority under saturated CPU load. Launch record/logs: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_run_20261103T190000/`; intended results: `.../v57_numba_fullcore_p401_v3_f5_400nm_m56/`. Manifest SHA256 `FC54A16E54919E056368F646F1A60065C195985AB903AFB70BD3D217A13B3658`; initial checkpoint SHA256 `62461A249CB718A18AD8289031E4F6D6DF97E7A9A6229D51A259253BD7219525`. At launch verification the process was alive, stderr empty, no completed node yet (initialization/first node). It preserves fixed detector pixels/projection and source area weights per v60 table.
- Direct CPU p401 remains an independent full37 run; do not stop or overwrite it. This single-node closure only validates the accelerated implementation. Full-core output still needs weighted map/profile closure, ROI-edge/W90 convergence, pupil/source convergence, and ultimately calibration/holdout across the full band.


## 2026-11-03 fullcore Numba p401 first row checkpoint
- PID2760 remains alive at BelowNormal/one thread. First source node is f5/400nm/m56/node01, 401×401 float64 pixel map, source area weight 0.027027027027027067, 20/401 rows committed. Checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/node_01.checkpoint.json` SHA256 `B6062D3BF13A38B4E71E3346258FA77453DB65EBC3B31E711B37BF1B7CAE0BB3`; `node_01.checkpoint.npz` prefix independently recomputed and matches `C62A428E70FBCFA72F2DDA9A1FE2C33F09817518BCD6FCE65D9884AB7FDC5B8D`. stdout shows committed rows 4,8,12,16 and the checkpoint advanced to 20; stderr is empty. Runtime is under saturated 8-core shared CPU, so early single-node estimate is about 8 minutes and whole37 may take several hours; update from measured completed nodes.
- The active original direct p401 runner PID14836 remains separate and has node01 in its checkpoint; it continues through its own source-node batch. Do not merge its checkpoint into the Numba run.
- Concurrent status at this read: five-fiber adaptive finite-geometry refinement 2,375/19,920; exception classification 7,630/46,915; nested-v3 screening 425/722. These are not optical acceptance outputs.


## 2026-11-03 live fullcore p401 / global finite-screen checkpoint
- Numba full37 p401 PID2760, BelowNormal/1 thread: node01 at 68/401 image rows. Checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p401_v3_f5_400nm_m56/node_01.checkpoint.json` SHA256 `EA23D700F8733185737A4769826ADAEBF430559209D71B79821A1ECBE6C5FE1B`; its 401×401 float64 NPZ prefix hash independently matched the checkpoint. Stdout advanced through 68 rows; stderr empty. Under current shared CPU saturation, observed pace implies roughly 9–10min for this node and ~6h for one p401 full37 anchor; actual rate varies by scheduling.
- Same-anchor exact-kernel closure is complete at one source node/p401: audit result `.../v57_numba_exact_rs_speed_check_v1/p401_direct_audit_v1/result.json` SHA256 `EFD9A049468734F05EB5820A1BFB88267FD4F168A8F5A368E10747E3C52576FE`. Map maximum relative difference 1.6711e−13, profile maximum relative difference 3.3473e−12, corrected-FWHM difference −1.2470e−12 µm. This validates implementation equivalence only, not pupil/ROI/source convergence. Original direct p401 PID14836 remains alive and separate.
- Current finite full-core adaptive runner PID19976 is 2,850/19,920; exception classification PID10668 is 9,030/46,915; nested midpoint screen PID9424 is 435/722. These jobs remain active. Full 2nm finite 37-core×16-direction all-order scan is complete; none provides continuous λ/NA error bounds or physical obscuration/efficiency.
- Full fixed-extraction plan remains 1,519 calibration responses plus 794 independent holdouts over 375 branches. Scaling every response to p401×37 would be several thousand core-hours at current observed throughput; the current batch is a numerical anchor. A stratified response acceleration/screening method still needs validation, and no full-band fixed-extraction W90/FWHM worst-case result is yet established.


## 2026-11-03 checkpoint: fixed extraction pilots and p401 full-core continuation
- Goal remains independent v57 validation of full 200–600nm coverage and worst fixed-extraction FWHM ≤0.020nm; task is incomplete. Do not treat finite geometry, p201, one source node, or direct/Numba equivalence as acceptance.
- Extracted a first calibrated-center W90 candidate from complete f5/400nm/m56 p201 full-core response. W90=1629.987959µm at EE=0.9; calibrated center offset (-4.4412,+0.7350)µm relative to ROI center. Input response SHA `CD19DDE08BD17CD6324AF5D493CE1567ACF68D06C58861E250520638FBF2FCE1`; W90 output SHA `E501C161BCFDBE702204964AE4ADBE34AD2DB5DCD040BB7AEF24B552775DB833`. p201 perimeter has 1.9969% of in-ROI energy; nested audit found 74.6751% of p201 energy outside p101. Therefore W90 is truncated and not frozen. Taskbook requires independent calibration/holdouts but no numeric stripe width or multi-peak rule.
- Fixed-strip polygon-clipped profile p201 output: `.../v57_fixed_extraction_w90_pilot_v2/f5_400nm_m56_p201_calibrated_center/fixed_strip_profile.json`, SHA `4D7D9CF9797ADB9C13487019D9320AFBD677CD591D0912718FA02E39FDB5B4F3`; area-capture fraction 0.8999964; connected width 60.2264µm, multi-peak envelope width 1792.7105µm. Seven above-half intervals / 21 local peaks. Keep both metrics; no taskbook-approved FWHM rule has been frozen. v1 strip-clipping output is invalid (zero capture from reversed inequalities); corrected v2 is independent and preserved.
- Same candidate W applied to p401 f5/400nm/m56/node01 direct and Numba maps: same 407-bin profile to max peak-normalized difference 8.23e−16, equal power and connected width 25.0506593µm (0.00547549nm). This is a single source-node closure and not full-core LSF. Synthetic pixel area controls passed exactly. Reproduction note: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_fixed_extraction_p201_and_p401_node01_pilots.md`.
- Live processes (latest read): PID2760 full37 Numba p401 has node01 401/401 rows; node01 checkpoint SHA `34933AB57F5B9E34F2A5DCFEB8D02D6F31566DDA6A4E35037202048FAA92E892`, NPZ SHA `D758D8EC53BAA644E94D82C956955E09270C0F3B8E3D23180419C36B7C46FC80`, row prefix SHA `87C6D8201B7A7D5AF2F490608B0B878DECE2740BC4C0E20C009377D894787024`; fullcore checkpoint includes one node only. PID14836 direct p401 has one completed node. PID19976 adaptive geometry 3,500/19,920; PID10668 exception classifier 10,940/46,915; PID9424 nested-v3 445/722. Preserve all running jobs; no restart performed.
- Next: continue Numba full37 and direct p401 without duplication; once Numba 37/37, aggregate weighted map/profile and compute candidate W90/multipeak metrics for the full response, then compare direct fullcore when available. Expand ROI/pupil and 365.5nm/m61 worst candidate plus calibration/holdout schedule; no numeric W90 freeze or full-band FWHM bound yet.


## 2026-11-03 p601 high-risk f5/365.5nm/m61 continuation
- Overall v57 acceptance remains incomplete. The 200–600nm full-band coverage screen is finite-grid geometry only; no continuous NA/λ error bound, physical body occlusion, order-efficiency weighting, or full-band fixed-extraction FWHM acceptance is established. The fixed extraction is still an engineering candidate; calibration/holdout W90 and multi-peak rule are not frozen.
- The historical f5/365.5nm/m61 p401 diagnostic is ROI-truncated and must not be used as a resolution FAIL. A same-key p201 direct-RS reference exists at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/node_01.npz` (SHA256 `6B9DF2AD7179F16667391B390423BC3049A6DBF8FBD87AB098F33963A8C07A37`); its result has 37 source nodes at nr32×nphi64 and p201, and is only a nested diagnostic reference.
- Started p601 Numba diagnostic PID23632, BelowNormal/one thread, f5/365.5nm/m61, NR64×NPHI128, ROI601² active detector pixels, 9µm pitch, GL3 pixel-area integration, 37 v60 core nodes, row checkpoint interval 4. Runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p601_f5_m61_v3.py` SHA256 `5AE837865B9401CB0AEEE7BCF67ACE20B0E8B47A5EF2D1EBCB921F0485A7D4FF`; run-specific reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p601_f5_365p5nm_m61_v3_20261103T192510.md` SHA256 `81F0FEB60B54392C038081CA0434ABFAF9CB35E8B5D371A3CE97DFF8D69A8141`. Logs are under `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v3_run_20261103T192510/`; unique output `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/`. Run record SHA256 `78C498072DE6A7380603D65F45319B8007E626DDD6DC53380D58CBBFCCDCE00E`.
- At this append, top checkpoint is `RUNNING` (SHA256 `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`); node01 is `40/601` rows, prefix SHA256 `17E403D258A6697DBB65273B76FB44BC701B8FF85C3BA8E2CD99A9220853B030`, checkpoint SHA256 `21E8B6FED71012E6CDCDB601C42FF5EEBD505358DFF70B7A2C87E1EEAC74DF5D`; stderr is empty. The manifest is bound to v57 ZMX/wavefront/source table and the same-key p201 reference. Same-key reference is not used to synthesize p601 data.
- Two failed preparation attempts are retained: p601 v1 referenced a nonexistent 365.5nm/m61 p201 file; p601 v2 had a missing P201 variable. Both exited before producing simulation rows. Logs remain in their separate run directories; neither is an optical result.
- Concurrent checkpoints at this append: full-core Numba p401 PID2760 has nodes01–02 complete (node02 is 401/401 rows; top checkpoint SHA256 `A564D52021330B550CAF51569C6652FE33EBD0EBF3BB025D629461392E9EED1F`); original direct p401 PID14836 remains active. Five-fiber adaptive geometry PID19976 is 4,100/19,920 (checkpoint SHA256 `79C0D02BFCCAA3381B4BF78AAC64710BFDCC3599F88E4AE08BD2F9A0E0A06031`); exception reclassification PID10668 is 12,540/46,915 (checkpoint SHA256 `5D80AC2BDDBCB25815A381A21234E1CB614A1CA33E3156CE403162826EBA49AF`); true-nested finite angular screen PID9424 is 450/722 (checkpoint SHA256 `0E1CA6EE4C4CC6BFCEDC8A00A2BD8AADBB4AFE2CFF915F6B5826E9245A0E4F0D`). These are geometry/classification screens, not optical acceptance.
- Next: preserve running tasks; audit the p601 first-node and full37 weighted response after checkpoint completion; compare same-key nested p201/601 ROI and pupil levels, without treating ROI-limited widths as final FWHM. Extend full-band calibrated fixed extraction only after ROI/W90 and multi-peak rules are validated on calibration and independent holdouts.


## 2026-11-03 19:28 p601 row-level progress
- PID23632 remains alive, BelowNormal, one thread, working set about 138.5MiB. p601 f5/365.5nm/m61 node01 advanced to 92/601 image rows; row-prefix SHA256 `8F9358C987827A0E4A2D8C37F565615239680F719B75D52EBD48A29373140397`, node checkpoint SHA256 `EE4830BF9CDF2EC141A99976B518FE486D2A3E8B6CD0F0942174EB421ED94F04`, top checkpoint SHA256 `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`, top status `RUNNING`, stderr 0 bytes. Run snapshot `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` SHA256 `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`. This is execution progress only; no completed pixel map/profile yet.
- PID2760 Numba p401 remains alive with nodes01–02 complete. Other active finite screens: PID19976 adaptive 4,200/19,920; PID10668 exception classification 12,950/46,915; PID9424 nested screen remains at 450/722 but JSONL continues through f4@218.875nm; do not infer completion from the stable aggregate checkpoint.


### Path correction and latest p601 progress (19:30)
- Path erratum: the earlier 19:28 run-snapshot citation accidentally duplicated the repository-relative `work/04_results_and_datasets/...` prefix. Preserve the old line as an erratum record; the actual file path is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` (SHA256 `195163006243B6F21492D9860D4E0318D39B94FC91831555676821148121CB08`). The incorrectly doubled path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p601_v4_f5_365p5nm_m61/run_checkpoint_20261103T192800.json` does not exist.
- PID23632 is still active at BelowNormal, one thread. p601 node01 has advanced to 164/601 rows; prefix SHA256 `B07107D0BB7842E495D6FF824D8F105CAAD8D7EE226CA6F11AC557527BD67620`, node checkpoint SHA256 `D329204A669AE566EE0AFFCB42D0F1058CA96712D76769B883BC54E9FA49B911`; top checkpoint `RUNNING` SHA256 `1B1541D2E86C521915DA0537FF23F6807AF319761C89BAB4D26A6FF7BDA152F2`; stderr bytes `0`. No complete p601 source-node map or profile exists yet.

### p201 fixed-ROI pupil-only comparison (2026-11-03 19:35)
- Added an independent full37 p201 run at f5/365.5nm/m61, NR64×NPHI128, 9µm pixels, GL3 area quadrature, same fixed chief-center/projection and 201×201 global sensor pixel indices. Runner: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/run_v57_numba_fullcore_p201_f5_m61_nr64_np128_v1.py` SHA256 `883E76FC3885A02E2D2794AC0AA1DF717A688BF77EEBFE11CBF3B12419B7BBF6`; reproduction SHA256 `6280DF16C1B2D5DD79E1836E84E35D51A569140DC6F0ADC9C2AFF0E71542F0E7`. Same-key p201 NR32×64 node01 is comparison-only (SHA256 `6B9DF2AD7179F16667391B390423BC3049A6DBF8FBD87AB098F33963A8C07A37`), not used to generate target pixels. Unique output: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61/`; stdout/stderr in `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr64_np128_v1_run_20261103T194000/`. PID2668 BelowNormal, one thread, row chunk4; preflight and syntax/help passed, RUNNING checkpoint created, first row checkpoint pending at this timestamp.
- Comparison separates pupil sampling (p201 NR32×64 vs p201 NR64×128) from ROI size (p201 vs active p601, both NR64×128). p601 PID23632 remains active, node01 308/601 rows at this checkpoint (prefix SHA256 `2C4B6FF08340C21AF5B9910712A3C38AFB97E8C0A491905490C7EE158B97F2F3`; node checkpoint SHA256 `8115781626A897CB6EEBDAA708E43228584D8C6815EB5CE1340D3D98F189375E`). These are diagnostics; no converged fixed extraction/FWHM conclusion.

### p201 pupil-only run first row checkpoint (2026-11-03 19:36)
- PID2668 remains alive BelowNormal/one thread. Node01 is 56/201 rows, source node1 at (-0.175586877627, 1.646284137437) mm, area weight 1/37. Pixel-row checkpoint SHA256 `B9813C0B39A1AA275616CCC8A6016E6D99CDA825D5050E5B6E3BA7FFAEC90994`; intensity prefix SHA256 `6268641576CB0FF5E460F0B529204DA01E540AF0395ED13DF04871B064A23B1A`; stderr is empty. Steady initial throughput is ~4 rows/3s after JIT; no complete source-node map/profile yet.
- Current p601 same-key branch (PID23632) remains separate and alive. At the contemporaneous read it was 308/601 rows; this p601 diagnostic remains ROI-incomplete.
- Root clarified the final geometry matrix: the 75,375-row 2nm all-order scan and 19,920 selected refinements are screening layers, not the required 1nm, five-fiber, all-relevant-order baseline. Future coverage work must add that 1nm base grid and adaptive boundary/handoff/min-margin points. FWHM convergence target follows taskbook: changes ≤0.0005nm and ≤3%, accepted power change ≤1%; source-area convergence 37→91 nodes and independent pupil/image sampling remain required.

### p201 NR64×128 source node 1 complete (2026-11-03 19:38)
- Independently verified node01 NPZ SHA256 `939009231FF80BDD8364EA663E8E8EDD8F9F7D72D82E968E1EAE7ABB40CBB726`; metadata SHA256 `7367C95E66021FA464B070C05836ADA73D6AF826786DEEE85A91D27DAFB82C29`; pixel map is 201×201 float64, finite, with NPZ hash matching metadata and the v60 source-table/wavefront/ZMX/kernel inputs.
- Node01 ROI perimeter power fraction is 0.0196568788 (1.966%), so the fixed 201² ROI remains a truncation diagnostic. Compared with same-key p201 NR32×64 direct-RS node01, the global pixel indices match, but integrated in-ROI powers have ratio 0.252216, normalized profiles differ by 0.139943 maximum, and peak pixel shifts substantially. This comparison changes both pupil sampling and backend (Numba vs direct runner), so it is a non-convergence warning only; no pupil-only error bound or FWHM conclusion. Both profiles' half crossings are near the ±0.9mm ROI boundaries.
- PID2668 continues to the remaining 36 nodes. PID23632 p601 (same NR64×128 Numba) is at node01 392/601 rows, permitting a same-backend ROI-only comparison once both corresponding node maps are available.

### Source-node density audit and kernel-closure sample (2026-11-03 19:40)
- Read-only audit of fiber5 source tables: v60 has 37 equal-weight nodes (1/37), v68 91 (1/91), v71 181 (1/181); all weight sums are 1. The offset coordinates are relative to the same center exactly: `field_x_mm=offset_x_mm`, `field_y_mm=1.6mm+offset_y_mm`; max radius from offsets is 0.198644/0.199450/0.199724mm. Table SHA256s: v60 `D5361BD4C55CE2196FE7C1D7AD1BE982CA6A0E6817215D4DABC3542D7DC0980B`, v68 `C6C1117141DC11ECC3970E1714A7CD964C4971AD742D426366FBA315F8571816`, v71 `9915E7CED7B8BC423F2720B85F69DA0E94812C392338FA5064742806925A5A7C`. Point sets are non-nested, so compare adjacent quadratures as empirical sensitivity; do not call the deltas a strict nested bound. After current 37-node p201/p601 complete, use v68 91 then v71 181 only when CPU capacity permits, keeping key/ROI/pupil/projection/operator fixed and recording table hash/weights.
- Direct NumPy complex RS vs Numba pixel-kernel sample audit: 16 pixels (peak, opposing peak, center, edge peaks and intensity quantiles) at node01 and the same pixel coordinates. Script SHA256 `61C4458E3153F73228C7F01C11BF4F30D2348FD3366875F23E42DA4EE16E0F7E`; result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_f5m61_p201_node01_direct_numba_pixel_closure_v1/result.json` SHA256 `2D54EB6F29EAE5891486541A35B984E829909C471BB490DBDC826F96E08D57D3`. Maximum relative direct-vs-Numba difference 5.48e-15; direct-vs-saved high-pupil pixel difference 8.47e-15. This rules out a sampled pixel-kernel arithmetic discrepancy; it does not validate full-map equivalence. Earlier 0.252 map-power ratio/0.140 normalized-profile delta versus NR32×64 therefore reflects strong grid/pupil sensitivity in this sample (not yet a converged pupil error bound); same pixel sets but low reference uses the direct runner and high map uses Numba.

### Pupil-pixel closure wording and next sampling level (2026-11-03 19:39)
- Clarification: the 16-point direct/Numba closure establishes arithmetic agreement only at selected pixels. It does not prove full-map equivalence, nor does it strictly attribute the complete 14% normalized-profile discrepancy to pupil sampling. The difference is a strong sensitivity warning; retain full-map / same-backend / same-ROI comparison as pending.
- Prepared (not launched) independent NR128×NPHI256 full37 p201 runner; output path `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_numba_fullcore_p201_nr128_np256_v1_f5_365p5nm_m61/` is absent and reserved uniquely. Runner SHA256 `BB84E8EE54D05D6713FA12D091E32B0C47945A62D811EDBE3BA7C049FF7F58FD`; reproduction SHA256 `EABE7A89EF74939049C05F6DA251839CA5D15B7F999051BFC81273D0A776AFC6`; py_compile and --help passed. Do not launch until active p201 NR64×128 and p601 NR64×128 runs reach usable checkpoints and CPU load permits.
- At this note, p201 NR64×128 PID2668 has node01 complete, top checkpoint lists 1/37; p601 PID23632 node01 is 488/601 rows. Both continue; no full-core profile yet.

### p201 NR64×128 progress update (2026-11-03 19:41)
- PID2668 completed node02; p201 run checkpoint is 2/37, SHA256 `B29AE4A7329023430F06AFE759C348CA1E1028735D90F911851616C16BEE96B8`. Node02 row checkpoint SHA256 `C70EE1735C255E095DCB0FB88CC80AEF370BDF0EE8298140E213166152132A6F`, 201/201 rows, row prefix `5B361AAA1CF4FD59FFCDC969B2A26B4E6033F0366119CBCA8AB784092335C3C6`; edge fraction 0.0194812. stderr empty.
- p601 PID23632 node01 is at 508/601 rows, checkpoint SHA256 `941FDB2342C8062DB6012446483F8902903BF04EBBE10836BDAD9F12125A5743`, row prefix `2D8E5FFC8625EE53941542086C354D20B3D6B63474BF14868EC050E30A4D0121`. Still incomplete.

### p201 NR64×128 node03 complete (2026-11-03 19:45)
- PID2668 remains active, 3/37 nodes complete. Node03 checkpoint SHA256 `D9980DB09DEDEA420F84BEE366009A30649AB1C2C43F7146FC0A4F830D832739`, full 201/201 rows, prefix `36B7F0229FDFBDD87767B515D07C327E4B953E9851758E76D1FD07915DD71527`, edge fraction 0.0197149564; stdout node_done, stderr 0.
- Other six previously active scientific jobs have not naturally ended; no free CPU was available on the last full-system sample (7.79/8 cores). NR128×256 remains prepared but not launched; repeat load check after an active job finishes.

### p201/p601 同键嵌套 ROI 审计（2026-11-03）
- 新增可复现审计脚本 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v1.py`（SHA256 `6BF84D8D3D5D97ED144D0C87F5A23A8A38D353F5D9A8E0A6197A03B53A801EFF`）及复现说明 `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_p601_nested_roi_audit_v1_20261103.md`（SHA256 `6CBD8D94532952E3356AF17433E37B81A3F1DF1C9F44B0B30CC78C098895019C`）。结果 `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p201_p601_nested_roi_audit_v1/result.json` SHA256 `E596FDAA2BFEF26F3AB5F6EFAA916F8DF53C2D2118F84CC413CD8F04ADD3C438`。
- 单一源节点 f5/365.5nm/m61/node01：p201 201×201 map 与 p601 同一全局像元索引子阵逐像素 bitwise 相同（max abs/rel=0）；但 p201 总图强度仅为 p601 总图的 0.111996986，约 88.8003% 的 p601 图强度在 p201 子阵外。边缘像元功率比例 p201=1.96569%，p601=0.67143%。物理输入 source/wavefront/ZMX/Numba核哈希相同；orchestrator 哈希不同。
- 该结果证实 p201 对该源节点严重截断；p601 仅此单节点边缘比例低于1%，并且仍非零。两者均不构成全37芯收敛、W90冻结或仪器FWHM验收。
- 当前进程：p201 NR64×128 PID2668 已到4/37节点，node04 201/201行已完成；顶层checkpoint SHA256 `AE83F730C38045D32244580B2CB9C3385F58AFBF7A6377BFFF42FB55DDBD5D22`，node04 checkpoint SHA256 `755196EABB C2595D7AB7747088A51B667CE5206470C051036244C648A8A3BBA3`（核对时移除空格以磁盘校验；写入日志前应重新实算完整摘要）。p601 PID23632 已到node02，node02 checkpoint显示48/601行、SHA256 `2F5AE2D0E7045DCB4717B1DCE2D9AB61CE40569D0186DE75150422C978CCEE9426`。其它现存任务保持运行。

### 状态记录勘误与最新增量（2026-11-03）
- 上一条将 p201 node04 checkpoint SHA 留有空格；正确完整SHA为 `755196EABBC2595D7AB7747088A51B667CE5206470C051036244C648A8A3BBA3`。同文件记录 `completed_rows=201/201`，顶层p201 checkpoint列node04完成并绑定NPZ。
- 本次重新读取：p201 PID2668 顶层checkpoint仍4/37（SHA `AE83F730C38045D32244580B2CB9C3385F58AFBF7A6377BFFF42FB55DDBD5D22`）；p601 PID23632 顶层仍完成node01，node02行级checkpoint推进到68/601（SHA `F1AB8EB0A62707B63F7B9FF88C44C1CAB7DFA7313CE47788EB0333F1B5DCC564`），stderr未见报告错误。任务仍在运行。

### p201/p601 进程增量（2026-11-03 19:52）
- p201 NR64×128 PID2668 已完成节点1–5/37；顶层checkpoint SHA256 `089045C50BBEA8852EE33A28E86CCAE23542936D74488489B1B3755F286C6952`。node05像元图保存且行级进度201/201，NPZ SHA256 `0D7A0CA15F6FD1DE8D7D19C99D3D4891B51438A1FE28710837308879C24BC2F2`，node checkpoint SHA256 `FDCE0A17B3363AA32D67FF63994439BA150EE3A1ABD5FF9148483BF58FB29696`。
- p601 NR64×128 PID23632 node01完成，node02当前132/601行，SHA256 `6258402D9CE702589E048469BDFC3E74536DE05FCF451ADB575D7F1A8C333F16`；p601顶层checkpoint尚未推进至node02完成。其他既有任务仍在运行。
- 运行负载仍无空闲核证据；NR128×256维持准备状态，未启动。

### 全局运行态快照（2026-11-03 19:54，复核文件mtime/CPU）
- 7个目标Python runner均活跃且CPU时间增加；系统处理器计数器为100%忙/0%空闲，未安全启动新高采样任务。PID：2668 p201；23632 p601；2760 Numba p401；14836 direct p401；9424 nested；10668 exception分类；19976 five-fiber adaptive。
- p201=5/37（top checkpoint SHA `089045C50BBEA8852EE33A28E86CCAE23542936D74488489B1B3755F286C6952`）。p601 node02=192/601（SHA `A25A2E7C73250EE1542C7AE9A32DD7F94FBACDAD6F495AFA007BA321BB87019F`）；Numba p401 node05=360/401（SHA `466BE61E7DB798E0251FF3DB92C94DE58F84F45E0DD3D7D14138FD47979A22C4`）。
- direct p401仍仅有node01在其大checkpoint内，尚无aggregate result；nested=470/722（JSONL SHA `6091B8F98D7AF8221266E085ACF045159AC0706093793D41CBECC7B6BC9A3CF6`）；adaptive=5,825/19,920（rows SHA `B182226B4D5DC12EA730ADF8A553E0DED28F0A0E1F1FDD9160357D686352E82B`）；异常分类=18,070/46,915（输出SHA `6E26CAA76B611E838A74632B889E8AA445547ABD32AE81FB9AFE0CCCFC410A48`）。这些仍是部分工作。
- all-order 2nm扫描已complete但仅为有限离散几何筛查；f1 adaptive 1nm 520/520完成仍只覆盖f1。不存在可安全加开的CPU核。

### 19:56 更新：p401与ROI锚点运行进度
- Numba p401 PID2760 的node05全401行已写盘，NPZ SHA256 `E1FC5D7A9491ACB8CE2FBE2627576D79581FC94B01DD28C954E97E77F2CE52E4`；node05 checkpoint SHA256 `83253E94F35EA3061D338A284DAE1E444556569FD47EA718D2054A1A28939031`。顶层此前仍记录node1–4完成，待本节点汇总刷新后再确认。runner stderr为0。
- p601 PID23632的node02进度228/601，checkpoint SHA256 `32B9FCEF8C2C5A7716C1D9D18F03652FD0BAD9800F9855DAF1EC746FC705974D`。p201 PID2668顶层仍5/37；node05于19:52完成，node06尚未产生首个文件，但PID CPU继续上升。
- adaptive/exception/nested分别为5900/19920、18300/46915、470/722；CPU 100% busy，未启动新计算。



### Candidate-v1 vs complete 2nm all-order cross-audit v2 (2026-11-03)
- Goal remains unfinished: full-band optical coverage and fixed-extraction FWHM have not been established. This is only a finite-grid task-envelope audit.
- v2 code `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_candidate_v1_vs_allorder_hits_v2_even_alignment.py` SHA256 `205E198436E32D258935E8D053D443A9D3E84B87F311ACE61CD5188F2ED949B9`; reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_candidate_v1_allorder_hit_audit_v2_20261103.md` SHA256 `A61E77FC354D1B98F8B2CED4654312EA7AC4264CB27B3BD270356D8BDF95052F`. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_v1_allorder_hit_key_audit_v2_even_alignment/result.json` SHA256 `DA075C9BB6DAD6D32470D98BAC76AA39C746346D8D4A1A0E5A012FC8F4DE1EB5`.
- Input binding: candidate manifest SHA `2E7F8D49A60E9A9FC4A95DFA5905A529479869ED060E8D918CD31C9FA58FF706`; all-order 75,375-row source SHA `2B0FDCADD3FD0CD4D0213CDD02D26D5D01117D989F612B5EFC19F1C71A34E2D4` matched checkpoint and summary. Outcome: 2,367 sampled detector-hit order keys; zero omitted by candidate±adjacent, zero nonadjacent nonassigned hit keys; 0 assigned-order mismatches on 2nm even λ; 1,000 odd-λ pairs excluded because absent from source; v4-even closure missing 0. v1's 1,000 mismatches were a comparison-grid artifact and its sidecar digest field was overwritten; v1 retained, superseded.
- Exception classifier checkpoint remains partial: 20,380/46,915 keys; checkpoint-bound prefix SHA `22A0C4844FC9CB748987AA04699E57FE44EFC48554580AB36B19558CA12E58B7`; 20,377 nonpropagating, 3 mixed/unclassified, 26,535 pending. Generic exceptions are not detector hits, not proven clipping, and not final physical-loss classification.
- Active at this checkpoint: exception classifier PID10668; p201 PID2668 (6/37), p601 PID23632 (node02 ~5/601), direct p401 PID14836, Numba p401 PID2760, nested v3 PID9424 (480/722), adaptive PID19976 (6,525/19,920). Do not restart or duplicate.
- Validation: L1 and finite-grid L2 cross-check only. Still required: finish exception categories; 5-fiber 1nm/adaptive coverage and continuous wavelength/NA error bounds; physical obstruction/efficiency data; converged calibrated fixed extraction and all-band worst FWHM.


### p201/p601 nested ROI audit v2 (nodes 1–2 only, 2026-11-03)
- Script `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_p201_p601_nested_roi_v2_nodes01_02.py` SHA256 `AE71F96CAE8C449D30F95E3FB2E098A6B41D192246D7395E3C772335EBC38CA9`; reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/REPRODUCTION_v57_p201_p601_nested_roi_nodes01_02_v2_20261103.md`. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_p201_p601_nested_roi_audit_v2_nodes01_02/result.json` SHA256 `FD85E042E005EE9DEC8B3E8D85B8DC2F882BBE7D301DCB7519596244D0342618`.
- Both source nodes 1 and 2 have hash-bound p201/p601 data and exact same-index pixel-map equality. p201/p601 energy ratios are 0.111997/0.111892; perimeter fractions p201 1.9657%/1.9481%, p601 0.6714%/0.6618%. Saved-profile main-peak half-height spans change from about 1.80mm (p201) to 5.40mm (p601), near 96% of each ROI's projected profile range. p201 crossings are ~4 bins from the profile edge; p601 crossings are ~12 bins away. The ROI dependence remains strong; no width convergence is established.
- Scope remains two source nodes only; no full-core/W90/fixed extraction/FWHM acceptance. Original p201/p601 processes remain untouched.


### Active-run checkpoint snapshot after two-node p201/p601 audit (2026-11-03)
- CPU load reading: 100%. No new simulation started; existing jobs remain active, no restart or output replacement.
- p201 NR64×128 PID2668: 8/37 completed nodes, top checkpoint SHA256 `B108CE1494C390ECD95684D832F77C5DEF5FC04FD65A3762B3503DEB13C6F53F`. p601 NR64×128 PID23632: nodes1–2/37 complete, checkpoint SHA256 `BC3AF5D3B2EF7038F84DCEE3A6E790D4ABB2B4965D3A5B3292141D1DBDD8CE7D`. Their node1/2 nested ROI audit v2 is documented above; still diagnostic only.
- Numba p401 PID2760: nodes1–6 complete, checkpoint SHA256 `54558FBC67DACDB4C493A8ED5EB0A91DB6EA46A36768D635C06730D229F99C47`; direct p401 PID14836 remains active with existing node output.
- Exception classification PID10668: 21,500/46,915 groups; bound output-prefix SHA256 `78C5AB4D13BB37C953001A42FD820CCA12C85CFAC49643B631007AC10706A6B8` matches checkpoint. Prefix classifications: 21,497 nonpropagating, 3 mixed/unclassified, 25,415 pending.
- Nested NA v3 PID9424: 485/722, JSONL SHA256 `73516F3662738276A3EAFB595B63B86457F762EC549CC91BE28CC816ED6ABF2`; five-fiber adaptive PID19976: 7,000/19,920, rows SHA256 `D41671EA0A3C68CD323E5AB88CEA664E6917C32E4DAE7B7EF9431E8D6D193A20`.
- Finite 2nm all-order audit and f1-only 1nm scan remain geometric screens; continuous 5-fiber fullband and fixed-extraction FWHM acceptance remain incomplete.


### 2026-11-03 live checkpoint — all-order plus five-fiber 1 nm runner
- Read-only process audit: CPU LoadPercentage=100%; all seven previous runners remain active (PIDs 2668, 23632, 2760, 14836, 9424, 19976, 10668). No natural completion has released capacity. The already-authorized five-fiber 1 nm finite-geometry runner was started by the parent as PID14588; do not duplicate it.
- New runner command: `v57_candidate_envelope_fullcore_primaryNA_1nm_v1.py --run`; unique run directory `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1_run_20261103T201705/`. At the latest read, stdout reported 50/8,421 tasks, current `[fiber1, 210 nm, m107]`, elapsed 64.7 s; stderr empty. No checkpoint/result file had appeared yet. This is a finite 37-core-node × 16-direction geometry screen with exceptions separate, not optical acceptance.
- Existing work at latest checkpoint: p201 PID2668 nodes1–9/37 (top checkpoint SHA256 `4FC632802C13103A51671AAB0A4A2D56B3DAE8126528EEAE3AD0AD2C4FA238C6`); p601 PID23632 node03 144/601 rows, top-level nodes1–2 complete (node-row checkpoint SHA256 `4D9841A391C53DDF7A5B5B3C8D9B03E7496D276BA6A7A5FD8F37B8C74CFC3F0FA`); Numba p401 PID2760 nodes1–6 complete and node07 224/401 rows (top checkpoint SHA256 `54558FBC67DACDB4C493A8ED5EB0A91DB6EA46A36768D635C06730D229F99C47`); direct p401 PID14836 active, one top-level node recorded; nested angular v3 PID9424 490/722, last `[f4,270.875,sentinel5]`, checkpoint SHA256 `EF767DF4C631FA8B81DD1130E84D5BAF1EC568B9D340C1DF5F551E68719B549E`; adaptive PID19976 7,250/19,920, prefix SHA256 `CC5ECAC9FD0F5C268C9F50C045EF5FB9B2FF85214FF4B8BEB0C1330026668BC6`; exception classifier PID10668 22,120/46,915, with 21,787 `nonpropagating_order`, 3 `unclassified_or_mixed`, and 24,795 pending, checkpoint SHA256 `39432758584A0F91812B188A0B70FFC259C308725D7A0B530FB466388FFF5CE8`, bound-prefix SHA256 `3832B46FE6ADFC7FF1C03135FC9AAC4C5B8D1CC59CB2B0E58C7D9E2C2C52FD63`. The complete 2 nm all-order scan remains 75,375/75,375.
- Pixel-map NPZ/checkpoint integrity checks pass for completed p201 nodes1–9, p601 nodes1–2 and Numba p401 nodes1–6. Pending/active node rows are not counted as complete. No conclusion upgrades: finite sampled geometry is not continuous-band coverage, physical obstruction/efficiency, or fixed-extraction FWHM acceptance.


### 2026-11-03 follow-up checkpoint — 1 nm runner advancing
- PID14588 remains alive, CPU LoadPercentage remains 100%, stdout advanced to 100/8,421 tasks by 20:19:35; current task `[fiber1,219.0nm,m103]`, elapsed 138.1 s, stderr empty, no checkpoint/result file yet. Other seven runs were not restarted or modified.
- Existing checkpoint stage remains: p201 9/37 (process active); p601 node03 144/601 rows, two complete nodes; Numba p401 node07 224/401 rows, six complete nodes; nested 490/722; adaptive 7,250/19,920; exception classifier 22,120/46,915. Full 1 nm task remains in progress and no completion claim is made.


### 2026-11-03 — 1 nm scan checkpoint-bound prefix audit
- PID14588 is active under CPU load 100%. Runner output root is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/`; separate launch logs are under `.../v57_candidate_envelope_fullcore_primaryNA_1nm_v1_run_20261103T201705/`.
- At checkpoint: 175/8,421 order samples, current `[f1,233.0nm,m94]`, elapsed 249.5s. Checkpoint SHA256 `1D8B612515CD4ACAFE286E344741C4060AFF572A78DEC56BC46462C5E05BD317`; 175-row bound-prefix SHA256 `3B6298D136BA3439CD3548392F780CDC7675C90A3AD224DC0EE99B9045B1F3C6` matches `rows_sha256`. JSONL held 181 physical rows at read time, so six trailing rows were not checkpoint-bound and are excluded from the audit.
- Prefix schema audit: 175 valid rows × 592 rays = 103,600 ray samples; states 67,253 `in_array`, 36,043 `outside_array` (`active_detector_edge`), 304 `aperture_clip` (`P3_exit`); zero malformed lines and no other state in this prefix. All rows are fiber1 so far. This is only finite-grid candidate±adjacent geometry; it does not establish continuous coverage, physical obscuration/efficiency, or LSF/FWHM.
- Measured throughput about 0.70 s/task (1.42 tasks/s); linear ETA for remaining work about 96 minutes, subject to load and task cost. Do not start additional heavy jobs while CPU remains fully loaded.


### 2026-11-03 — 1 nm scan checkpoint 200/8,421
- PID14588 remains active; CPU load 100%. Checkpoint completed=200, current `[f1,237nm,m96]`, elapsed=286.1s. Checkpoint SHA256 `9410D6BE6D96454B19B6A83AAD C924C52842B20C6C9E40F7CDFCAD1DD8D39078` (spaces in this presentation should be read as formatting only; the machine-computed digest is `9410D6BE6D96454B19B6A83AADC924C52842B20C6C9E40F7CDFCAD1DD8D39078`). Bound 200-row prefix SHA256 `BDC5F8EACABF0A0801FA6FBD8454F668CA78B7D1EB2959E3EF7B8968E96A68A8` exactly matches checkpoint `rows_sha256`; 217 physical JSONL rows were present, with 17 unbound trailing rows excluded. All 200 rows parse; 118,400 rays: 77,465 in-array, 40,631 outside active-array edge, 304 clipped at P3 exit; no malformed rows. All rows still fiber1.
- Average throughput 0.70 s/task, estimated remaining roughly 96 min at the current rate. Finite sampled geometry only; no continuous/physical/FWHM pass.


### 2026-11-03 — 1 nm candidate-envelope prefix 300 bound rows
- PID14588 remains active; checkpoint reports 300/8,421, current `[f1,256nm,m88]`, elapsed 421.1s. Checkpoint file SHA256 `2B16CB5F4E237D57E191C65592B4CB9AF8AED533B14B232411D0EDB4CE871828`; the 300-row JSONL prefix SHA256 `F528F99A9F6554F44798F51747F97490A7EDDC3A4D4B1634DF0017CFC924F45D` matches checkpoint `rows_sha256`. At read time 319 physical rows existed; 19 rows after the checkpoint are excluded. All 300 rows valid JSON, fiber1; 177,600 rays partition as 114,210 in-array, 62,704 outside active-array edge, 686 aperture-clipped at P3 exit; no unclassified ray states. This remains a finite discrete geometry screen only.


### 2026-11-03 — 1 nm runner checkpoint 325/8,421
- PID14588 remains active, progressing normally; stdout refreshes each 25 tasks. Current task `[f1,261nm,m87]`, elapsed 457.2s. The 325-row bound prefix SHA256 `7E012F2A0F3CCA80E043D0056B8EBA7633B7400F30720876837F3CE2859EAC23` matches checkpoint `rows_sha256`; checkpoint SHA256 `AE5C92229993AE39C03E4BBAF45B0FECE07A4A78022D5FC258394BA06691619B`. The JSONL had 331 lines at read time, six lines beyond the bound prefix. No errors observed.


### 2026-11-03 — 1 nm runner checkpoint 350/8,421
- PID14588 is actively computing the next 25-task batch; checkpoint advanced from 325 to 350. Current `[f1,266nm,m85]`, elapsed 494.2s. Checkpoint SHA256 `E507165F68F8E80EA997F9BA102A92B94A99AA729D246EEA3DB76CFB2BEFA0AA`; bound 350-row prefix SHA256 `235C6AC6DB64A2667574F275A96A0778B1ACE2F4209B15FA1BBC1388613E0F98` matches. Four physical JSONL rows were beyond the bound prefix and excluded. Process RSS ~69 MB, no error output.


### 2026-11-03 — 1 nm runner checkpoint 400/8,421 and ETA correction
- PID14588 remains active. Checkpoint 400/8,421, current `[f1,276nm,m82]`, elapsed 561.6s. Checkpoint SHA256 `253472C21C5D27F076E1D00E065AFB43186DC54084909C122975BAAD2E040841`; 400-row bound-prefix SHA256 `DBD03481281A4D851347484E006F05F1D96F5EA1BB1C26D08BC27D958716608C` matches `rows_sha256`. JSONL held 416 rows; 16 beyond checkpoint excluded. All rows valid; 400×592=236,800 rays: 150,022 in-array, 85,476 outside active-array edge, 1,302 P3-exit aperture clips; fiber1 only.
- ETA correction: previous entries estimated ~96 minutes by mis-converting seconds. Measured rate is 561.6/400=1.404 s/task (0.712 tasks/s); for 8,021 remaining tasks this gives about 11,262s = 188min = 3.1h, assuming unchanged throughput. This is a rough estimate under current full CPU load.


### 2026-11-03 — 1 nm runner checkpoint 475/8,421
- PID14588 remains active at 100% total CPU load; checkpoint advanced to 475/8,421, current `[f1,291nm,m79]`, elapsed 651.7s. Checkpoint SHA256 `5F95921CA5F38C18DD1983B14BBBFA35F7EFE0D7E481773528F6C3CCD2174056`; bound-prefix SHA256 `E8F3C7BE2D7D88D8FCC6E34F93FBC84AA1D51419263F6671C449FFABB3ED2EDC` matches `rows_sha256`. JSONL held 478 rows, excluding three post-checkpoint rows. All valid: 475×592=281,200 rays, 175,699 in-array, 103,268 outside active-array edge, 2,233 P3-exit aperture clips; malformed=0. Rate ~1.37s/task; remaining estimate ~182min at this rate.


### 2026-11-03 — 1 nm checkpoint 500/8,421
- PID14588 active, next-batch computation confirmed by rising user CPU; stdout/checkpoint cadence is 25 tasks. Current `[f1,297nm,m74]`, elapsed685.6s. Checkpoint file SHA256 `EE1C22609D98104C0A3298985BB889F78F0382943F4293F6486910336AEB8FF8`; bound 500-row prefix SHA256 `F5F4D122D81E3B9C43E183FBA31BBA6D665C510D44AD2545140886EF7A293F73` matches `rows_sha256`. JSONL held 506 rows, excluding six unbound trailing rows; file size ~72.2 MB. Measured rate ~1.37s/task, remaining ~181min at this rate.


### 2026-11-03 — 1 nm checkpoint 550/8,421
- PID14588 remains active. Checkpoint 550/8,421, current `[f1,307nm,m74]`, elapsed752.7s. Checkpoint SHA256 `EBBF5618AA58F39615C8BF98561DFB5884A0EB9D977AB27E38D8B729F1E91EBB`; bound 550-row prefix SHA256 `AB06062B15CE6A564CC2CEECC27F0FC95702E9C6C3304E5A85B992B906AB2658` matches. JSONL held 565 lines; 15 trailing rows excluded. All valid: 325,600 rays, in-array201,667, outside active edge120,581, P3-exit clip3,352; malformed=0. Measured 1.368s/task; 7,871 remaining implies ~179.5min under unchanged throughput.


### 2026-11-03 — 1 nm checkpoint 600/8,421
- PID14588 active; checkpoint 600/8,421, current `[f1,318nm,m70]`, elapsed821.8s. Checkpoint SHA256 `CF01076CCC5EF34D8194483A9C4B49CB9FF088A7B2FD7A90DF8BA3DBAF91F8CC`; bound 600-row prefix SHA256 `31173B3A62D8F2154177E030FB9727F08972FADC0B240CEF1FE9654FBE0CE7D6` matches. JSONL held 620 lines, 20 lines beyond the bound prefix excluded. All 600 rows valid; ray states: 217,688 in-array, 132,942 outside active-array edge, 4,570 P3-exit clip; malformed=0. Rate ~1.37s/task, ~179min estimated for remaining at current throughput.


### 2026-11-03 — 1 nm checkpoint 625/8,421
- PID14588 remains active; checkpoint 625/8,421, current `[f1,323nm,m71]`, elapsed854.1s. Checkpoint SHA256 `19AB3FBEB6551DC011BA11FD68571705BA30DEC0168352E8B12A2226AD55F1EF`; bound-prefix SHA256 `48FBBB6803A7143F582E6BBE54D6C44CA5B74BA1F52FAE317FFF15C11542565D` matches. JSONL had 641 rows; 16 unbound trailing rows excluded. All 625 rows valid; 370,000 rays: in-array225,976, outside active edge138,922, P3-exit clip5,102; malformed=0. Rate about1.3665s/task; remaining estimate ~178min.


### 2026-11-03 — 1 nm checkpoint 675/8,421
- PID14588 remains active; checkpoint 675/8,421, current `[f1,334nm,m69]`, elapsed925.4s. Checkpoint SHA256 `01657E6154382A67DD3971618410F52551AB6D988D4E98AB8BD57D31388B90C7`; 675-row bound-prefix SHA256 `21399F76CD111EF5AA475AA3CD72E027921C41E3B6402FA040B91DD4A496E727` matches. JSONL held 685 rows; ten trailing rows excluded. All valid; 399,600 rays: in-array242,602, outside active edge150,524, P3-exit clip6,474; malformed=0. Current rate ~1.37s/task; remaining estimate ~177min.


### 2026-11-03 — 1 nm checkpoint 700/8,421
- PID14588 active at 100% CPU system load; checkpoint 700/8,421, current `[f1,340nm,m66]`, elapsed961.8s. Checkpoint SHA256 `2675E3D1080777B648773C3C71F3899398901B8166618E71D3E3CF8665C5FD64`; bound-prefix SHA256 `C72C04315BABAEA688527EC5638CED3D6114C2F63CA786695276F39EB0EFE35C` matches. JSONL contained 725 rows, exactly 25 beyond the checkpoint and excluded. Rate ~1.374s/task; remaining estimate ~177min at this rate.


### 2026-11-03 — 1 nm checkpoint 750/8,421
- PID14588 active, current `[f1,352nm,m62]`, elapsed1,080.0s. Checkpoint SHA256 `086CE75A8C8B87D62413883A4209BF20CAC33A3DEC676D92E724C9BD8EBC9D31`; bound 750-row prefix SHA256 `A2061F1876615B21BF1DA76CFB12A44A2AD64B09765A67A074495AEAD191EC00` matches. JSONL held 773 lines; 23 unbound tail lines excluded. All 750 rows parse; 444,000 rays: 266,164 in-array, 169,390 outside active edge, 8,446 clipped at P3 exit; malformed=0. Rate ~1.44s/task; remaining rough estimate ~184min at current throughput.


### 2026-11-03 — 1 nm checkpoint 775/8,421
- PID14588 active; current `[f1,357nm,m64]`, elapsed1,114.2s. Checkpoint SHA256 `3881B85578D6A0DC8C8AC2B35926B3C8BF49AA9E3B7DF994538A7E1A1EBD704B`; bound 775-row prefix SHA256 `A851B0DB7F1BB21E7C1237FDB96160077E0DAE574646494A037B06DD39D9923B` matches. JSONL held 794 lines, 19 rows beyond checkpoint excluded. Rate ~1.438s/task; remaining estimate ~183min.


### 2026-11-03 — 1 nm checkpoint 825/8,421
- PID14588 active, current `[f1,369nm,m61]`, elapsed1,182.9s. Checkpoint SHA256 `4D75B69DCD7EE1BF3527C4D7EAADCE1A74423F165182964ABD8D9F1030ADFEA6`; 825-row prefix SHA256 `E4FAD8C6011C055E86707A1EBB5CEABBC8A186245F094C2F54F12D6D70E40D0B` matches. JSONL contained 837 rows, 12 beyond the checkpoint excluded. Rate ~1.43s/task; remaining ~182min at the measured rate.


### 2026-11-03 — 1 nm checkpoint 850/8,421
- PID14588 active, current `[f1,375nm,m59]`, elapsed1,220.6s. Checkpoint SHA256 `D404EBF68054EE9732D702D2E7C28AA7D54982A4C6B1370C8561E80DC783173D`; 850-row bound-prefix SHA256 `3EE69CF626365DFA289AD524EBD9A5F6BF54C4E823CB8AC4899E1FC7408DD7A0` matches. JSONL held 875 lines, 25 beyond the checkpoint excluded. All rows valid; 503,200 rays: in-array297,719, outside active edge193,025, P3-exit clip12,456; malformed=0.


### 2026-11-03 — 1 nm checkpoint 900/8,421
- PID14588 active, current `[f1,387nm,m57]`, elapsed1,284.6s. Checkpoint SHA256 `D09FFA45F5C858F46FD6D9B527284A906791D8CD41D614817D6945C898C51EA9`; 900-row bound-prefix SHA256 `478F6EDEC7897D1E3EBBBB66AA048F7952545E7AFF482624FBC76F63BAEAF7F5` matches. JSONL held 923 rows; 23 trailing rows excluded. All valid; 532,800 rays: in-array313,102, outside active edge204,793, P3-exit clip14,905; malformed=0. Throughput ~1.43s/task; remaining ~179min at current rate.


### 2026-11-03 — 1 nm checkpoint 1,000/8,421
- PID14588 active, current `[f1,411nm,m56]`, elapsed1,436.1s. Checkpoint SHA256 `66A69379736387F6C65C7A4018A4F55B400F8CB9153C73F48D693DD535D3B3E8`; 1,000-row bound prefix SHA256 `023EAF3E2B545A222C2E42D7E4B359433A5A793751B93FA3620130B71E73B600` matches. JSONL had 1,017 rows, 17 beyond checkpoint excluded. Throughput ~1.436s/task; 7,421 remaining gives ~178min at this rate.


### 2026-11-03 — 1 nm checkpoint 1,125/8,421
- PID14588 active, current `[f1,443nm,m50]`, elapsed1,583.7s. Checkpoint SHA256 `F6165C6A60F5082ADE8E27D17593DE420B39147587A831C47E2CD547711A0598`; 1,125-row bound prefix SHA256 `D6FE5D546BC622378975AE3E83EC2F21FC863DE993561AA0FED121A71EF550C8` matches. JSONL had 1,142 rows; 17 unbound trailing rows excluded. 666,000 rays: in-array379,027, outside active edge258,165, P3-exit clip28,808; malformed=0. Rate ~1.409s/task, estimated remaining ~171min.


### 2026-11-03 — 1 nm checkpoint 1,200/8,421
- PID14588 active, current `[f1,462nm,m49]`, elapsed1,671.6s. Checkpoint SHA256 `4898A782516F0A9BB541809357CC12534914A3038D8B681E5530EBFA2E3BB8BA`; bound 1,200-row prefix SHA256 `0AEAB3B48213305BBB9688EEDCDFA95865B08BAE57FB57B5C8D13A10C595A7A1` matches. JSONL held1,207 lines; seven trailing rows excluded. All valid; 720,400 rays: in-array400,300, outside active edge274,871, P3-exit clip35,229; malformed=0. Measured rate ~1.393s/task; estimated remaining ~168min.


### 2026-11-03 — 1 nm checkpoint 1,350/8,421
- PID14588 active, current `[f1,502nm,m46]`, elapsed1,848.6s. Checkpoint SHA256 `8EE6FA89E53DAF4031A3AC14E0D1E3EE2748A97AC0BE3D0EBACCC02B42D48A12`; 1,350-row bound-prefix SHA256 `0360EDD0A4C3355D03DEEF917B7BE45B5397A4763E7CF523757024FF2F272E72` matches. JSONL had1,365 rows; 15 trailing rows excluded. All valid; 799,200 rays: in-array440,654, outside active edge308,694, P3-exit clip49,852; malformed=0. Average rate ~1.369s/task; remaining estimate ~161min.


### 2026-11-03 — 1 nm checkpoint 1,400/8,421
- PID14588 active, current `[f1,516nm,m43]`, elapsed1,902.7s. Checkpoint SHA256 `E612421AA6A9F97FA594C3235313C74D90B2153CE9C5B285489968EB2AE9FBA1`; 1,400-row bound-prefix SHA256 `2F476194482E66563AFDAC512EE916DC24FC497654E8A56FD796EFACF8812B84` matches. JSONL held 1,422 rows; 22 beyond checkpoint excluded. All valid; 828,800 rays: in-array453,974, outside active edge319,278, P3-exit clip55,548; malformed=0. Rate ~1.36s/task; remaining estimate ~159min.


### 2026-11-03 — 1 nm checkpoint 1,450/8,421
- PID14588 active, current `[f1,530nm,m41]`, elapsed1,959.4s. Checkpoint SHA256 `FED59675AF635A74526C44F8CA5FDDB83F0BB57D42D8AA39894CA8DD4708222F`; bound 1,450-row prefix SHA256 `E3DE563F5679F6494D6B4841F6FD21DB2FCB0587D34BC2C3B66E13C052E143FE` matches. JSONL held1,475 rows; 25 trailing lines excluded. All valid; 858,400 rays: in-array466,846, outside active edge329,800, P3-exit clip61,754; malformed=0. Rate ~1.351s/task; remaining ~157min at this rate.


### 2026-11-03 — 1 nm checkpoint 1,525/8,421
- PID14588 active, current `[f1,551nm,m42]`, elapsed2,047.2s. Checkpoint SHA256 `30B7A69CE0CF27984458CD335D49F6B2485DA81BEC308358A434ECC1AB4FD532`; bound 1,525-row prefix SHA256 `22877949B63ECD8DB3B005ABE040CBFD516530582369C92A008B7317A8BA6E71` matches. JSONL held1,538 rows; 13 unbound trailing rows excluded. All rows valid; 902,800 rays: in-array485,782, outside active edge347,182, P3-exit clip69,836; malformed=0. Rate ~1.342s/task; remaining ~154min.


### 2026-11-03 — 1 nm checkpoint 1,650/8,421
- PID14588 active; during the requested 1,625 check it advanced to 1,650/8,421, current `[f1,588nm,m38]`, elapsed2,183.5s. Checkpoint SHA256 `37C2E7FD9A4BF77C34A29596F47899BA84D4D48B36C95101283ABF5B0892D865`; bound-prefix SHA256 `16144E5F6A17B00F2D15A94292F1F491F470B959C843B1545682EB10C4917902` matches. JSONL had1,660 rows; ten trailing rows excluded. All valid; 976,800 rays: in-array517,241, outside active edge374,207, P3-exit clip85,352; malformed=0.


### 2026-11-03 — 1 nm runner fiber-boundary audit at 1,700 rows
- Checkpoint 1,700/8,421, active PID14588, current f2@204nm/m108; checkpoint SHA256 `D0CBD56B89A02969C46DDD6C225991C04C2E7A55F8B18FB534E24B075CCBB84D`; bound-prefix SHA256 `D25CCA47B10B4D57CCD7D75DFECEAFB165FF34E9981A8872DB2833FBEAD460CD` matches. JSONL had1,721 lines; 21 trailing lines excluded.
- Bound prefix had 1,685 f1 tasks (first f1@200nm/m110, last f1@600nm/m38) and 15 f2 tasks (first f2@200nm/m110, last f2@204nm/m108). Exactly one ordered fiber transition at row1,686; 1,700 task keys unique, malformed lines=0. This only indicates the task sequence has reached the f1 wavelength endpoints; it does not mean all f1 order tasks or f1 coverage have completed. Continue until the selected task manifest is complete and audit every fiber/order grouping.


### 2026-11-03 — 1 nm checkpoint 1,850 / fiber-boundary continuation
- Read-only live check: PID14588 is active; 1nm candidate±adjacent runner at 1,850/8,421, current f2@235nm/m97, elapsed 2,438.68 s. CPU load reported 100%; the seven previously active validation PIDs (2668, 2760, 9424, 10668, 14836, 19976, 23632) also remain active. No heavy work was started.
- Checkpoint `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_candidate_envelope_fullcore_primaryNA_1nm_v1/checkpoint.json` reports 1,850 rows and 1,110,000 rays; SHA256 `6AEFEE93035FB3988B4D5737B36413C0D38D2A458BBA4D3D493F98BDAFC4E8BE`. Independent SHA256 over the first 1,850 JSONL records is the same. The file had 1,880 physical lines; the 30 post-checkpoint tail rows were excluded from this audit.
- Bound task keys: 1,850 unique, malformed=0. Fiber1 has 1,685 rows (f1@200nm/m110 through f1@600nm/m38); fiber2 has 165 rows (f2@200nm/m110 through f2@235nm/m97); exactly one ordered transition at row 1,686. This is task ordering only: f1's presence at both wavelength endpoints does not establish completion of all its tasks or coverage acceptance.
- Bound finite-ray states: 601,121 in_array; 418,742 outside_array; 90,137 aperture_clip; total 1,110,000. These are finite 37-core×16-direction candidate+adjacent geometric results, not a continuous-domain or optical/LSF/FWHM acceptance result. No diffraction efficiency or physical solids are included.
- Mean elapsed rate is about 1.318 s/task (2,438.68/1,850); rough remaining time is about 2 h 24 min at unchanged rate, subject to task and system-load variation. Continue the existing process and verify later checkpoints; do not restart or duplicate it.


### 2026-11-03 — 1 nm checkpoint 1,950 integrity
- PID14588 active, 1,950/8,421 tasks; current f2@249nm/m92, elapsed2,563.26s. Checkpoint SHA256 `4543EECC22BF34D3E3DDF96D21E6E7CD8DD1D2D2B3E31C2E0210BA9412D4C7FC` matches independently hashed first-1,950 JSONL records. Physical JSONL had1,975 lines; 25 lines beyond the checkpoint excluded.
- Bound prefix has 1,950 unique task keys, malformed=0; f1=1,685 and f2=265, with a single ordered transition at row1,686. Rays=1,154,400: in_array628,974; outside_array434,976; aperture_clip90,450.
- Mean elapsed rate≈1.315s/task; rough remaining≈142min if unchanged. This remains a finite 37-core×16-direction candidate+adjacent geometric screen, not continuous coverage or optical/FWHM acceptance. Continue the existing runner without restart or duplicate work.


### 2026-11-03 — 1 nm checkpoint 2,100 integrity
- PID14588 active at2,100/8,421; current f2@279nm/m81, elapsed2,743.10s. Checkpoint SHA256 `D496670D90E083A9D5585404B6CB3356432EBE75521041079353BE2006EC1036` matches independent hash of first2,100 JSONL records. Physical file held2,114 lines; 14 unbound tail records excluded.
- Bound keys=2,100 unique; malformed=0. Fiber1=1,685 (task order spans 200–600nm), fiber2=415 (through 279nm); one transition at row1,686. The presence of both fiber1 wavelength endpoints is not proof that all fiber1 tasks/orders are complete or accepted.
- Rays=1,243,200: in_array683,310; outside_array468,250; aperture_clip91,640. Mean elapsed≈1.306s/task; rough remaining≈138min if unchanged. Finite 37-node×16-direction candidate+adjacent geometry only; no continuous-NA bound, physical obstruction/efficiency or FWHM acceptance. Existing jobs were left running; no new compute started.


### 2026-11-03 — 1 nm checkpoint 2,225 integrity
- PID14588 active, 2,225/8,421 tasks; current f2@305nm/m74, elapsed2,890.99s. Checkpoint SHA256 `469BF353633A06A2543EDBA18567CD539415AC9E1A8AC422CB9E0671AAA5AACF` matches independently hashed first2,225 JSONL rows; physical JSONL has2,244 lines, excluding19 unbound tail rows.
- Prefix: 2,225 unique task keys, malformed=0; f1=1,685, f2=540; one ordered transition at row1,686. Rays=1,317,200: in_array726,198; outside_array497,185; aperture_clip93,817.
- Mean throughput≈1.299s/task, rough remaining≈134min if unchanged. Continue existing run, no restart/duplicate. This remains finite 37-core×16-direction candidate+adjacent geometry, not continuous-domain or optical/FWHM acceptance; physical solids and efficiencies remain absent.


### 2026-11-03 — 1 nm checkpoint 2,350 integrity
- PID14588 active at2,350/8,421, current f2@332nm/m69, elapsed3,042.28s. Independent SHA256 of the checkpoint-bound first2,350 JSONL rows matches `0A25919BB7A62475E74BE1D25EC56AD2BFEFB1FA1B7C8A337D0E2849C3E9BA0C`; checkpoint SHA is identical. Physical JSONL has2,375 rows; 25 trailing rows excluded.
- Prefix: 2,350 unique keys, malformed=0; f1=1,685, f2=665, sole ordered fiber transition row1,686. Rays=1,391,200: in_array767,121; outside_array527,032; aperture_clip97,047.
- Mean throughput≈1.295s/task; rough remaining≈131min if unchanged. Continue current runner. This is a finite 37-core×16-direction candidate+adjacent geometry screen only; no continuous-domain, physical obstruction/efficiency, PSF or FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 2,475 integrity
- PID14588 active at2,475/8,421; current f2@361nm/m61, elapsed3,185.42s. Independently hashed first2,475 JSONL rows match checkpoint SHA256 `E10DAD7138CB92F5DFA29ACDFB3D8A703348563F89C9DB78E23A9E2DF8E4B0A8`. Physical JSONL contains2,498 lines; 23 tail rows beyond the checkpoint excluded.
- Bound prefix has2,475 unique keys, malformed=0; f1=1,685, f2=790, one transition at row1,686. Rays=1,465,200: in_array807,109; outside_array556,529; aperture_clip101,562.
- Average≈1.287s/task; rough remaining≈128min at constant speed. Continue existing computation. This remains a finite 37-node×16-direction geometric screen; no continuous-NA bound, physical obstruction/efficiency or optical/FWHM conclusion.


### 2026-11-03 — 1 nm checkpoint 2,550 integrity
- PID14588 active at2,550/8,421; current f2@379nm/m57, elapsed3,271.59s. Checkpoint SHA256 and independently hashed first2,550 JSONL rows both equal `5149C6FBA159725A17C4A9CAD8EB4FA1EE71336C5CF8A964FB8881C1DCDF9B64`. Physical JSONL has2,575 rows; exclude25 trailing rows beyond checkpoint.
- Bound prefix: 2,550 unique keys, malformed=0; f1=1,685, f2=865, one transition row1,686. Rays=1,509,600: in_array830,139; outside_array574,208; aperture_clip105,253.
- Average≈1.283s/task; rough remaining≈126min if throughput remains stable. Continue current job; this is finite 37-core×16-direction candidate+adjacent geometry screening, not continuous or optical acceptance.


### 2026-11-03 — 1 nm checkpoint 2,675 integrity
- PID14588 active at2,675/8,421; current f2@409nm/m54, elapsed3,416.07s. Checkpoint SHA256 `8BC35AD687E52CDD92DF97CB2FBBAD0B3901BD976A5FB3887AEFC2C65C36A2C5` matches independent hash of first2,675 JSONL rows. File had2,692 lines; 17 post-checkpoint rows excluded.
- Prefix: 2,675 unique task keys, malformed=0; f1=1,685, f2=990; transition row1,686. Rays=1,583,600: in_array868,243; outside_array602,610; aperture_clip112,747.
- Mean≈1.277s/task; rough remaining≈122min if rate holds. Keep existing run. This is finite 37-core×16-direction candidate+adjacent geometry screening and cannot establish continuous coverage, physical obstruction/efficiency, or PSF/FWHM.


### 2026-11-03 — 1 nm checkpoint 2,750 integrity
- PID14588 active at2,750/8,421; current f2@428nm/m51, elapsed3,516.98s. The checkpoint SHA256 `D05BDF3D6BE3ABF3304367A75EBD442FC7617353039498D95780D314361305A5` matches the independently computed first2,750-row prefix. Physical JSONL has2,770 rows; 20 post-checkpoint lines excluded.
- Prefix: 2,750 unique keys, malformed=0; f1=1,685, f2=1,065; one ordered transition row1,686. Rays=1,628,000: in_array889,729; outside_array620,509; aperture_clip117,762.
- Mean throughput≈1.279s/task, rough remaining≈121min if unchanged. Keep current run. This is finite 37-core×16-direction candidate+adjacent geometry screening, not continuous-domain/physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 2,850 integrity
- PID14588 active at2,850/8,421; current f2@453nm/m50, elapsed3,629.21s. Checkpoint SHA256 `96F440A2A8A6A0881FAAFF5CE333CCC78295DFE91D763B5931BA5E081A8E35A8` matches independent SHA256 over the first2,850 JSONL records. File had2,868 physical rows, excluding18 unbound tail rows.
- Prefix: 2,850 unique task keys; malformed=0; f1=1,685, f2=1,165; single transition row1,686. Rays=1,687,200: in_array918,735; outside_array642,567; aperture_clip125,898.
- Mean≈1.273s/task; rough remaining≈118min at unchanged rate. Continue active runner; this is finite 37-core×16-direction candidate+adjacent geometry only, without continuous-domain, body-obstruction/efficiency or optical/FWHM qualification.


### 2026-11-03 — nominal GPU scout v2 chief-ray calibration repair
- Remote v1 orchestrator completed f5/400nm/m56 37/37, then row2 f5/200nm/m110 stopped immediately with `KeyError: 'xy'`. The center ray was not missing: independent direct trace returned status `ok`, xy `[36.69918454, 35.10104417] mm`. The failing calibration values were 194.0–195.375nm, all `aperture_clip` at P3_exit; valid samples form a continuous 195.5–206nm segment (36 left and 48 right of 200nm).
- Preserved v1 row1/output and row2 failure log. Added isolated v2 runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_fiber_batch_v2.py` SHA256 `BFD7DEEA0132C74C9CD31B41DF05A527656E31F822813DBA8D7894E2B4C5F347`; only chief-ray sample filtering/status validation and metadata changed. Propagation, pixel and extraction equations unchanged. Added v2 resume orchestrator SHA256 `4C1667935860BAF4952C6BEDE5E87CC376733821480591608C34C8A3F6BB02F6`; it requires exact matching v1 FAILED_ROW seed, carries row1 forward under v1 hash, retries row2, and continues later rows.
- Plan preflight: 13 unique rows; row1=f5/400/m56, row2=f5/200/m110. Remote code hashes match local. Resume PID7480; at 2026-11-03 21:18:25 +08 row2 was 7/37, GPU 100%/880MiB, data volume available 2,820,476,928B. Expected 12 new rows×47,400,000B=568,800,000B, leaving about2.25GB if estimates hold; 2GB reserve enforced before each row.
- Current validation is L1/static + in-progress computed rows only. The p201 nominal scout remains truncated/low-resolution candidate screening; no frozen W90, converged FWHM, full-band coverage, or PASS. Continue monitoring manifest, node/checkpoint hashes, logs, and free space; then run all remaining planned rows without recomputing row1.


### 2026-11-03 — 1 nm checkpoint 2,950 integrity
- During the requested 2,925 audit, PID14588 advanced to2,950/8,421; current f2@479nm/m48, elapsed3,741.19s. The SHA256 over first2,950 JSONL rows matches checkpoint `0B03AB9785B3D665502A6A174525CE408800D41FC24B6158C93E7484C222707B`. Physical file had2,960 rows; ten tail rows excluded.
- Bound prefix: 2,950 unique keys, malformed=0; f1=1,685, f2=1,265; one transition at row1,686. Rays=1,746,400: in_array945,571; outside_array665,006; aperture_clip135,823.
- Mean throughput≈1.268s/task; rough remaining≈116min at same rate. Existing run continues. Finite 37-core×16-direction candidate+adjacent geometry only; not continuous acceptance or optical/FWHM.


### 2026-11-03 21:21 +08 — GPU scout resume checkpoint
- v2 row2 f5/200nm/m110 completed 37/37 in 182.65s, result SHA256 `014DE3FA1EDC96DE45D239A33CDE760A75291F8E05D339DA23816EF4C605A1D6`. The calibrated chief-ray metadata records 84 valid points (36 left, 48 right) and 12 rejected P3_exit clips; the invalid samples were excluded.
- v2 manifest now has two rows (v1 row1 carried forward and v2 row2); row3 f5/200nm/m111 started and was 1/37 at 21:21:03. Available data disk: 2,800,041,984 bytes. The p201 scout remains screening-only.


### 2026-11-03 — 1 nm checkpoint 3,075 integrity
- PID14588 active and advanced to3,075/8,421 while auditing the requested3,050 checkpoint; current f2@513nm/m45, elapsed3,897.08s. First3,075 JSONL records hash to `C15F11E004E5A079D6F0F6CECDB6B9340D48499DD5762045A538343B970221DB`, matching the checkpoint. Physical file had3,089 lines; 14 unbound trailing rows excluded.
- Prefix: 3,075 unique keys, malformed=0; f1=1,685, f2=1,390, transition row1,686. Rays=1,820,400: in_array979,045; outside_array691,950; aperture_clip149,405.
- Average≈1.267s/task; rough remaining≈113min at unchanged rate. Continue existing computation; finite 37-core×16-direction geometry only, no continuous/physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,200 integrity
- PID14588 active; during the requested3,175 check it advanced to3,200/8,421, current f2@549nm/m40, elapsed4,043.44s. Independent SHA256 of first3,200 JSONL rows matches checkpoint `7AFFCAA342D57A7C8084468FE9904383578D07EF43570325BA77586EEA6C7E67`. Physical JSONL had3,216 lines; exclude16 rows beyond checkpoint.
- Prefix: 3,200 unique keys, malformed=0; f1=1,685/f2=1,515; single ordered transition row1,686. Rays=1,894,400: in_array1,010,830; outside_array719,268; aperture_clip164,302.
- Mean≈1.264s/task; rough remaining≈110min at unchanged rate. Existing runner continues. Finite 37-core×16-direction candidate+adjacent geometry only, not continuous optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,300 integrity
- During requested3,275 audit, PID14588 advanced to3,300/8,421; current f2@578nm/m39, elapsed4,154.93s. SHA256 over first3,300 JSONL records matches checkpoint `A58B754FFCF7AEF05B3B14FACFBFB53CB286845E6C6798B9DC8C182E7DFCC22B`. Physical JSONL has3,314 lines; 14 trailing unbound lines excluded.
- Prefix: 3,300 unique keys, malformed=0; f1=1,685, f2=1,615; one ordered transition at row1,686. Rays=1,953,600: in_array1,036,342; outside_array740,027; aperture_clip177,231.
- Mean≈1.259s/task; rough remaining≈107min at current rate. Keep existing run; finite 37-core×16-direction geometry only, no continuous/physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,375 / fiber-3 transition
- PID14588 active at3,375/8,421, current f3@201nm/m111, elapsed4,244.11s. The independently computed SHA256 over the first3,375 JSONL records equals checkpoint `EE90FE9E17541DD9F97927D0989CD5D645C6C31BDF50469EF19D498B026F8246`; 3,395 physical rows include20 post-checkpoint tail rows, excluded.
- Prefix has3,375 unique task keys, malformed=0; f1=1,685, f2=1,685, f3=5. Ordered fiber transitions occur at rows1,686 (f1→f2) and3,371 (f2→f3). Endpoints/order presence are only task ordering, not completion or acceptance.
- Rays=1,998,000: in_array1,057,839; outside_array752,576; aperture_clip187,585. Mean≈1.257s/task; rough remaining≈106min. Continue without restarting. The screen remains finite 37-core×16-direction candidate+adjacent geometry and does not prove continuous coverage, physical obstruction/efficiency, PSF or FWHM.


### 2026-11-03 — 1 nm checkpoint 3,525 integrity
- During the requested3,500 check PID14588 advanced to3,525/8,421, current f3@229nm/m97, elapsed4,407.12s. The SHA256 over first3,525 JSONL rows matches checkpoint `BAFB0FE03D755239CDE8E7B2BEFCC65A1C8DE3DC1C5EB0EA6CBC6FA0B733D185`; 3,542 physical rows include17 unbound tail rows, excluded.
- Prefix: 3,525 unique keys, malformed=0; f1=1,685/f2=1,685/f3=155; transitions at rows1,686 and3,371. Rays=2,086,800: in_array1,116,013; outside_array782,906; aperture_clip187,881.
- Mean≈1.251s/task; rough remaining≈102min. Continue current run. Finite 37-core×16-direction candidate+adjacent geometry only; no continuous domain, body obstruction/efficiency, PSF or FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,675 integrity
- PID14588 advanced to3,675/8,421 during checkpoint review; current f3@257nm/m88, elapsed4,573.17s. SHA256 over the first3,675 JSONL rows matches checkpoint `E7940647BBB0289C7AFFB2E237999DCFD02E252FAAD7297A7F5B7CF9D8E11EDE`; physical file had3,687 rows, excluding12 unbound tail lines.
- Prefix: 3,675 unique keys, malformed=0; f1=1,685/f2=1,685/f3=305; transitions rows1,686 and3,371. Rays=2,175,600: in_array1,172,200; outside_array814,554; aperture_clip188,846.
- Mean≈1.244s/task; rough remaining≈98min. Continue running task. Screen remains finite 37-core×16-direction candidate+adjacent geometry and cannot establish continuous or physical optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,825 integrity
- During review of the 3,800 checkpoint, PID14588 advanced to3,825/8,421; current f3@287nm/m80, elapsed4,734.59s. Independent first3,825-row JSONL SHA256 `08F2A0A7F0A4A2CAC81C053805CD066DE55C93B9A83F8716CC7D2EDEE63DD979` matches checkpoint. Physical JSONL has3,838 rows; exclude13 trailing rows.
- Prefix: 3,825 unique keys, malformed=0; f1=1,685/f2=1,685/f3=455; transitions row1,686 and3,371. Rays=2,264,400: in_array1,225,133; outside_array848,739; aperture_clip190,528.
- Mean≈1.239s/task; rough remaining≈95min at unchanged rate. Continue existing process. Finite 37-node×16-direction candidate+adjacent geometric screening only; not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 3,950 integrity
- PID14588 active at3,950/8,421; current f3@314nm/m70, elapsed4,870.54s. Independently hashed first3,950 JSONL rows match checkpoint SHA256 `BF4A694B3A47899B3A066B0A03D9536E1D8535BF8A1520EC2E7B7BBF5627B257`; physical file had3,987 lines, excluding37 unbound tail rows.
- Prefix: 3,950 unique keys, malformed=0; fiber counts f1=1,685/f2=1,685/f3=580; transitions row1,686 and3,371. Rays=2,338,400: in_array1,267,265; outside_array877,643; aperture_clip193,492.
- Mean≈1.233s/task; rough remaining≈92min if unchanged. Continue active runner. Finite 37-core×16-direction candidate+adjacent geometric screen only; no continuous domain, physical obstruction/efficiency or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 4,200 integrity
- During the 4,175 review PID14588 advanced to4,200/8,421; current f3@370nm/m62, elapsed5,120.92s. SHA256 over the first4,200 JSONL records matches checkpoint `77D310BD52006830CF3060A411D8C03C62C4EFE87A9B515B210EFFD16D6BBAA9`; physical file has4,217 rows, so17 tail rows excluded.
- Prefix: 4,200 unique task keys, malformed=0; f1=1,685/f2=1,685/f3=830; transitions at rows1,686 and3,371. Rays=2,486,400: in_array1,347,887; outside_array935,392; aperture_clip203,121.
- Mean≈1.219s/task; rough remaining≈86min. Keep the running job. Finite 37-node×16-direction candidate+adjacent geometry only; no continuous coverage bound or physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 4,425 integrity
- Requested check at4,425; PID14588 active, current f3@425nm/m54, elapsed5,322.31s. First4,425 JSONL rows hash to `1F6EB9BF39EC41B299D2938B8F47662C4396973B2A161B3F5B8198D9680638EF`, matching checkpoint. Physical JSONL has4,465 rows; 40 tail rows excluded.
- Prefix: 4,425 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,055; transitions at rows1,686 and3,371. Rays=2,619,600: in_array1,415,501; outside_array985,922; aperture_clip218,177.
- Mean≈1.203s/task; rough remaining≈80min. Keep running. Finite 37-core×16-direction candidate+adjacent geometric screen only; no continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 4,700 integrity
- PID14588 active at4,700/8,421; current f3@497nm/m46, elapsed5,568.98s. Independently hashed first4,700 JSONL rows match checkpoint SHA256 `EA5B3A152B799268EC6C0C139636A8AB4E3B049D586271FCE40C3B20F1CA64FE`; file had4,727 physical rows, 27 trailing rows excluded.
- Prefix: 4,700 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,330; transitions at rows1,686 and3,371. Rays=2,782,400: in_array1,491,399; outside_array1,045,419; aperture_clip245,582.
- Mean≈1.1859s/task; rough remaining≈74min at current average. Continue existing process. This remains a finite 37-core×16-direction candidate+adjacent geometric screen; no continuous coverage or physical-optics/FWHM conclusion.


### 2026-11-03 — 1 nm checkpoint 4,950 integrity
- PID14588 active at4,950/8,421; current f3@567nm/m41, elapsed5,796.94s. SHA256 of first4,950 JSONL rows matches checkpoint `45086C19272A04FA30842E57D70C5A85DBB0A17BB99B2D9EDE76470DE8E47FD6`; 4,982 physical rows include32 unbound tail rows, excluded.
- Prefix: 4,950 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,580; transitions at rows1,686 and3,371. Rays=2,930,400: in_array1,556,459; outside_array1,094,986; aperture_clip278,955.
- Mean≈1.171s/task; rough remaining≈68min. Continue existing process. This finite 37-core×16-direction candidate+adjacent geometry screen does not bound continuous coverage or establish obstruction/efficiency, PSF or FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,050 integrity
- During requested5,025 review PID14588 advanced to5,050/8,421; current f3@598nm/m39, elapsed5,911.57s. SHA256 of first5,050 JSONL rows matches checkpoint `240F2F6436105FC288568C249A54E5F081FBCD08F8094EE4FD4B3533E493B9FD`. Physical file had5,076 rows; 26 unbound tail rows excluded.
- Prefix: 5,050 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,680; transitions at rows1,686/3,371. Rays=2,989,600: in_array1,582,626; outside_array1,114,236; aperture_clip292,738.
- Average≈1.1706s/task; rough remaining≈66min if unchanged. Continue existing runner; finite 37-core×16-direction candidate+adjacent geometry only, not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,125 / fiber-4 transition
- PID14588 active at5,125/8,421, current f4@214nm/m104, elapsed6,003.97s. First5,125 JSONL rows SHA256 `215DAA68DFB34ED452C6CB2DB02D55D75184713933BC183FF553401D2DDE5E3E` matches checkpoint. Physical JSONL had5,163 rows; exclude38 tail rows.
- Prefix: 5,125 unique keys, malformed=0; counts f1=1,685/f2=1,685/f3=1,684/f4=71. Ordered transitions at rows1,686,3,371,5,055. These are sequence transitions only; endpoints do not establish all tasks/coverage.
- Rays=3,034,000: in_array1,612,519; outside_array1,128,669; aperture_clip292,812. Mean≈1.1715s/task; rough remaining≈64min. Continue current process. Finite 37-core×16-direction candidate+adjacent geometry only; not continuous or physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,325 integrity
- Requested5,325 review: PID14588 active, current f4@250nm/m92, elapsed6,239.05s. The SHA256 over first5,325 JSONL rows matches checkpoint `C5E6A961966EA9B867180B272EC44D1BCA6F2CC9F64B103FE35387C59E87082D`; file had5,354 physical rows, excluding29 tail rows.
- Prefix: 5,325 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=271; transitions row1,686/3,371/5,055. Rays=3,152,400: in_array1,687,696; outside_array1,170,547; aperture_clip294,157.
- Mean≈1.172s/task; rough remaining≈61min. Continue current run. Finite 37-core×16-direction candidate+adjacent geometry only; no continuous-domain or physical optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,425 integrity
- During the requested5,400 check PID14588 advanced to5,425/8,421, current f4@270nm/m85, elapsed6,376.16s. SHA256 over first5,425 JSONL rows matches checkpoint `EBEC1BC7AEEDB6553BE5B70182148E9326F643CA43E41EB00E49A0D05C9D8959`; physical file has5,448 rows, excluding23 unbound tail records.
- Prefix: 5,425 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=371; transitions at rows1,686/3,371/5,055. Rays=3,211,600: in_array1,723,977; outside_array1,192,744; aperture_clip294,879.
- Mean≈1.175s/task; rough remaining≈59min. Continue the active run. Finite 37-core×16-direction candidate+adjacent geometric screen only, not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,525 integrity
- During requested5,400 follow-up, PID14588 advanced to5,525/8,421; current f4@291nm/m75, elapsed6,503.84s. A lightweight independent scan hashed the first5,525 JSONL lines and extracted each task key; prefix SHA256 `D8406DF704634ABAD8240FA46A089CCC5D7F29BE0125887E7217AB1C64511A4A` matches checkpoint. Physical file had5,550 rows; 25 post-checkpoint tail rows excluded.
- Prefix: 5,525 unique keys; malformed/unparsed=0; f1=1,685/f2=1,685/f3=1,684/f4=471; transitions row1,686/3,371/5,055. Endpoints are task order only.
- Mean≈1.177s/task; rough remaining≈57min. Continue active runner. This is finite 37-core×16-direction candidate+adjacent geometric screening only; no continuous-domain or physical-optics/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,650 integrity
- PID14588 active at5,650/8,421, current f4@317nm/m71, elapsed6,663.21s. Lightweight prefix scan independently hashes first5,650 JSONL rows to `A069EE0A07C57C64DA1EC10DEBB65D77A96686BB230C3CA0043FEDD0837D92CF`, matching checkpoint. Physical file had5,674 rows; 24 tail rows excluded.
- Prefix: 5,650 unique task keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=596; transitions row1,686/3,371/5,055.
- Mean≈1.179s/task; rough remaining≈55min. Continue current runner. Finite 37-core×16-direction candidate+adjacent geometry screen only; no continuous or physical optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 5,825 integrity
- PID14588 active at5,825/8,421, current f4@356nm/m64, elapsed6,874.60s. A lightweight key scan independently hashed the first5,825 JSONL records to `C8E8CFEC1DFE24B412B06049B2A90A9BF78353EFCAB9611BABFC030754FF2CA4`, matching checkpoint. Physical file contains5,850 rows; 25 tail rows excluded.
- Prefix: 5,825 unique keys, malformed/unparsed=0; f1=1,685/f2=1,685/f3=1,684/f4=771; transitions at1,686/3,371/5,055.
- Mean≈1.180s/task; rough remaining≈51min. Continue runner. Finite 37-core×16-direction candidate+adjacent geometry only; not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,025 integrity
- PID14588 active at6,025/8,421; current f4@404nm/m57, elapsed7,098.37s. Independent key-scan SHA256 of the first6,025 JSONL rows `8154527583B0046AE4C3FF4AC115F2D1B39FEF48302320F16CEBA649FB097167` matches checkpoint. Physical JSONL has6,048 lines; 23 tail lines excluded.
- Prefix: 6,025 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=971; transitions at rows1,686/3,371/5,055.
- Mean≈1.179s/task; rough remaining≈47min. Continue current job. Finite 37-core×16-direction candidate+adjacent geometry only, no continuous coverage or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,225 integrity
- PID14588 active at6,225/8,421, current f4@455nm/m49, elapsed7,309.89s. Lightweight first6,225-row prefix SHA256 `BDEFD1F8D44B2C1FF62FE245D74009D1C5962D779A0E84ACE9B3F9B307D942A1` matches checkpoint; physical file has6,250 rows, 25 trailing rows excluded.
- Prefix: 6,225 unique task keys, malformed/unparsed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,171; transitions row1,686/3,371/5,055.
- Mean≈1.175s/task; rough remaining≈43min. Continue current runner. Finite 37-core×16-direction candidate+adjacent geometry only; no continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,450 integrity
- PID14588 active at6,450/8,421, current f4@515nm/m45, elapsed7,538.48s. Independent SHA256 over first6,450 JSONL records matches checkpoint `FC862B0543BCCF96BC6CFAB603C207888BF04332AB7EB9665777369053ED3B38`; 6,463 physical rows include13 unbound tail rows, excluded.
- Prefix: 6,450 unique task keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,396; ordered transitions at1,686/3,371/5,055.
- Mean≈1.169s/task; rough remaining≈38min. Continue current process. This remains finite 37-core×16-direction candidate+adjacent geometric screening, not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,650 integrity
- PID14588 active at6,650/8,421; current f4@573nm/m38, elapsed7,747.05s. Independent first6,650-row prefix SHA256 `444850BCD987D51E3350EC60A1F7ABEB0A5B594EE2A5422263E9954FE4977B03` matches checkpoint; physical JSONL has6,675 lines, excluding25 trailing rows.
- Prefix: 6,650 unique keys, malformed/unparsed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,596; ordered transitions row1,686/3,371/5,055.
- Mean≈1.165s/task; rough remaining≈34min. Continue current runner. Finite 37-core×16-direction candidate+adjacent geometry only, not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,750 / fiber-5 transition
- PID14588 active at6,750/8,421, current f5@203nm/m110, elapsed7,839.54s. SHA256 of first6,750 JSONL rows matches checkpoint `E2401C258D3E0F55E9CB7411108CE4FD8BF2113992A23F29730A7C61AEF28120`; physical file had6,762 rows, excluding12 tail rows.
- Prefix: 6,750 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=13. Ordered transitions at rows1,686/3,371/5,055/6,738. This indicates task ordering only, not full coverage.
- Mean≈1.161s/task; rough remaining≈32min. Continue existing runner. Finite 37-core×16-direction candidate+adjacent geometry only; not continuous, obstruction/efficiency or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 6,950 integrity
- PID14588 active at6,950/8,421; current f5@239nm/m96, elapsed8,048.06s. First6,950-row prefix SHA256 `15BF7E45D0C6AA1EA79BC43F1ADD6A7499BBB3F39216EC50FF9BB7B0BC49B276` matches checkpoint; physical file has6,973 lines, 23 trailing rows excluded.
- Prefix: 6,950 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=213; transitions at1,686/3,371/5,055/6,738.
- Mean≈1.158s/task; rough remaining≈28min. Continue current process. This finite 37-core×16-direction candidate+adjacent screen is not continuous or optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 7,175 integrity
- PID14588 active at7,175/8,421, current f5@284nm/m78, elapsed8,269.91s. First7,175-row SHA256 `D9228D0A8E00105E27A9967D77AE0823282C77C89D0EC4616E7CD7DCFBE04235` matches checkpoint; physical JSONL has7,194 lines, excluding19 trailing rows.
- Prefix: 7,175 unique keys, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=438; transitions at1,686/3,371/5,055/6,738.
- Mean≈1.153s/task; rough remaining≈24min. Continue current process. Finite 37-core×16-direction candidate+adjacent geometric screen only; no continuous/optical/FWHM acceptance.


### 2026-11-03 — 1 nm checkpoint 7,250 integrity
- PID14588 active at7,250/8,421, current f5@299nm/m76, elapsed8,343.82s. Independently streamed first7,250 JSONL rows; SHA256 `11233BBE276C4F123EB4547D1EF5321F27D9AC7F0E348C9BCFE804C82E04F3FC` matches checkpoint (case-insensitive hex comparison). Physical JSONL had7,288 lines; 38 trailing rows excluded from bound prefix.
- Prefix: 7,250 unique (fiber, wavelength, order) keys, duplicate=0, malformed=0; f1=1,685/f2=1,685/f3=1,684/f4=1,683/f5=513. Last key f5@299nm/m76; fiber transitions remain rows1,686/3,371/5,055/6,738.
- Checkpoint ray states: in_array=2,301,601; outside_array=1,577,866; aperture_clip=412,533. Runner has 8,421 tasks total; elapsed rate≈1.15s/task, rough remaining≈22.5min. Continue PID14588. This is finite 37-core×16-direction candidate+adjacent geometry only, no continuous-domain bound, mechanical solids, diffraction/efficiency, PSF/LSF or FWHM acceptance.


## 2026-11-03 22:40 +08：GPU v57边缘ROI支线

- 当前授权的Python/GPU独立验证持续进行，目标仍为200–600nm覆盖与完整有限芯/衍射/像元积分/固定提取下全带最差FWHM≤0.020nm，需全带自适应加密与收敛误差界。13行p201名义screen仅筛查，不能验收。
- 当前p401锚点f5/200nm/m110已37/37。虚拟401²局部patch加权ROI边缘0.9938%、有效阵列外局部patch能量占46.2835%；这些并非总PSF累计能量。全窗投影FWHM 0.126975nm随ROI变化，只作诊断。结果/checkpoint hashes及本地37个节点SHA审计见`Multifiber_Echelle_Zemax_Python_Validation_log.md`及`REPRODUCTION_v57_fullcore_gpu_roi_closure_v4.md`。
- 同一锚点p401 node19独立重算的401²像素图逐点完全一致；因此可复用p401图的中央网格。v5因operator hash常量拼写错误仅在预检退出；v6修复后13项绑定检查通过，PID37140运行p601外环。2026-11-03 22:39 +08为16/37，逐芯新增200,400个像素，复用160,801个中心像素；ext4余量2,266,243,072B，保留≥2GB。p601完成后按同一固定算子及色散校准审计p401→p601，必要时继续p801。
- GPU主机块设备约50GiB，数据盘ext4仍约20GiB；未调整分区或文件系统。全带最差FWHM、W90数值冻结和连续覆盖界仍未完成；任务状态不是PASS/FAIL。

### GPU ROI closure: p801 in progress
- Confirmed p401 and p601 full-core output snapshots: 37/37 node NPZ SHA matches checkpoint at each level. Operator manifest SHA 4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4.
- Corrected fixed-aperture pilot uses unmasked virtual ROI map only for W90 and detector-active map for profile integration, with no renormalization. p401/p601 virtual W90=3268.902/4898.993um; pilot fixed width=4898.993um; active-map FWHM=0.126504/0.185682nm. Values are not acceptance because single anchor and ROI clipping/nonconvergence remain. Common p401 map equals p601 center crop exactly.
- p801 runner work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v7_nested.py SHA D4D1028C6A304A827D06DD1F87B5060F2A9DAB96C871A77A335BF369DDBC5AE7; guarded wrapper v2 SHA 99DBC831CFB9B71F2F307D21BF52C5917320DF9C1353771F4046FBB8CDA33351. Reproduction work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p801_and_fixed_audit_v1.md.
- Remote run02 PID46988 (child node1 PID46990; later node2 PID47120), output /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v5/f5_200nm_m110_nr64_np128_p801_s3_gpu/, log /mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p801_f5_200_m110_nr64_np128_20261103_run02.log. First verified checkpoint 1/37; keep >2,000,000,000B free.
- Data disk filesystem now uses full 50GiB device after parent-directed online ext4 resize; exact pre/post df and command are recorded in .../remote_logs/p801_host_resize_and_launch_20261103.txt. Prior p601 bytes/hash preserved.
- Overall task remains in progress: ROI closure, full-band calibration/holdout, adaptive worst-case scan, pupil/subpixel convergence and final FWHM error bound are pending.

### p801 run03 checkpoint-resume repair
- run02's node2 failed only while reconstructing summary FWHM: resume loop variable x shadowed the profile x-axis. Node1 p801 was already complete and hash-verified; preserved its checkpoint/map and error log.
- v8 runner renames these variables and permits v7 checkpoint reuse only if non-runner model/input hashes match, then verifies all existing node hashes. No propagation/extraction formula changes. Wrapper v3 resumes node1 checkpoint; PID48453, child PID48480, node2 active. Initial available space 32,575,062,016B.
- Continue p801 through 37/37; audit nested map/power/W90/fixed-profile convergence; then increase pupil and pixel subquadrature independently. Full-band calibration and worst-case acceptance remain open.


### 2026-11-03 — 1 nm finite geometry scan complete; optical follow-up shortlist generated
- CPU runner PID14588 completed normally: checkpoint `stage=complete`, 8,421/8,421 task keys, 4,985,232 ray traces; all five fibers have 401 wavelengths (200–600 nm at 1 nm spacing) in 2,005 fiber/λ pairs. Raw rows SHA `410B3C0D1603458F5ACD91D3274DD2CA8F7B161BF1DCDDF68F41AB339A12F557`; coverage SHA `7E9BCDF5BE1064C6D60A16903D479D01A8DFC9E655D2742E549651A012B5E8F8`; summary SHA `5F02E8899FC7F56FE55C65BA4AE944CBE6808FC582406CA323B073FFF060CC06`, each matches final checkpoint.
- Independent v2 final audit: 8,421/8,421 exact expanded-task keys; missing/unexpected/duplicate/malformed=0, node/direction errors=0, 2,005 coverage pairs, raw assigned/expanded union mismatch=0; state totals in_array=2,640,280; outside_array=1,815,512; aperture_clip=529,440. Weighted union 1.0000000000000016 is roundoff above one; raw assigned union is 592/592 for every pair. This is an any-assigned-order finite sampled geometric union, not proof each assigned order alone has full response, physical efficiency, or acceptance.
- Lowest assigned accepted-ray array margins: f1 288nm orders77–79, 0.001225px; f2 373nm orders59–61, 0.007314px; f3 361nm orders61–63, 0.022318px; f4 455nm orders49–50, 0.001749px; f5 316nm orders70–72, 0.002104px. Schedule set transitions: 130/130/130/130/129 by fibers1–5. Selection pool contains 1,379 candidate points (edges, transitions±1nm, minimum margins and coverage changes); GPU plan at `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_1nm_final_adaptive_selection_audit_v2/gpu_adaptive_plan.json`. Prioritize those five minimum-margin points plus 200/600nm endpoints for p601; assess handoff sides next; escalate to p801 only if ROI/profile convergence indicators require it. Keep adjacent orders as separate sensitivity cases, never blend geometrically without efficiencies.
- Audit code/reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/audit_v57_1nm_fullscan_adaptive_selection_v2.py` and `_v2_REPRODUCTION.md`; result SHA `7DA211FB503903F2893DFD84925A2A15551852C77CB510E14BC0547480BCC494`; plan SHA `A4705675C353043167EDF383E24A4D654B4A01E494D027DFB57FDDD572ED3809`. v1 finalizer failure is retained in its own directory/log and not treated as a result.
- Limits remain: 16 finite angular samples and 37 source nodes; no continuous-domain error bound, bodies remain undefined, no order efficiency, diffraction PSF/LSF or frozen full-band FWHM conclusion. The overarching validation remains active.

### Current GPU ROI checkpoint — 2026-11-03
- p801 same-anchor f5/200nm/m110 run completed 37/37; all node hashes matched checkpoint. p401/p601/p801 audit found W90=3268.902/4898.993/6528.949um and active fixed-pilot FWHM=0.126504/0.185682/0.247423nm. ROI dependence remains large; this remains a single-anchor diagnostic.
- p1001 v9 nested runner SHA `97604CBBD92DC446468181AE1BB8D323EAB2110A1373801C1B431249E82F2FA9`, wrapper SHA `322A017E2C3DF10E9A22CBE8CDF7255FCE021A6B1FA42E9AE7DBE5954991A4D4`, remote wrapper PID60649, node1 checkpoint verified, node2 active; remote free space ~32.38GB. See `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1001_nested_roi_v1.md`.
- Next: monitor the same p1001 wrapper, audit all 37 node hashes and nested p801/p1001 power/edge/W90/fixed active-profile differences; continue full-band adaptive calibration/holdout and ROI/pupil convergence. Final task remains open; no PASS/FAIL full-band FWHM conclusion yet.

### P1001/P1201 ROI checkpoint — 2026-11-03
- p1001 completed 37/37 and was hash-checked. Four-level p401/p601/p801/p1001 audit shows W90 3.269/4.899/6.529/8.159mm and fixed pilot aperture active-profile FWHM 0.126504/0.185682/0.247423/0.309227nm. Outer ring shares 55.48/43.70/35.97%; ROI remains unclosed. Details: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fixed_operator_roi_audit_f5_200nm_m110_v3/audit.json`.
- p1201 job active from p1001 nested reuse; runner SHA `DE074697795BA43ECD3C1760B317D62D62C3B04B515F242DA8D92FF020ABF523`, wrapper SHA `4BAA112F6FE7F63EDA9C47ACA9C0C1F7C0372D75A01FAB92B430AF9C51BAD2ED`, PID73510/node1 PID73513. See `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p1201_nested_roi_v1.md`.
- Continue p1201, then assess p1601/p2001 from measured W90, outer ring share, and fixed-aperture boundary clipping. Full-band branch calibration/holdout, coverage, sampling convergence, and worst-FWHM error bounds remain pending.


### Current authoritative GPU ROI status — 2026-11-04
- p1201 completed 37/37; node NPZ hashes, result/checkpoint/map hashes and p1001 parent checkpoint binding verified. Five-level audit is `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/fixed_operator_roi_audit_f5_200nm_m110_v4/audit.json` (SHA `AAF70B46CFC501D63760F39E36D179EED01460D796440A582335E47786F1A4A8`). W90 continues to grow to 9.789mm; fixed pilot profile FWHM rises to 0.372006nm; fixed strip still touches ROI edges and outer ring carries 30.53%. This does not close ROI or represent final fixed-branch extraction.
- p1601 diagnostic is active on verified host `cvm-para-ubuntu-20261020195904`, wrapper PID91089; at last verified checkpoint 3/37, node4 active. Runner/wrapper hashes and p1201 parent hashes are recorded in `REPRODUCTION_v57_f5_200_m110_p1601_nested_roi_v1.md`. Data disk is 50GiB ext4, 31.576GB free at last poll, GPU RTX4090 active. No duplicate launch.
- Next: monitor same PID to 37/37; audit nested crops, outer ring, W90 and fixed active-array profile; assess p2001 if p1601 remains ROI-sensitive. Keep pilot width status explicit. Then prioritize the full-band per-fiber/order calibration and holdout schedule plus adaptive worst-case points. Final task remains open; no full-band PASS/FAIL conclusion.

### 2026-11-04 01:22 +08 — p1601 midpoint checkpoint and audit preparation
- Reconnected read-only through configured `GPU-cloud4090` alias after the subagent's direct SSH attempt timed out; this was a connection-path timeout, not evidence that the host or job stopped. Host identity `cvm-para-ubuntu-20261020195904` matched.
- Same wrapper PID 91089 remains active. Node 17 completed and passed verification: result JSON SHA256 `7FDC2D467F49D80BFC82EDC433174BAB9654C0B1D8122ED8763FD3EBC30EA6D7`; node17 NPZ SHA256 `86090BE609A7F521249C3E51408D87158F53192B524B0ABBD9CD571BEA1A1816`. Checkpoint is 17/37; node18 PID 106427 was active at the last poll. Log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1601_f5_200_m110_nr64_np128_20261104_run01.log`.
- `/dev/vdb` mounted at `/mnt/stack_simu_data`: 52,655,996,928 bytes total, 31,306,506,240 bytes free; RTX4090 at 100% utilization, 1,158 MiB used. No job restart or duplicate launch.
- Six-level ROI audit v5 is prepared and hash-bound: script SHA256 `E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654`, reproduction note SHA256 `AB5D9772D157D02BD8D2E999C3EF3E1A573E46C8964C7C5941BD0C3B9A4BA591`, analysis module `analyze_fixed_extraction_batch_v2_stream.py` SHA256 `FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`; operator manifest SHA256 remains `4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`. Audit requires all six levels and 37 node NPZ hashes; p1601 raw outputs are still remote. Local D: has about 303.2 GB free, but prefer remote audit and collect compact outputs when practical.
- This remains a single-anchor ROI diagnostic. The 200–600 nm adaptive branch coverage, frozen extraction widths/dispersion holdouts, sampling convergence and worst-case extracted FWHM error bound are still pending; no final PASS/FAIL.

### 2026-11-04 01:24 +08 — p1601 checkpoint 18/37
- Read-only SSH through the configured `GPU-cloud4090` alias reverified the same host and wrapper PID91089 after the subagent's direct SSH timeout. Node18 completed and passed the wrapper hash check: result JSON SHA256 `1E93283C050CB1AAAA455EE45753B51855CAB14AA503C6F31014C0A6899ACDFC`, node18 NPZ SHA256 `4AF74C623BD9887392ADA613AB342C00D72F4DBA741725C7C14C70327E3F98BB`; checkpoint 18/37. Node19 PID108166 active at 17:24:25 UTC. Log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p1601_f5_200_m110_nr64_np128_20261104_run01.log`.
- Persistent data disk has 52,655,996,928 bytes total and 31,287,201,792 bytes free; RTX4090 100% utilization, 1,158 MiB used. No restart or duplicate launch.
- The v5 audit and two exact-hash dependencies are staged in a remote isolated directory for post-37/37 execution; raw p1601 data remains in its original output directory. Audit output and compact evidence still need to be collected locally.
- Objective remains open: this is one anchor's ROI convergence diagnostic, not the full-band coverage/FWHM acceptance.


### 2026-11-04 01:25 +08 — remote audit dependency staging verified
- The isolated transfer directory is `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/project/work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v3_transfer_20261103/`. Independent remote `sha256sum` matched the local v5 audit script (`E73CF1DDF3F5884A21D1339186692BE8A990012B62F4D74814ED34517D61B654`), analysis module (`FC51A57870B2A6674ED6FEF363EB50185F5D2A00CB3430D1C508140E8366016D`) and operator manifest (`4107687B6615E70886C5330356F1F9D9B753333AF2D1A1F7D2940B87AEBE95B4`). Original result data was not modified.
- Remote log independently shows node18 verified 18/37 and node19 started at 17:24:07 UTC; continue the same wrapper. Audit is not runnable until p1601 reaches 37/37.

### 2026-11-04 01:27 +08 — p1601 checkpoint 19/37
- Same remote wrapper PID91089 verified via `GPU-cloud4090`. Node19 completed in 128.3s: node NPZ SHA256 `A13FC475F066950512835298A54C7C9678DBCE482E3D36EF74682D33921AF9A2`, result JSON SHA256 `A4A054B4AF265EAEBA542FEC5C960EF81EA27D3A258C50E8FA377050DA037A18`; node20 PID109023 started and is active. Log tail shows `NODE_VERIFIED 19` then `NODE_START 20`, no error.
- `/dev/vdb` has 31,267,893,248 bytes available; RTX4090 at 100% utilization, 1,158MiB used. Keep same run/checkpoint; no duplicate submission.

### 2026-11-04 01:29 +08 — p1601 checkpoint 20/37
- Same wrapper PID91089 verified through `GPU-cloud4090`. Node20 completed and passed hash checks: result JSON SHA256 `BF6A39435B1B462CBBA913CFDBD3800CF1555E0781AB8B2A320A13AAB969A45A`, node20 NPZ SHA256 `957F923848B0FEF0C48152BD575FAF4A8F337C0AAC85562AD1527716D19E9BA4`; checkpoint 20/37. Node21 PID109793 active at remote UTC17:28:56.
- Disk available 31,248,592,896 bytes; RTX4090 100% utilization, 1,158MiB used. Continue same process without duplicate launch.

### 2026-11-04 01:32 +08 — p1601 checkpoint 21/37
- Read-only recheck through `GPU-cloud4090` after a transient SSH timeout confirmed the same wrapper PID91089 remained active. Node21 completed: result JSON SHA256 `5BEB8C73929FEBE06A6F52EB8D4EA46F616CB5C1632044999FF5AF2ACA40D796`, node21 NPZ SHA256 `951FDD5AABEA76424204765DA6AA540D80F8B2892DA0121575B66632A24636FF`; checkpoint 21/37. Log started node22 at remote UTC17:30:54.
- `/dev/vdb` available space at this checkpoint: 31,229,292,544 bytes. Continue existing run; no duplicate launch.


### 2026-11-04 04:10 +08 — p2001 ROI audit complete
- p2001 f5/200nm/m110 completed 37/37. Runner SHA256 `00A38AF861E6D07FE6BD2E2A4C8B6A4E8B6A4A8E6B86410CCB854DEF75D29C4F31CAEB`; result SHA256 `879714B0310E35187504806F38355AAC72B226B87A267934D8D4948B47FA9C6A`; checkpoint SHA256 `01AF6FD49031BF675E09BBFF2B0F3A4C9519863FBD1971C3F33CD05BBA9331A6`. 37/37 node hashes verified.
- Seven-level audit script `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v6_p2001.py`, SHA256 `0784E31326ACBDB501D32A606AB987C6A3B7E2866550F6883A2870E7E037C274`; result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v9/audit_nested_roi_v6_p2001_result.json`, SHA256 `EAF0EE1495345936243DAECA477F819E0E2D8688062C7BD711846C8F675AD68A`. All nested common crops are exactly equal; p1601→p2001 outer ring is 35.9809% of larger-ROI power. W90 grows 13.0493→16.3086mm and fixed pilot profile FWHM 0.495430→0.619099nm; p2001 W90 diameter occupies ~90.56% of its 18.009mm ROI. The ROI remains unclosed; no tail error bound.
- p2001 audit reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2001_nested_roi_audit_v6.md`. Next authorized step: p2401 nested outer-ring extension, only after verifying the p2001 37-node hash/checkpoint parent, unique output path and current host/GPU/disk. Estimated data ~1.7GB and runtime ~2.5h from p2001 measurements. Full-band calibration/holdout, coverage and final worst-FWHM convergence remain pending.


### 2026-11-04 04:18 +08 — p2401 resumed with corrected parent hash
- p2001 seven-level audit v6 confirms ROI remains open; p2401 is authorized as the next nested outer-ring diagnostic. Full-band validation remains active.
- First v13 start failed before any propagation because the pinned p2001 runner SHA had a typo. Preserved failure log `.../logs/p2401_f5_200_m110_nr64_np128_20261104_run01.log` and empty closure_v10 output; no deletion or overwrite.
- Corrected v14 runner SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`; wrapper v2 SHA256 `03A6D8791654438EAA728E4A44C7096A69D88C72A78B10905E121BD42C6E9FE1`. The sole source correction is the exact parent runner hash; propagation equations are unchanged.
- Rechecked p2001 checkpoint SHA and all 37 node hashes before launch; remote output closure_v11 absent; remote code hashes and py_compile passed; host/GPU/disk preflight passed. Corrected run started with wrapper PID177030 and node1 PID177031 at UTC20:17:12; log `.../logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log`; free disk 29,739,307,008B at start and RTX4090 active at first poll. Estimated output ~1.70GB, runtime ~2.55h; 2GB floor enforced. Reproduction `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2401_nested_roi_v2.md`; manifest `.../same_anchor_fullcore_roi_closure_v10/run_manifest_p2401_v2.json`.

- Progress update at UTC20:27:52: p2401 node3/37 verified (node3 elapsed 197.5s, NPZ SHA256 `63272D381272DCAC95381CACE4211429A2D5BA5C2BE85B673783DC0D4936649D`; result SHA256 `55F318C4C4F2D57A1E0E3903EC12B9F6FBA54E6C85ECC2E1D00E944C0C6A628C`); node4 PID182835 active. Disk free 29,518,147,584B; output pacing ~43.4MB/node. Continue same wrapper 177030.

- p2401 checkpoint update at UTC20:35:00: node5/37 verified, NPZ SHA256 `3B06573F1316CED0D3003E48A4932710043EC331CE5024ED453F0B48D46A0B0E`, result SHA256 `DEDBCF621F66853104C82EC4C8E63F2776335B5C63227A68563405117F5016A9`; node6 PID185819 active. Free disk 29,431,468,032B; continue wrapper177030.

- p2401 checkpoint update at UTC20:38:34: node6/37 verified, NPZ SHA256 `C0B2EB477F7CADA3993CD7C4039BB37F220A291A9CBF4C3CBE41CDFA04B56EDC`, result SHA256 `80F129FCD98F3A2C62B2893B829D663A8685401A89E6A44D8060DE804548AFF2`; node7 PID186953 active. Disk free 29,388,115,968B.

- p2401 checkpoint update UTC20:52:55: 10/37 verified; node10 elapsed199.4s, NPZ SHA256 `78A90D37384AC14ECEDEE8D22A19C5A938226C0577C1DA344ED43DC14640E8FD`, result SHA256 `CFC8FC5F34463B13D85B2452E8658D9A5D8BB78AC8D61C0647D9600EC7370B1E`; node11 PID192728 active. Disk free29,214,711,808B.

### 2026-11-04 — p2401 completed; eight-level ROI audit
- Corrected p2401 v14 run completed 37/37; wrapper is no longer active. The per-node checkpoint hashes were independently checked 37/37. Runner SHA256 `7BD033D882CFCD650C93AA26571CA22F762F6F985323BF78BFC8F97AE188C2B7`; result SHA256 `E576DCF8862FFBBD4E17A37732027A1C87A115CB6E97A8A0DCE5D1724EEC973E`; checkpoint SHA256 `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`; node37 NPZ SHA256 `B9FCFBE1390990404083F6D9E7BEFFBDA916EE92D614E790536294D2A7CEAC29`. Log: `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p2401_f5_200_m110_nr64_np128_20261104_run02.log` ended `COMPLETE_37_37`.
- New eight-level audit script `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_fixed_aperture_nested_roi_v7_p2401.py`, SHA256 `8402468723490D5C0C06C3ADFD63118FA32F9B71493810EC28DB5CDD4FC4282B`; remote execution completed. Result `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/audit_nested_roi_v7_p2401_20261104/audit_nested_roi_v7_p2401_result.json`, SHA256 `BB58BB9FB54E492D13FB3FC1AE4936593FB9A9E55847914F528C3038899EC8A9` (local and remote hashes match). All eight levels have 37/37 node hash matches; all seven adjacent common crops, virtual and active, have zero differing pixels; nested parent checkpoint chain is valid.
- ROI remains open. p2001→p2401 added ring is 30.5411% of p2401 local ROI power; W90 grows 16,308.591→19,567.565 µm. Pilot width remains 4,898.993 µm; active-array fixed profile FWHM grows 0.619099→0.742166 nm. p2401 ROI is 21.609 mm wide; W90 diameter is about 90.55% of it. Virtual ROI edge power is 0.1666%, yet active sensor excludes 71.3476% of virtual ROI power. No tail bound exists. This remains one edge anchor and cannot decide fullband resolution/coverage; full branch calibration/holdout, adaptive wave scan, pupil/subpixel convergence and worst-case bound remain pending.
- Reproduction: `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_v57_f5_200_m110_p2401_nested_roi_audit_v7.md`. p2401 raw outputs remain on the remote persistent disk under `.../same_anchor_fullcore_roi_closure_v11/f5_200nm_m110_nr64_np128_p2401_s3_gpu/`; only the compact audit JSON was collected locally. Remote data disk free at completion: 28,043,190,272 bytes; GPU idle.

### 2026-11-04 — p3201 nested ROI extension active
- Based on p2401 audit, ROI still open: p2001→p2401 added ring 30.5411%, W90 16.3086→19.5676mm, pilot fixed-profile FWHM 0.619099→0.742166nm. A p3201 outer-ring extension is now running as an edge-anchor diagnostic, reusing the verified p2401 core and computing only the larger patch's new pixels. It does not establish fullband acceptance.
- New code: runner `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/v57_fullcore_gpu_roi_closure_v15_nested_p3201.py`, SHA256 `817659F9518E78F2225E4AA6CC18DA5A078868B99DD395E1946A337CCE4809DC`; wrapper `.../v57_run_p3201_guarded_v1.py`, SHA256 `BFCA4153E0909142CA7D39C681C9061D55654524B5FB9A12003480ABE695F384`; pre-run `py_compile` passed locally and remotely. Run manifest `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/same_anchor_fullcore_roi_closure_v12/run_manifest_p3201_v1.json`.
- Preflight bound p2401 checkpoint SHA `177AB3044ABD0A32E2A8B9EA9DA043C5BF7521AEDB907794D22C78AB45A18229`; 37/37 node files matched checkpoint hashes, no missing/extra nodes. Unique v12 path absent; GPU idle and data disk had 28,042,280,960B free. Estimated runtime ~4h; ~3.02GB output and conservative peak <3.5GB, with ≥2GB reserve.
- Active remote wrapper PID230349, node1 PID230350, started UTC22:43:17; log `/mnt/stack_simu_data/STACK_simu/v57_gpu_migration_v1/logs/p3201_f5_200_m110_nr64_np128_20261104_run01.log`. First node active, GPU RTX4090 100%/2082MiB; data disk free 28,042,219,520B. Continue same run and verify per-node checkpoint hashes; no duplicate launch.
- p3201 checkpoint UTC22:51:56: node1/37 verified, 492.9s, 77,135,895-byte NPZ SHA256 `F35EE999FD9ADBBAAE043B69729392461FDA5E88A7AD9FBAA80CA0AAF263E790`, result SHA256 `FE9C7C25681A8A4831166B889A7C7929192F7BD5E8FE2E954A9ADAF4FC38CCA1`; node2 PID233311 active. Actual first node is slower than area-based estimate; revised runtime ~5.1h, output estimate ~2.95GB. Disk free 27,804,729,344B; GPU 100%/2082MiB.
- p3201 checkpoint UTC23:17:59: 4/37 verified; node4 elapsed 495.3s, NPZ SHA256 `2523F8663A999B6D384B9A8730421B24389E0309BBEC967233454E18FC44B261`, result SHA256 `2879151D116F4E58E5DEEE25C4CD1B7E008EFBA065FE4D19CD9FD78629B26EF5`, checkpoint SHA256 `402BB748D87AEDE964E9C0CBFAAC898CE22234F1E33C39D07C6D34F2B3052018`; node5 PID242603 active. Four nodes averaged 494.1s; remaining ETA ~4.6h. Free disk 27,573,915,648B, GPU active.
- p3201 checkpoint UTC23:26:42: 5/37 verified; node5 elapsed495.8s, NPZ SHA256 `132F8D71D8E908CAB27E2D843D67D4FAE7B540591252D94141570AC715CDD854`, result SHA256 `1B77EC534089FC75A74D69FB122977FD02DC093B77EFE4FD495786C24987B549`, checkpoint SHA256 `D1285D1F98CE2C93BA60612A0DE9ACBA1D78FCB2B06DF3AA168C35D0B239C011`; node6 PID245732 active. Five-node mean 494.4s, remaining ETA ~4.4h. Disk free27,496,894,464B; GPU100%/2082MiB.


- p3201 checkpoint UTC23:35:25, 6/37 verified. Node6 elapsed 496.2s; NPZ SHA256 `12B2D9396E808061CB26401581E4C5A1AC222EDDC7353CB34891FEE4E9391845`, result SHA256 `98DFE59217816702B37CF3909BB410FB1B0E90F51BFC5F8E78F73345900AE65A`; cumulative checkpoint SHA256 at 6/37 `EB3983F51FDBC0198FC7D2489101E417FC10AE9EF444EE9B95516FC4B83BBC23`. Node7 PID249333 was active at UTC23:37:56, elapsed 152s; wrapper PID230349 alive. Mean worker time ~494.7s/node; remaining 31 nodes estimated ~4.35h. `/dev/vdb` free 27,419,856,896B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC23:44:08, 7/37 verified. Node7 elapsed 496.3s; NPZ SHA256 `2F88A16957E60A6DD597438CE0BBE406425289C8FEE428D9B08903BEB33846E8`, result SHA256 `ECB81BC4DDCE7A559178A8A999F95CFDFD99093F19AED8775348F25EFB299CB3`, cumulative checkpoint SHA256 `8E5707256AE30554481E0EE10FC39512FE58424C24B0F4D168D1A4C397A9F2F7`. Node8 PID252195 had just started at UTC23:44:12; wrapper PID230349 alive. Seven-node mean worker time ~495.0s/node; remaining 30 nodes estimate ~4.21h. `/dev/vdb` free 27,342,827,520B. GPU was 0%/0MiB at the node8 initialization poll; recheck after startup.

- p3201 checkpoint UTC23:52:52, 8/37 verified. Node8 elapsed 496.7s; NPZ SHA256 `7B14AEB6AE4F23FCC26E527F12F25BBA521CD2AB87038C9F2F79335537C4B9CA`, result SHA256 `04AC40F23CF232A0A147CDF02965810C87A0EA6E9C016431A5C4206C62ACE009`, cumulative checkpoint SHA256 `5561AEC7248563E38D0E2DC119EBC38CD593D638C0F6569645832E556062088B`. Node9 PID255567 active at the next poll; wrapper PID230349 alive. Eight-node mean worker time ~495.2s/node; remaining 29 nodes estimate ~4.07h. `/dev/vdb` free 27,265,785,856B; RTX4090 100% / 2082MiB after node9 startup.

- p3201 checkpoint UTC00:01:36, 9/37 verified. Node9 elapsed 496.8s; NPZ SHA256 `8F688F3A77B49469B3634F09757B28374B381ADBFD7B81345C05420AF8D2C393`, result SHA256 `594B63BFBD4ED27D5FBB11338766BC456EEFC26A6661B8CC00029072E3B52CE1`, cumulative checkpoint SHA256 `BC813F3DCB7293C30347298BF202233A5182C00C805ED11F4843609E1BD903D6`. Node10 PID258769 active at UTC00:02:18, elapsed 42s; wrapper PID230349 alive. Nine-node mean worker time ~495.1s/node; remaining 28 nodes estimate ~3.93h. `/dev/vdb` free 27,188,752,384B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:10:21, 10/37 verified. Node10 elapsed 498.2s; NPZ SHA256 `0D3C458857E805A9C8F52EAA2C13BEA16DC1F8233E12879A00C781C03C249469`, result SHA256 `FFC71A71420C2BDD65EDA32545DB2571DF41E1DF4512F0D6678FC52FCE03F7CB`, cumulative checkpoint SHA256 `627B99E15FE995085F79BC27D770BFFACC00E2196A6F27AA30D71A6BF6157E98`. Node11 PID262111 active at UTC00:11:11, elapsed 50s; wrapper PID230349 alive. Ten-node mean worker time ~495.4s/node; remaining 26 nodes estimate ~3.67h. `/dev/vdb` free 27,111,702,528B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:19:07, 11/37 verified. Node11 elapsed 498.5s; NPZ SHA256 `67693B2B7BD805E514545D69CAAD684B919CFF7D26644FDDBA37A372A5F481BE`, result SHA256 `8F32B3244E33FA125DD41C60D6BF043DCDC69D91C7B9ED509851777C2022CCA2`, cumulative checkpoint SHA256 `FC19B9A44629BA77CD4D11A339DFF0CC15E64886DD2372A5D6B3DA74E0C4E80E`. Node12 PID265503 had just started; wrapper PID230349 alive. Eleven-node mean worker time ~495.7s/node; remaining 26 nodes estimate ~3.67h. `/dev/vdb` free 27,034,636,288B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:27:54, 12/37 verified. Node12 worker elapsed 499.6s; NPZ SHA256 `73ACFE96858213490A8A1D02A1F3DD3302020A23FEF3B01FA0739CE18D354D05`, result SHA256 `732B166A5EDBC59DBB8A5A3CBA09A9567EEF9EEC07385DFB9D7262EF4DC7615C`, cumulative checkpoint SHA256 `273DED1BE30C07D92ACEE153FAA00E25E1934A3311491EE42CE8CF3B8F18D080`. Node13 PID268850 active at UTC00:28:55, elapsed 61s; wrapper PID230349 alive. Twelve-node mean worker time ~496.1s/node; remaining 25 nodes estimate ~3.52h. `/dev/vdb` free 26,957,574,144B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:36:43, 13/37 verified. Node13 elapsed 501.2s; NPZ SHA256 `EA8A776F4C299E742C7357127CDBF6ED428B8C69B33BE524296F8F370694EE27`, result SHA256 `AAFEAD1C228610A53B7ABAC9543C41AC0EA03BDB6947A2257CD50DE2BA9CADF5`, cumulative checkpoint SHA256 `562CA1FBB0230242344E2F32E5E3AA3277357A4F7A8EBF740F66C51C4084071D`. Node14 PID272257 active immediately after node13; wrapper PID230349 alive. Thirteen-node mean worker time ~496.5s/node; remaining 24 nodes estimate ~3.37h. `/dev/vdb` free 26,880,495,616B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:45:31, 14/37 verified. Node14 worker elapsed 501.0s; NPZ SHA256 `082AF4B2FBEB6D8CF7B6710557E53DD0C6742E7F9240A4486074DADB2BECA10B`, result SHA256 `39007B0797F75E450B0BB9B3B44CFF451A0023F00CCF369FC2930CBB985A6EC2`, cumulative checkpoint SHA256 `68A053DD17E170EA7859BDFC9BE4AEC6BFB5B43B7E9DA1C85F620853DCE496DB`. Node15 PID275577 active at UTC00:46:20, elapsed 49s; wrapper PID230349 alive. Fourteen-node mean worker time ~496.8s/node; remaining 23 nodes estimate ~3.24h. `/dev/vdb` free 26,803,417,088B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC00:54:20, 15/37 verified. Node15 worker elapsed 500.9s; NPZ SHA256 `0E77DB126F5DDF3289FFCB98492AF27D3DDBB469D5E365C735E372D57D37B43A`, result SHA256 `2E2BC243D781A142421CFDC10B4827948E8699DA4AB23AF7EB4DE79942D1A121`, cumulative checkpoint SHA256 `F929F10C9015A309408EAAA33A1BC852812F992A4338BACF1397DA17E82C3C11`. Node16 PID278821 active at UTC00:55:17, elapsed 57s; wrapper PID230349 alive. Fifteen-node mean worker time ~497.0s/node; remaining 22 nodes estimate ~3.09h. `/dev/vdb` free 26,726,322,176B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:03:09, 16/37 verified. Node16 worker elapsed 501.6s; NPZ SHA256 `047FE5DC60B650DD36B3769635CF9F68CB0BAE0817839E670DCC879343834CC6`, result SHA256 `EAD861588C3401ECA1651C5A65D79ABD410D483C38F961839C509008CC6A3683`, cumulative checkpoint SHA256 `C308C9D0E2DBBCFB5F10F93FBF3BBBFC37B1FC7F1CC8B110C42E909FD2B4B8D7`. Node17 PID281749 active at UTC01:04:03, elapsed 54s; wrapper PID230349 alive. Sixteen-node mean worker time ~497.3s/node; remaining 21 nodes estimate ~2.96h. `/dev/vdb` free 26,649,239,552B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:11:58, 17/37 verified. Node17 worker elapsed 501.9s; NPZ SHA256 `8B0669D6C386027A7B64B71E1CCC85410928D2E5364A78433A352BCB238D40D9`, result SHA256 `76A5C46E3913BB16C0C0090E63A6CACD43AAD03060EF77D4C51DA39F18534AD5`, cumulative checkpoint SHA256 `8795FF2640106F4EF2C4BF32755D5D9F31414B2360731350A3FA2AB7B531A6F0`. Node18 PID284947 active at UTC01:13:08, elapsed 70s; wrapper PID230349 alive. Seventeen-node mean worker time ~497.6s/node; remaining 20 nodes estimate ~2.81h. `/dev/vdb` free 26,572,140,544B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:20:49, 18/37 verified. Node18 worker elapsed 502.9s; NPZ SHA256 `67D388BC2855C59D7CA6F310EFEC7E1B727264115131C0AFB41BBAEB7766C0FE`, result SHA256 `9159979A625AC657654190C3A0953E2A9205F814DAA68AA25EB785D832AD0EB9`, cumulative checkpoint SHA256 `B044F3EA8B6DAB5649F10B903C2BCF9C3364179BE74F90FD76FC437B83E21E8E`. Node19 PID288400 active at UTC01:21:33, elapsed 44s; wrapper PID230349 alive. Eighteen-node mean worker time ~497.9s/node; remaining 19 nodes estimate ~2.53h. `/dev/vdb` free 26,495,045,632B; RTX4090 100% / 2082MiB.

- p3201 checkpoint UTC01:29:39, 19/37 verified. Node19 worker elapsed 502.9s; NPZ SHA256 `698FF3D916520BCD7E0C4DA528CAFE23BDE0876F1921524013687F4136665E90`, result SHA256 `37C3CD22E25A5BF16A7518D0B475E6DB4AFDD025B80932366919BF271EC72E17`, cumulative checkpoint SHA256 `C948318C6B6AA3B7FC37A9E17AC5D28FAEFAB8E2B1117852810842691A7E4D5D`. Node20 PID291740 active at UTC01:30:44, elapsed 65s; wrapper PID230349 alive. Nineteen-node mean worker time ~498.1s/node; remaining 18 nodes estimate ~2.39h. `/dev/vdb` free 26,417,950,720B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:38:31: node20/37 verified, worker elapsed 504.0s. NPZ SHA256 `F580D927ADCC542F1F42C479EFF99A7FD54A7869469DC627A6B926CE629508DA`, result SHA256 `EB74D4BD573C8CDBDF4C4CB801F402DC1C66F2F0DDE6C98CD31B2E103796615A`, cumulative checkpoint SHA256 `AC2C8951E20CAC1CC9F07ED0C00FCAB25C1ACBC93D653889FF4B1E62473CF8AA`. Node21 PID295039 was active about 40s after node20 completion; wrapper PID230349 remained alive. Twenty-node mean worker time ~498.4s/node; 17 nodes remain, projected ~2.36h. /dev/vdb free 26,340,851,712B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:47:23: node21/37 verified, worker elapsed 504.1s. NPZ SHA256 `E325A31E5F2493DEE243DABC80DC734710205BB3C2CED60F5E75AD5B6E3E287A`, result SHA256 `FD7EFE1CE8AAB6C51C0AEFB55ADC54FEE622F7D22DE9FF6327E97B9B7BBBE394`, cumulative checkpoint SHA256 `73B6398A1172FC9880807D5CFB4BE6F267E96E3206C1ECE73B7305FADACF9F35`. Node22 PID298366 was active ~41s after node21 completion; wrapper PID230349 remained alive. Twenty-one-node mean worker time ~498.7s/node; 16 nodes remain, projected ~2.22h. /dev/vdb free 26,263,744,512B; RTX4090 100% / 2082MiB.

Checkpoint update UTC01:56:16: node22/37 verified, worker elapsed 505.2s. NPZ SHA256 `3457569435F20DC4692DD1099F864961E48E390195407829F943520983CACE2D`, result SHA256 `D2548883381CBD5742436FF6554851E9412868D04B29238096E022929FA3686C`, cumulative checkpoint SHA256 `1C51A46550A7E4BBD389783E1514A17E32D5D081C82D34AB993675487F2C0CA1`. Node23 PID301959 was active ~9s after node22 completion; wrapper PID230349 remained alive. Twenty-two-node mean worker time ~499.0s/node; 15 nodes remain, projected ~2.08h. /dev/vdb free 26,186,641,408B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:05:10: node23/37 verified, worker elapsed 506.4s. NPZ SHA256 `C21AC4619257A57288E02653A330E4732726F788A39A0421AC26D4331A72701A`, result SHA256 `56FA25D661BC575DCCC267F34BB47509E75538A5D1A8A0025DDE0CE9F187D972`, cumulative checkpoint SHA256 `5EF62A1F5C239202D5982D4BA44AD72787A8AA112511D7DAD2C50EC970C0547C`. Node24 PID305434 was active ~16s after node23 completion; wrapper PID230349 remained alive. Twenty-three-node mean worker time ~499.3s/node; 14 nodes remain, projected ~1.94h. /dev/vdb free 26,109,530,112B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:14:06: node24/37 verified, worker elapsed 507.6s. NPZ SHA256 `E56DCCE79BF62C3362CD6C65DF5930B7B106FF2324ACA2F28FDC2E0529611CB2`, result SHA256 `90C937445A40D9483FAB0B69C5287E3F30F0E5F758228ED19DD35ECE43152358`, cumulative checkpoint SHA256 `51349E8760ED2336374AF31F7F1663855526BAAD04E2E2A747BEBCF57B96BA92`. Node25 PID308469 was active ~15s after node24 completion; wrapper PID230349 remained alive. Twenty-four-node mean worker time ~499.7s/node; 13 nodes remain, projected ~1.80h. /dev/vdb free 26,032,422,912B; RTX4090 100% / 2082MiB.


## p3201 completion and full-band continuation plan (planned, not yet executed)

After the existing p3201 wrapper completes, first perform a read-only integrity and nested-ROI audit across the existing p401/p601/p801/p1001/p1201/p1601/p2001/p2401/p3201 same-anchor maps. Compare common-pixel overlap, power-ring/ROI edge energy, active-array outside loss, and the same fixed-extraction diagnostic; this remains a single f5/200nm/m110 diagnostic and cannot qualify the full band.

Next, continue the full-band response/calibration/holdout work using the existing 375-branch geometry audit and fixed-extraction schedule: 1,519 calibration responses and 794 holdouts. Prioritize the band edges and the five geometry minimum-margin candidates (f1 288nm m77-79; f2 373nm m59-61; f3 361nm m61-63; f4 455nm m49-50; f5 316nm m70-72), then cover all handoff-side rows and adaptively refine coverage minima, order transitions, and worst-resolution/rapid-change regions. Treat each fiber/order branch separately; freeze W_branch=max calibration W90_i, and use holdouts only after freezing W. Use the versioned branch-streaming GPU producer to retain one response map at a time, write compact profile/scalar summaries and hash-bound checkpoints, and avoid persisting full 2D maps for every response. Escalate ROI and sampling only for candidate worst points where closure/accuracy indicators require it. This work is not yet started; no full-band acceptance result is claimed.

Checkpoint update UTC02:23:03: node25/37 verified, worker elapsed 508.7s. NPZ SHA256 `3F20DA051BA93D0FA857BC743C9CE2488E8FD3D43CB5DEF776ED6F482C49D917`, result SHA256 `1C9EE0C3A11BA3A5AF949B055F63888751A4431D33943D736CDF9FDF81FDD261`, cumulative checkpoint SHA256 `3AD6495F4DB69EEEB037DA9157EF970FBD36F7C84536DC3C8C4C1AF2730EFCAC`. Node26 PID312333 was active ~51s after node25 completion; wrapper PID230349 remained alive. Twenty-five-node mean worker time ~500.1s/node; 12 nodes remain, projected ~1.67h. /dev/vdb free 25,955,311,616B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:31:59: node26/37 verified, worker elapsed 508.7s. NPZ SHA256 `04ECF5449152AC5DD42BC2AA33F82A4C8547887F5D039E18F209C04FC4A22C59`, result SHA256 `8465EA4D9A25EE16E7677D7DBE8220EEC0B0506295701CB165E79179013911DE`, cumulative checkpoint SHA256 `2E6EEE6D7F1C023FE18A7A90805A3509589463B44CAF27EE97E55425491DA2F5`. Node27 PID316239 was active ~20s after node26 completion; wrapper PID230349 remained alive. Twenty-six-node mean worker time ~500.4s/node; 11 nodes remain, projected ~1.53h. /dev/vdb free 25,878,200,320B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:40:57: node27/37 verified, worker elapsed 509.2s. NPZ SHA256 `B981F4E0A3ECD264C5D45380DBF2AE4910C69C6158F9795F02360A5A2BDFC681`, result SHA256 `E13397BEBB138498EECAA77FA32C850661FA96BF3183718329E364AF980C6317`, cumulative checkpoint SHA256 `230E866C7565CF00D52B6DD1653C1B96FF2F4BE1A344FFE3B1D0EE374DC0CE2D`. Node28 PID320197 was active ~31s after node27 completion; wrapper PID230349 remained alive. Twenty-seven-node mean worker time ~500.7s/node; 10 nodes remain, projected ~1.39h. /dev/vdb free 25,801,084,928B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:49:53: node28/37 verified, worker elapsed 507.8s. NPZ SHA256 `7AE03DF91EAF7E2A6EAB3E3F97E5CA1D2B8F6AC1657D89BCE96ED3ACF9D80418`, result SHA256 `7E158BCEAE567A2D76B1829ACB1E40044D8BC1AA1F6465FD733D02CDCEE6348D`, cumulative checkpoint SHA256 `A4A6673E51372280EE99AE0E01682837B86EFCFCCA5FA95B33B107F760B0048B`. Node29 PID324212 was active ~11s after node28 completion; wrapper PID230349 remained alive. Twenty-eight-node mean worker time ~501.0s/node; 9 nodes remain, projected ~1.25h. /dev/vdb free 25,723,977,728B; RTX4090 100% / 2082MiB.

Checkpoint update UTC02:58:49: node29/37 verified, worker elapsed 508.1s. NPZ SHA256 `3E3CDDDBB0DAE7D9EF320EC4CD850F601B208E9A9F7AD9D5398A7B483FEA3DB9`, result SHA256 `10B5D54BE27A4F17EA9A0B64ED1707047D55C841887776670BEEFF385BFC371D`, cumulative checkpoint SHA256 `23979C7668EFEB25A0F4EDF89CAF503CFA316A11D5D807A6EA937D44B45A9FDD`. Node30 PID328287 was active ~19s after node29 completion; wrapper PID230349 remained alive. Twenty-nine-node mean worker time ~501.2s/node; 8 nodes remain, projected ~1.11h. /dev/vdb free 25,646,858,240B; RTX4090 100% / 2082MiB.

Checkpoint update UTC03:07:46: node30/37 verified, worker elapsed 509.0s. NPZ SHA256 `4E5119FBC22CF0135984013DA501529F9F3A1029D9567D394C9CC6E5AFCF426B`, result SHA256 `6DF0937D8DD1797DE87ACE88369D9840360620AFF69081581AD55BFB3BC23A52`, cumulative checkpoint SHA256 `5DC48153769E5B7480C3DBEFE1DC6279484B04F03C84368675233823443242A0`. Node31 PID332203 was active ~15s after node30 completion; wrapper PID230349 remained alive. Thirty-node mean worker time ~501.5s/node; 7 nodes remain, projected ~0.98h. /dev/vdb free 25,569,742,848B; RTX4090 100% / 2082MiB.

Checkpoint update UTC03:16:44: node31/37 verified, worker elapsed 509.4s. NPZ SHA256 `0BDAB2BC515C8C0471F178A20884FA8A81EA99A4E2757DE7295FF6C73ABDD689`, result SHA256 `E604855D3FEF595B8A9DEE20A9A6F27513E985AE50E2372BD2A996AA584DEEC2`, cumulative checkpoint SHA256 `A6ECF9DA1CDAC71AF580DD01B2B37C0B674CB3911F2C098CE7E77AAA806E2A12`. Node32 PID336213 active at UTC03:17:37, elapsed ~53s; wrapper PID230349 remained alive. Thirty-one-node mean worker time ~501.8s/node; 6 nodes remain, projected ~50min. `/dev/vdb` available 25,492,627,456B of 53,687,091,200B (50GiB); prior RTX4090 active at 100% / 2082MiB. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:25:42: node32/37 verified, worker elapsed 509.5s. NPZ SHA256 `71656EE06EB65BA55D0BDB2E66C1424BA4EABCE687B755DCE22074870F17E020`, result SHA256 `AC404FB24CB525DB886994C5CC102299C69DB95089FB36C01B08C7DC9BADB09E`, cumulative checkpoint SHA256 `CCD97AEB49C78DCC0AE7309F890FA0BC8B078A50F053052C3738A469262A74A5`. Node33 PID340252 started; wrapper PID230349 active. Thirty-two-node mean worker time ~502.0s/node; 5 nodes remain, projected ~42min. `/dev/vdb` available 25,415,507,968B of 53,687,091,200B; GPU was in transition idle at observation (0%, 0MiB). This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:34:41: node33/37 verified, worker elapsed 510.4s. NPZ SHA256 `D45B3BBCD740A1A715B0917605F63ACD0535EFACC4A8EB8AE57315510D61A421`, result SHA256 `14176F245E6A0432EFAD34A999AA970E930331BFEFFCBAD8D418A5A5B5D710E0`, cumulative checkpoint SHA256 `FE739D3BCE5F9861145071B4F506BC18DBE5E8A53191612BB28E8945956F2C3D`. Node34 PID343851 started; wrapper PID230349 active. Thirty-three-node mean worker time ~502.3s/node; 4 nodes remain, projected ~33.5min. `/dev/vdb` available 25,338,392,576B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:43:39: node34/37 verified, worker elapsed 510.4s. NPZ SHA256 `C0F49D7D061D8BB296E44AB20BE4CC3EA9341A90BCCC5FA28C1D9F0B0401D192`, result SHA256 `677F5ABE28DF93651C336CA5AB59A94F691491D51FD261DA1F5C86B174D1C475`, cumulative checkpoint SHA256 `B3C8A2D5037EA755D100235077BF95FAAA1D4642194701FB1F80E09EAD1AC0F29`. Node35 PID346835 started; wrapper PID230349 active. Thirty-four-node mean worker time ~502.5s/node; 3 nodes remain, projected ~25min. `/dev/vdb` available 25,261,273,088B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC03:52:39: node35/37 verified, worker elapsed 511.6s. NPZ SHA256 `1EC2179FD641531D64D785488BC3FAE120511F2F85D5838D3608D291E0368880`, result SHA256 `8DAA6368382EDAABD1D7F3004D07634EEFE7AB5E6343E26CB7E88D03200C55D1`, cumulative checkpoint SHA256 `E76E53E173B8967CE142E61F47863D115EBA3397A79F2F6897C3D9BE3F6C2681`. Node36 PID350270 started; wrapper PID230349 active. Thirty-five-node mean worker time ~502.8s/node; 2 nodes remain, projected ~17min. `/dev/vdb` available 25,184,149,504B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC04:01:40: node36/37 verified, worker elapsed 512.0s. NPZ SHA256 `88DD917CE6D69F56B719156DF70DCE869552FE236147BDE65D304142628F08F8`, result SHA256 `E27DB01C403DD7C97DFEEF9F375BE285AF5CEA096A65A6EEC888B613B9624B82`, cumulative checkpoint SHA256 `FA81F98A549954FDDEF825A4926A8D7E1EFEAACB6CF07B2E4DA1C588E26CF84E`. Node37 PID353627 started; wrapper PID230349 active. Thirty-six-node mean worker time ~503.1s/node; one node remains, projected ~8.4min. `/dev/vdb` available 25,107,038,208B of 53,687,091,200B. This remains one-anchor ROI diagnostic, not full-band acceptance.

Checkpoint update UTC04:10:40: node37/37 completed, worker elapsed 512.1s. Node37 NPZ SHA256 `2881A7D8D3603D27DAB65887E1DAB5421E4CFFB49496E109C52650DC36076F07`, result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`, cumulative checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`. Log `COMPLETE_37_37`; GPU idle; disk `/dev/vdb` 53,687,091,200B total, 25,029,914,624B free. Run status is complete computation with integrity/nested-ROI audit pending; no full-band acceptance claim.


### p3201 completion and nested audit v8 — 2026-11-04 04:10 UTC
- p3201 f5/200nm/m110 completed 37/37; final result/checkpoint are hash-bound in the run manifest. Independent audit v8 matched all 37 node NPZ hashes, verified the complete p2401→p3201 parent link, and found zero differences in every adjacent common virtual/active crop across p401…p3201.
- p2401→p3201 outer ring contributes 43.7336% of the p3201 virtual ROI map; local W90 grows from 19.568 to 26.084mm. Same pilot fixed-aperture FWHM grows 0.742166→0.989301nm. p3201 edge perimeter fraction is 0.1249%, but virtual ROI still loses 72.7402% outside active detector. Result remains `PILOT_NOT_ACCEPTANCE`; no tail bound, no frozen branch W, and no full-band conclusion.
- Audit code, REPRO, result and manifest paths/hashes are indexed in `wiki/05_CodeNotes/Analysis_Code_Function_Index.md` and sourced in `wiki/sources.md`.
- Next: use available GPU only after confirming current remote host/GPU/disk and producer contract. The streaming producer has only a CPU p21 closure; full-patch CPU/GPU producer semantic closure remains a gate. Then run a full representative branch calibration pilot, freeze W only after all calibration rows, and proceed through all 1,519 calibration responses plus 794 holdouts and adaptive worst-point refinement. Full 200–600nm PASS/FAIL still not reached.


## 2026-11-04 — branch-stream production patch semantic closure
- **Stage:** complete one full-patch backend gate and one branch calibration row; full acceptance remains in progress.
- **Verified:** explicit remote input/code SHA sync; p201 node19 CPU/GPU closure; f5/m56/400nm 37-node GPU response; all 37 response hashes and response/checkpoint/profile/map bindings; independent reducer and CPU v2 reference comparison. Reproduction and artifacts are indexed in the code index and `sources.md`.
- **Key result:** node19 CPU/GPU map max relative difference `1.22e-16`; streamed full-core GPU map vs CPU v2 p201 common-pixel max-relative `1.654e-10`; W90 per response 1629.610µm, EE90 0.9, p201 perimeter fraction 0.01991, pilot FWHM 0.01171893nm. These values are not a frozen branch W or acceptance FWHM.
- **Binding paths:** `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_branch_stream_p201_fullpatch_cpu_gpu_closure_v1.md`; `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/branch_stream_p201_semantic_closure_v1/node19_artifacts/cpu_gpu_node19_closure.json`; `.../gpu_full37_artifacts/independent_audit.json`.
- **Remaining branch rows:** f5/m56 calibration schedule is 391.5, 391.75, 400, 406.25, 406.5nm (five rows); 400nm is completed. Holdouts 391.625 and 406.375nm must wait until all five calibration W90 values are audited and `W_branch=max_i W90_i` frozen.
- **Next:** run the four remaining calibration rows with the same 37-node/p201/NR64×Nphi128/GL3 operator and isolated response directories; aggregate a provisional branch W only after all five results pass hash/ROI checks; then evaluate both holdouts with that fixed W. Expand toward coverage-minimum and handoff branches, then ROI/pupil convergence. All-band task remains incomplete; p201 pilot is not acceptance.


### 2026-11-04 — GPU restart recovery and virtual-patch edge diagnostic
- **Goal unchanged:** independently validate 200–600 nm detector coverage and worst fixed-extraction FWHM with convergence/error bounds. Overall acceptance remains incomplete.
- **Remote recovery check (05:14 UTC):** host `cvm-para-ubuntu-20261020195904` at `ubuntu@36.103.199.179`; RTX4090, driver 525.105.17; `/dev/vdb` ext4 mounted at `/mnt/stack_simu_data`, 50 GiB total, 24 GiB free. No prior simulation process was active after restart; no runner was resubmitted from old state.
- **p3201 preserved and verified:** `same_anchor_fullcore_roi_closure_v12/f5_200nm_m110_nr64_np128_p3201_s3_gpu/` has 37 node NPZs and 37 checkpoint node-hash entries. Checkpoint SHA256 `CCEB92E273A8412D2D4D31DD57442D1419FE501103F1370FA2FD0D0CAC406653`; result SHA256 `544EAB068026E5CAD59E8118DFDCCBB7899177F458D4C56BC566BCE52F23C980`. This remains a single-anchor ROI diagnostic, not acceptance.
- **Virtual-patch producer prepared:** `branch_stream_virtual_patch_response_producer_v1.py`, SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`. Its `fit_node`, `propagate`, and `saggrad` ASTs match the legacy producer; it retains the complete requested global pixel grid, then splits active pixels (indices 0–8191) from off-detector virtual pixels. It records virtual/active shapes, global indices, active/off power, and per-node full/common-crop hashes. `py_compile` passed locally and remotely.
- **Current running stage:** legacy clipped common-crop CPU node19 for f5/m56/391.5 nm, NR64×Nphi128, requested patch401, GL3. Remote PID386259; output root `.../virtual_patch_f5m56_391p5_p401_v1/legacy_cpu_node19/`; log `.../logs/legacy_cpu_node19.log`. At last poll it was active at 02:22 elapsed, CPU≈102%, RSS≈115 MB; no checkpoint yet (producer prints after node completion), disk 50 GiB/24 GiB free. Do not restart; next run virtual CPU and GPU node19 only after this result is verified.
- **Bound artifacts:** run manifest SHA256 `471DF69B8FD7FF83061E4F38C9569A8C2EB4925B1F478C81DFCBE8C57023585D`; REPRO SHA256 `E31AF3AA6E586A5E825F1C8D8AFACFFCA16666377F31F42D3D9570F384B36D67`; node comparator SHA256 `6ED5186E15E4FEEF97F36B46156F8D99EBED7CCFDE699B2B7A6D24A1D5A3D4CD`. The virtual-patch runs and stage artifacts use new paths; historical outputs are retained.
- **Next:** verify the legacy node19 checkpoint; run virtual CPU then GPU with identical inputs; compare the common active crop and node digest against legacy, and compare full virtual maps CPU↔GPU. Require active+off-detector power to close to virtual total. Only if these gates pass, launch the 37-node f5/m56/391.5 pilot, then ROI growth and adjacent handoff/order diagnostics. No holdout or full-band acceptance yet.

### 2026-11-04 — virtual patch closure and full37 in progress
- **Current phase:** implementation semantic gate passed at node19; production-size virtual full37 GPU response is now running. Scientific acceptance remains incomplete.
- **Three-way node19 evidence:** comparison JSON SHA256 `AE7D179C12F4D38FF5B741411F5B5C55A8C6C4E622572A12D7885998A4CD2659`; legacy active crop vs virtual CPU crop has exact pixel equality and node digest match. CPU/GPU virtual map normalized max error `5.165e-16`, RMS `6.332e-17`; active/off-detector partition sums exactly to virtual total. Active power 29.5111%, off-detector 70.4889%.
- **Compact local artifacts:** `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/node19_artifacts/`; each of legacy CPU, virtual CPU and virtual GPU has checkpoint and accumulator copies. SHA values are listed in `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p401_v3.md`.
- **Current remote run:** wrapper PID401043, Python PID401045; f5/m56/391.5nm, NR64×Nphi128, p401, GL3, GPU, 37 nodes. Fresh output `.../virtual_patch_f5m56_391p5_p401_v1/full37_gpu/`; log `.../logs/full37_gpu.log`. Initial checkpoint reached 3/37; checkpoint SHA256 `D5B5B8BB6F504961B10AB631ED655CFBC644A26B08CEEC093BDA02E353356F29`. Host RTX4090, 50GiB data disk, ~24GiB free.
- **Code/evidence binding:** producer SHA256 `A45F036FBD8F461E8F3E0C0FAB9C1B08407BED8A8869DF28426F24A50AF7D83A`; comparator v2 `D98F112F8FD8EAC123F06D883EB38C7A5939EA2EC9C3B477BE0A5A3F805C9627`; closure manifest current SHA256 `D2EE6FB9082677F6612D224DB3D6AA45835569331757184CF7AC292A914351E1`; REPRO v3 SHA to be recorded after final write.
- **Limits/next:** single branch/row pilot; no frozen branch W, no holdout, no full-band acceptance. After full37, audit all nodes and ROI/off-array loss, grow ROI if not closed, then cover high-FWHM/handoff/edge candidates and proceed across calibration branches.

Manifest hash after full37 launch: `BDDBF2878F45D1C14ACD3CEA6F30530DC86F6F613C12102434E91BCB7AB7B518`; it supersedes the immediately prior D2EE... checkpoint while preserving that historical file state. REPRO v3 SHA256 `3E442B63B203ED96F0292B68F763E880E1B94EEB805429A4CD060B8BA1C1C880`.

Full37 progress update (UTC 05:40): wrapper PID401043 and runner PID401045 remain active; checkpoint 10/37 SHA256 `81EC6E6A6BFDE1C7E18CBA7633EDDF47C2C3EA5E4B3E1D5E4FEDDFC7C5B89031DA`. Node10 map SHA `5DCC738FFE692680CE4815062F593A2653F93F281A17BFD915650F0D108F0A47`, accumulator SHA `AEB5490C07494664680B1C2E39A5CB8DAAF1F83B625E35A1EA0CD73F8BF17D24`; elapsed 195.4s, GPU 100%/964MiB, disk 50GiB total/24GiB free. Initial measured ETA about 9 minutes. Current manifest SHA256 `BAA30568F252980E8529FA4457F2BE61E46FB7406FFDF48F0B99B60F0F924857`; REPRO v3 updated with this progress.

Full37 progress update (UTC 05:43): same wrapper/runner PIDs 401043/401045 active; 16/37 nodes complete. Node16 map SHA256 `F750555A0C4A9DC4E63F5821C3D0CDAFEA1D90D401BDF8543B749D6295DA7598`, accumulator SHA256 `C1A5345A2C2068C62D0E5614A8065EBC87621E2CEF6CA3E8F6942A78D5D3F61E`; checkpoint SHA256 `35B050FF0952CF11BFBAC94E8E26699EC09AACBFC59319110AFA5F4D37100BBA`. Elapsed 312.1s; GPU 100%/964MiB, data disk remains 50GiB total/24GiB free; estimated 7 minutes remain.

Full37 progress update (UTC 05:45): PIDs 401043/401045 active; checkpoint 22/37 SHA256 `B6D0B7A21D620C09D2416FB308D2C5C8D1E5D314BDCA564CB5A9A06D60D837B6`. Node22 map SHA256 `703921773FAC6E304AAA2B8949447ED3B32F5AA3B9D30E5F21A6E0238C57B89A`, accumulator SHA256 `B3347CE7AC6516450614019B6D2015F4E8DA33771A83BB68805866541F4EFF5F`; elapsed 428.7s. GPU 100%/964MiB, 50GiB disk with 24GiB free, estimated 5 minutes remain.

Full37 progress update (UTC 05:49): wrapper/runner PIDs 401043/401045 active, checkpoint 27/37 SHA256 `B8276E6944D5885B670C849C83FAE341A5C31ACAF6FCEB1CFEF2A5347B6D0ADC`. Node27 map SHA256 `6F209A51A838B41139AA46C79E571B6BE8AAA620775FBDD89042611A414EBDA1`, accumulator SHA256 `698CB0AD5FCF49B97E95ACAD040B6B408B11BE0BF1884C4A7F59232D73B2E32D`; elapsed 525.9s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 3 minutes remain.

Full37 progress update (UTC 05:51): wrapper/runner PIDs 401043/401045 active; checkpoint 32/37 SHA256 `C6417A98795CB68EEEF0211722B41A46277A2647187716CE4BDD38B781D56E03`. Node32 map SHA256 `227A02FC02F614FFCF50ECBF42DF88678BDF4DF19E41FB487394A50D64640DD7`, accumulator SHA256 `7A69B28F9246FA063B19351E5732BB4BAA6FD4AC05F3F5C6300511860E5323CB`; elapsed 623.0s. GPU 100%/964MiB, disk 50GiB/24GiB free; estimated 2 minutes remain.

### 2026-11-04 — p401 virtual full37 complete; p601 nested run active
- p401 full37 completed 37/37 and local artifact audit passed. Local bundle: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/`. Response SHA `E333A179F1AF83F32F216D804BFA60824A0661BF678898CF71926B746145363B`; checkpoint SHA `6F47FB5DCB6F5798FE75CE960F28ECE63D66EB8D39FE3FD30266E1DCB8C70CE8`; profile SHA `FB548E36319A48A2EC6DE1AB94EDA72F0BB73F0ACA24951EDED269176589DB7D`; virtual map SHA `44CCA587FD79CAFEF45A5589799FCEDE1C6357663EE873741A81567AF1062C09`; node-hash-set `8956C455814A41532F1554C66BF0D3C0DC82AC8E3B0C2303141E86E650AFE00C`.
- Independent audit `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p401_v1/full37_gpu_artifacts/integrity_audit_v1.json`, SHA `554050DC4C5DE39605CD4D54AA566A296D113E85C5FD78C73BC48A626FC3E896`, verified 37/37 node IDs, response/profile/map bindings, node hash-set and active/off energy recomputation. Active fraction 0.294854, off-array 0.705146, power closure residual 0; W90 3239.47µm, ROI perimeter fraction 0.009974.
- This remains one calibration row. `fixed_width_um` is not frozen; emitted active FWHM 0.154933nm is not a scientific resolution value: 119 active x columns span 1071µm, while profile FWHM is 1071.767µm and captured fraction 0.26535. Prior p201 remapped width 0.02390394nm was 169.462µm within 19 active columns (171µm). Both are detector/window-limited edge profiles. Virtual profile FWHM is 3.615mm with dispersion-map extrapolation flag.
- Started nested p601 same model/context: PIDs 407447/407449, output `.../virtual_patch_f5m56_391p5_p601_v1/full37_gpu/`, log `.../virtual_patch_f5m56_391p5_p601_v1/logs/full37_gpu.log`; checkpoint 4/37 SHA `10267D9488433ACCF80B98DBC64B6FAEAD81457E7A6231D3EEDA63B473376766`, node4 SHA `2D98C55A40C5E091223A828DA50F5EDC8D16A214703EE02A50F75CBD93BE007D`, accumulator SHA `72939CE5C0549E1CE7508F4F73A24CB629890CF9755A39C5C4277CDDC90BFC74`. GPU 100%/950MiB, 50GiB disk/~24GiB free; current expected remaining ~23min.
- p601 manifest `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/virtual_patch_f5m56_391p5_p601_full37_manifest_v1.json`, SHA `096B200EBBD68D200193EA1D7E8E5DAF29C37CDAB3B16CF70DD526F2A629F480`; REPRO `work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7/v57_gpu_migration_v1/REPRODUCTION_virtual_patch_f5m56_391p5_p601_v1.md`, SHA `DEDEE9D4CD4FA1705B8E3280FB9BBFAB7BB1EA47C87B23246487FC3872CE756D`.
- Official schedule: `work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7/v57_fixed_extraction_calibration_plan_v1/manifest.json` SHA `4B152241907DF6B0AA8E629855C3446632733738A4F76C2199223D5C239EEF78`; it lists 391.5 as f5/m56 handoff-left calibration, 391.75 right calibration, 391.625 holdout. Candidate schedule SHA `C2AC8D7A91204F66690E14E74CAEEF4EAB5F9DDE918F09D6812ECA460E797238` says 391.5 m56 is outside active array (edge margin -0.707975mm), 391.75 inside, and `orders_changing=[56]`. No m57/m58 substitute is assigned by this schedule.

P601 checkpoint update UTC 05:58: wrapper/runner PIDs 407447/407449 active; 7/37 nodes complete; checkpoint SHA256 `1FDF22962CA7D08FE6EA3E1E8C5A74A317FA8D8917419E020493D6BD38CC0D85`; node7 map SHA256 `1FDD4643F1127F614BC3F1685FB7DA3C7CF05961B7D84E05BF344508CE50F517`; accumulator SHA256 `A753ABCDEA554AF22BB9F290CDF1B66A1AAA68AB626A548224E256630B39AE2F`; elapsed 289.5s. GPU 100%/1088MiB, 50GiB disk/~24GiB free; estimated ~21 minutes remain.

P601 checkpoint update UTC 06:19: same PIDs 407447/407449 active; 9/37 nodes complete; checkpoint SHA256 `BB2C51075E8DBE8967C4188CA76869619DEF31A545ED61420DB120784066FC62`; node9 map SHA256 `8D7822FB448EC43A8F73AB6CB56C230AFD961C079515315E2398998571D5461D`; accumulator SHA256 `E511433AE4DEFC875B29FB146F92F7C3918211F338FACC8B03C4C7EBF4D482EE`; elapsed 371.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; current estimated remaining ~19 minutes.

P601 checkpoint update UTC 06:22: PIDs 407447/407449 active; 12/37 nodes complete. Checkpoint SHA256 `91B0A439DE6AABC0079746175DB89B6CDF1FCE699BFB9C5BD944B688F2994BFB`; node12 map SHA256 `79A7FA1BB1A40E901A49A44FF7EB370111AB0F014E8693E11959E76DE73A726E`; accumulator SHA256 `9FDFD6FBE719B2EA7EF7C38322CB8B57BAD12CACD2EF523A08EE3EC700D8EEB8`; elapsed 495.4s. GPU 100%/1088MiB; data disk 50GiB/24GiB free; ETA about 17min.

P601 checkpoint update UTC 06:25: same PIDs 407447/407449 active; 15/37 complete. Checkpoint SHA256 `2252E441924B0C59BF0A78F1942D8FA2F4786699CFB1AB1FB94597F0C9137985`; node15 map SHA256 `5167B9173C0149D0AC1506468097809A38068DD7A105F5190A8BD87724F019CE`; accumulator SHA256 `DF31978B70AED5488AFAD3109D8FDE5CD0496A51AE3A0442D36B4365B96AC800`; elapsed 618.9s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~15min.

P601 checkpoint update UTC 06:28: same PIDs 407447/407449 active; checkpoint 18/37 SHA256 `C2A4C6E3C69A14C068E0A85FE9BE31E84C9DDA102A247132CBBAF60634C2E7EC`; node18 map SHA256 `7AA7E58BFC6BDA078D635D06BB1069E6CDF5F08BCB9B9EACB6FB6AC324C31DDD`; accumulator SHA256 `F839BA54B6333AF2ED803A4B57B6CB130DE385E7FBDD46D80DDCDB7A37395BCF`; elapsed 742.5s. CPU ~103%, GPU showed 0% at this instant with 1088MiB retained; disk 50GiB/~24GiB free. Keep observing same PID; ETA ~13min.

P601 checkpoint update UTC 06:33: same PIDs 407447/407449 active; 22/37 complete. Checkpoint SHA256 `7E77D993D089693F308D015DE9724E14E0377AD4DD2A12D8D48A6604942593DD`; node22 map SHA256 `6FD983D134263DD40349670A3664C98E7C311AA63BE01EE43E199E16D6B66226`; accumulator SHA256 `B6F64FF00482831F0D0A3D43D9040DC880CA5673B4EAF1B9226058031B1DFBB6`; elapsed 907.3s. GPU 88%/1088MiB, disk 50GiB/~24GiB free; ETA ~11min.

P601 checkpoint update UTC 06:36: PIDs 407447/407449 active; 25/37 complete. Checkpoint SHA256 `2D283909906E9FC91DF16F462892D4E583EFE62FED748B9FA1A98D814D31907A`; node25 map SHA256 `9216F7A977A9FE3DAE953B1FD0287D0037417BAA4BFBCBA25F70B0A7AB1493BB`; accumulator SHA256 `01B11BA40432DE6F30D27430A90217508FD904EAC1544460C1E8133ED335D430`; elapsed 1031.0s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~8min.

P601 checkpoint update UTC 06:40: PIDs 407447/407449 active; 27/37 complete. Checkpoint SHA256 `7D2C3BD68D8A3E45323964D51602A5CE34BD2FCE0DCC177BF4FF2727D3EFEBB0`; node27 map SHA256 `D58F6068616BB2478AFAC65328AADC5D47B86579CD2370266F6B0F82DA6F1D4E`; accumulator SHA256 `C9B65EDDD52703AC3CC7398B252CF09BC5C8C6FA46BBD40E116F501B97B8D9E6`; elapsed 1113.4s. GPU 100%/1088MiB, disk 50GiB/~24GiB free; ETA ~7min.
