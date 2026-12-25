# 验证 B C24 交互网页复现说明

## 交付与运行

复制整个 verification_b_c24_interactive.html，从 <!DOCTYPE html> 到 </html>，粘贴进 Google Sites 的「嵌入代码」框。网页也可在本地直接打开。HTML 内嵌模型和运行代码。浏览器要能访问模板的 Tailwind CDN、Three.js r128 和 OrbitControls r128，三维视图需要 WebGL。

在仓库根目录执行：

    python -B work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/build_interactive.py
    python -B work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/verify_browser.py
    python -B work/02_analysis_code/verification_b_c24_interactive_web_20261216_v1/build_interactive.py --seal

实测环境为 Windows、Python 3.12.4、NumPy 1.26.4、SciPy 1.13.1、websocket-client 1.8.0、Node.js 24.9.0 与 Chromium 158.0.8127.108。浏览器测试脚本启动临时 Chrome 配置和本机回环服务器。可用 --chrome 指定浏览器绝对路径。生成与测试均为确定性运算，无随机采样或随机种子。生成器从同目录 interface.html.in 生成 HTML。结果目录 work/04_results_and_datasets/verification_b_c24_interactive_web_20261216_v1/ 保存生成前后的输入 SHA-256 与交付文件 SHA-256。清单涵盖代码目录的交付文件与输入哈希记录，wiki 共用索引和清单文件本身不纳入交付哈希。

## 冻结来源与坐标

- 主输入为 work/04_results_and_datasets/sparse_wavelength_twoarm_optiland_20261215_v5/supp_mechanical.json 中唯一满足 cube=1、M=24 的完整对象。嵌入冻结对象含全部 17 个中心、20 组机械支撑点、1,248 条净空检查、10 条 TO-18 管间记录、束半径、路径和高度字段。逐字段核对包括浮点值、符号位、序列顺序和数据类型。
- 元件光轴、法向、口径、位置和接收映射按同一 _v5 的 geometry.json，以及 work/02_analysis_code/sparse_wavelength_twoarm_optiland_20261215_v5/{supp_mech,fold,supp_optics}.py 中的姿态和实体定义重建，并检查重建包络包住全部冻结支撑点。光学口径、机械外径、束包络半径与探测器有效圆分别使用相应定义。全局坐标为右手毫米坐标。
- 冻结接收来自 candidate.csv。600 nm P95 衍射来自 supp_p95.json 和 supp_diff.csv 的 1024 网格，收紧 MC45、宽松 MC73。400 nm ROI 0 通量倍率来自正式 final_flux_1.csv 的 ratio_sample 和 NA 0.0125，依次显示介质膜、金属膜。报告为 wiki/04_Experiments/Sparse_Wavelength_TwoArm_Optiland_Opt250_20261215_v5.md。
- 最紧实体距离的线段端点为 $(-78.99,0,-53)$ mm 和 $(-78.01,0,-53)$ mm。端点分别落在 PZT 扫掠包络的 $+X$ 端面和参考镜座的 $-X$ 端面。PZT 实体尺寸为 $40\times40\times30$ mm，沿 $X$ 的扫掠包络长度为 30.02 mm。图中用折线引出 0.98000 mm 标签。该间隙未包含实物传力结构。
- 掩膜 ROI 项序为中心、负 X、正 X、负 Y、正 Y。掩膜中心距为 0.25 mm，直径为 0.20 mm。用已封存的中继映射和 24× 得到 TO-18 冻结中心距 6.000 mm，5.400 mm 外径对应 0.600 mm 净空。探测器有效直径为冻结模型使用的 5.000 mm。三维光束是冻结节点和包络半径的可视化，入射与回程箭头共线。

## 实时演示公式

局部腔长用真实样品 ROI 的中心 $(x_c,y_c)$ 计算，坐标单位为 mm，腔长和参考臂轴向偏置单位为 µm。

$$
L_c[\mathrm{nm}]=1000 L_0+10^6(x_c\tan\beta_x+y_c\tan\beta_y),
\qquad
s_m=\frac{m\lambda}{8},
\qquad
\mathrm{OPD}_{m}=\frac{m\lambda}{4}.
$$

Canvas B 的冻结复系数 $a_j(\lambda)$ 取自五 ROI 拟合的标称 HSQ、PSS、SOC、TiO₂ 膜厚，按验证 B _v2 ComplexCavityModel8P 的 13 路 TMM 系数预计算。薄膜参数来自 work/04_results_and_datasets/michelson_5roi_tilt001_20261129_v1/joint_inverse_de_03/fit.json 的 finite_scan_8x/full/parameters。载频、名义材料与 ROI 文件列在输入哈希记录。选择波长、调整腔长与倾角时，浏览器依次计算每一条路径的相位、圆形 ROI 平均和线宽相干因子。参考臂偏置按 _v2 约定从差分光程中扣减。以下式中的 $L_c$、$\Delta Z_{\mathrm{arm}}$、$\lambda$ 和线宽 $\Delta\lambda$ 均换算为 nm。

$$
D_{c,j}=2jL_c\cos\theta_{\mathrm{cav}}-2\Delta Z_{\mathrm{arm}},
\qquad
u_j = \frac{4\pi j\cos\theta_{\mathrm{cav}}}{\lambda}\,
10^6 R_{\mathrm{ROI}}\,\sqrt{\tan^2\beta_x+\tan^2\beta_y}.
$$

$$
r_c=\sum_{j=0}^{12}a_j\frac{2J_1(u_j)}{u_j}
\exp\!\left[-\frac{\pi^2}{4\ln 2}\left(\frac{\Delta\lambda D_{c,j}}{\lambda^2}\right)^2\right]
\exp\!\left(\frac{2\pi i D_{c,j}}{\lambda}\right).
$$

其中 $R_{\mathrm{ROI}}=0.100\ \mathrm{mm}$，$\Delta\lambda=0.05\ \mathrm{nm}$。当 $u_j=0$ 时圆盘因子取 1。浏览器采用 64 区间 Simpson 求积。读出采用单位参考振幅，归一化强度与复解调为

$$
I_m=\frac{1+\lvert r_c\rvert^2}{2}
 +\operatorname{Re}\!\left(r_c e^{-im\pi/2}\right),
\qquad
\hat r_c=\frac{I_0-I_2}{2}+i\frac{I_1-I_3}{2}.
$$

Canvas A 按实际管间坐标与有效圆比例绘图。光斑采用均匀圆近似，等效半径为几何像半径与艾里第一零点半径的平方和开根。样品臂的横向偏移采用小角度演示关系 $2f_{\mathrm{OAP5}}M(\tan\beta_x,\tan\beta_y)$。收紧和宽松工况的移位量级取冻结 600 nm P95 的物方最大质心偏移乘倍率，方向及各通道差异为演示设定。每路实时百分比是两个等效光斑分别与本路有效圆的面积重叠比例的平均值。PZT 步进及复振幅改变演示亮度。Canvas A 未重算衍射或真实照度分布。

三维名义晶圆基准面位于 $Z=0$。网页用小圆片表示晶圆和 ROI，圆片外缘为显示设置。微动开关启用时，样品坡度放大 300 倍，参考臂轴向走量放大 1000 倍，腔高放大 38 倍，薄膜厚度放大 6500 倍。冻结射线段及固定实体保持在标称坐标。

## 实际验收与适用范围

- **L1 已通过。** HTML 生成、JavaScript 语法、禁用 API、完整 C24 几何关系、四类净空、掩膜接收及两类固定性能数字均通过程序检查。输入前后 177 项 SHA-256 相同，165 项同时与 _v5 已发布文件哈希逐项匹配。
- **浏览器已实测。** Orca 打开生成文件并查看全局与双臂相移画面。独立 Chromium 实测直接文件的 1440×900、1024×780、390×844 CSS 像素视口，以及 iframe sandbox="allow-scripts"、self.origin="null" 的 1280×800、768×850、375×812 视口。检查两张 Canvas、各预设和自动计时、五视角、OrbitControls 拖动旋转、标签及包络切换、滑块和波长按钮、Canvas 高 DPI 重绘，以及固定遥测。控制台和页面异常计数为零。Tailwind CDN 生产建议与 SwiftShader 读回性能消息属于 warning。
- **演示公式做了数值一致性核验。** 使用 SciPy Bessel 函数独立复核 289 nm、大倾角与参考偏置边界时的五路腔长和复振幅，绝对误差均在 $10^{-8}$ 的验收阈值内。正式 L2 工程验收以 Optiland 0.6.1 与 Python 冻结模型为准。
- **实际 Google Sites 尚未验证。** 本次交付为本地文件，未在 Google Sites 发布。实际平台的 CDN 可达性、嵌入框容量及 Google Sites 页面策略须以实际嵌入为准。

