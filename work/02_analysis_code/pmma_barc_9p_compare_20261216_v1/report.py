"""Produce the Chinese report from complete, sealed numerical results."""
from physics import *
import csv

REPORT_REL=Path('wiki/04_Experiments/PMMA_BARC_9Param_Comparison_20261216_v1.md')
REPORT=Path(os.environ.get('BARC_REPORT',CODE.parents[2]/REPORT_REL)).resolve()
CODE_REL=Path('work/02_analysis_code')/NAME
OUT_REL=Path('work/04_results_and_datasets')/NAME


def count(group,metric,interval=False):
    x=group['counts'][metric]
    result=f"{x['k']}/{x['n']}"
    if interval:
        result+=f" [{100*x['wilson95'][0]:.1f}%, {100*x['wilson95'][1]:.1f}%]"
    return result


def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |',
                      *['| '+' | '.join(str(v) for v in row)+' |' for row in rows]])


def csv_dict(name):
    with (OUT/name).open(encoding='utf-8-sig') as handle:
        return list(csv.DictReader(handle))


def sig(x):
    return f'{x:.4g}'


def main():
    design=read(OUT/'m1_design.json')
    metrics=design['metrics']
    selected=design['selected']
    k10,k15=selected['10'],selected['15']
    rows=read(OUT/'all_scored_cases.json')
    groups=read(OUT/'group_summary.json')
    optical=csv_dict('m1_optical.csv')
    ds=csv_dict('m1_derivative_check.csv')
    deriv=max(float(r['relative']) for r in ds if r['stack']=='five')
    m2=[r for r in rows if r['stage']=='M2']
    uv=[r for r in optical if float(r['wavelength_nm'])<=400.]
    vis=[r for r in optical if float(r['wavelength_nm'])>400.]
    a01={g['stack']:g for g in groups if g['stage']=='M4' and g['condition']=='A01'}
    full10={g['stack']:g for g in groups if g['stage']=='M3' and g['K']==10 and
            g['condition']=='C3_floor001_closedPZT'}
    prior10={g['stack']:g for g in groups if g['stage']=='M3' and g['K']==10 and g['condition']=='C4_prior_closedPZT'}
    frozen=read(OUT/'frozen_input_hashes.json')
    intro=f"""# PMMA + BARC 五层膜九参数对比验证

## 核心结论速览

- M1 完成两种膜系的 12 套 D-opt/E-opt 波长设计。五膜 {k10} 与 {k15} 均为秩 9，缩放条件数分别为 {metrics['five'][k10]['kappa_scaled']:.1f} 与 {metrics['five'][k15]['kappa_scaled']:.1f}。四膜 E10 波长移植到五膜时，条件数增至 {metrics['five']['from_four_E10']['kappa_scaled']:.1f}。
- M2 宽窗零噪声闭合通过 {sum(r['closure_pass'] for r in m2)}/{len(m2)} 例。积分拟合的加权残差 RMS 最大为 {max(r['rmse'] for r in m2):.3g}。跨例五个 ROI 的腔长误差上限为 {max(r['geometry_roi_max_nm'] for r in m2):.3g} nm。
- M3 名义 K10 全扰动下，A01 无膜先验时，五膜和四膜的联合膜厚误差严格小于 1 nm 分别为 {count(full10['five'],'pass_films_1nm',True)} 与 {count(full10['four'],'pass_films_1nm',True)}。
- M3 加入 0.5 nm 工艺先验后，K10 五膜和四膜联合膜厚误差严格小于 1 nm 分别为 {count(prior10['five'],'pass_films_1nm')} 与 {count(prior10['four'],'pass_films_1nm')}。两种膜系的五 ROI 最大腔长误差小于 1 nm 分别为 {count(prior10['five'],'pass_geometry_roi_1nm')} 与 {count(prior10['four'],'pass_geometry_roi_1nm')}。
- M4 冻结盲评 A01 中，五膜和四膜的联合膜厚误差严格小于 1 nm 分别为 {count(a01['five'],'pass_films_1nm',True)} 与 {count(a01['four'],'pass_films_1nm',True)}。两种膜系均无跳纹。五膜有 {count(a01['five'],'film_boundary_hit')} 触边。
"""
    terms=r"""## 术语与单位

| 符号 | 定义 |
|---|---|
| $L_0,\beta_x,\beta_y$ | 中心空气腔长和样品双轴倾角。内部单位依次为 µm、度、度。 |
| $d_i,\Delta Z_{\mathrm{arm}}$ | 膜层 $i$ 的厚度和参考臂偏移。内部单位为 nm 和 µm。 |
| TMM、RF、ROI | 传输矩阵法、参考窗、采样区域。 |
| D-opt、E-opt、CRLB | D-opt 最大化容差归一 Fisher 矩阵的对数行列式，E-opt 最大化最小特征值，CRLB 为局部 1σ 下界。 |
| A00、A01、A11 | A00 为统计加权、无膜先验。A01 另加 0.01 复反射系数模型底噪。A11 在 A01 基础上加入逐层 0.5 nm 高斯膜厚先验。 |

参数依次为 $L_0,\beta_x,\beta_y,d_{\mathrm{PMMA}},d_{\mathrm{BARC}},d_{\mathrm{PSS}},d_{\mathrm{SOC}},d_{\mathrm{TiO_2}},\Delta Z_{\mathrm{arm}}$。四膜对照移除 BARC 层和对应参数。

## 光学模型与扰动支路

名义层序为 3 mm C79–80 平行 RF 窗、100 µm 空气、PMMA 30 nm、BARC 50 nm、PSS 10 nm、SOC 40 nm、TiO₂ 40 nm、Cu 半无限基底。冻结 RF 上表面为 0° 平行平板模型，AR 功率反射率为 0.5%。空气腔与样品使用冻结波长相关横向载波、13 条相干反射路径和圆形 ROI 平均。ROI 半径 100 µm，外圈中心位于各轴 ±250 µm。

PMMA 采用 $n^2=1+1.1819\lambda_\mu^2/(\lambda_\mu^2-0.011313)$，$k=0$。公开拟合区间为 0.4368–1.052 µm。本仿真向紫外外推，并将公式及零吸收假定连续延拓到 250 nm 中心线形的短波尾部。 [Sultanova 等 2009 原论文索引](https://przyrbwn.icm.edu.pl/APP/ABSTR/116/a116-4-42.html) [公开系数与区间](https://refractiveindex.info/?book=poly_methyl_methacrylate&page=Sultanova&shelf=organic)

BARC 采用 $\epsilon(E)=\epsilon_\infty+\sum_{j=1}^5 f_j/(E_j^2-E^2-i\gamma_j E)$，$E=1239.841984/\lambda_{\mathrm{nm}}$ eV，$\tilde n=n+ik=\sqrt{\epsilon}$，$\epsilon_\infty=1.7372017$。正振子强度和正阻尼使模型在正频率吸收，符合冻结 TMM 的 $\exp(-i\omega t)$ 和前向 $\exp(+ik_z z)$ 约定。
"""
    spectra="下列 BARC 曲线为按指定范围构造的典型仿真模型。"
    spectra+=f"250–400 nm 的 $n$ 范围为 {min(float(r['BARC_n']) for r in uv):.4f}–{max(float(r['BARC_n']) for r in uv):.4f}，"
    spectra+=f"$k$ 范围为 {min(float(r['BARC_k']) for r in uv):.4f}–{max(float(r['BARC_k']) for r in uv):.4f}。"
    spectra+="少数波长的实部略超 1.65–1.75，400 nm 附近为强吸收到可见弱吸收的过渡肩部。"
    spectra+="EPO §0051 给出按曝光波长区分的吸收设计区间。美国专利给出具体配方在 248 nm 椭偏测得 $n=1.60$、$k=0.34$ 的实例。"
    spectra+=" [EP2718379B1 §0051](https://patentimages.storage.googleapis.com/38/97/90/fee1d2edc2fd0f/EP2718379B1.pdf#page=11)"
    spectra+=" [US8697336B2 椭偏实例](https://patents.google.com/patent/US8697336B2/en)"
    constants=table(['振子','$f_j$ (eV²)','$E_j$ (eV)','$\\gamma_j$ (eV)'],
                    [(i,*[f'{v:.7f}' for v in row]) for i,row in enumerate(BARC_OSC,1)])
    spots=table(['波长 (nm)','PMMA $n$','PMMA $k$','BARC $n$','BARC $k$','单程功率保留','双程功率保留'],
                [(int(float(r['wavelength_nm'])),*[f"{float(r[k]):.4f}" for k in
                  ('PMMA_n','PMMA_k','BARC_n','BARC_k')],*[f"{float(r[k]):.2%}" for k in
                  ('single_pass_power','double_pass_power')]) for r in optical
                 if int(float(r['wavelength_nm'])) in {250,266,280,300,325,350,375,400,425,450,500,550,600}])
    hardware=r"""冻结光学常数为 PSS $1.50+0.05i$、SOC $1.55+0.005/\lambda_\mu^2$、TiO₂ $2.4+0.02/\lambda_\mu^2$、Cu $1.1+2.5i$。

全扰动物理观测采用 0.05 nm FWHM 高斯线形积分和四步 PZT GLS。扰动含 B1b 材料消光系数误差、E2 参考臂光谱损失、B3 共空气误差、D1 ROI 坐标误差、B2a/B2b 漂移及振动、PZT ±0.2% 比例偏差与 0.2 nm RMS 抖动、灰度及颜色闪烁、16-bit 同步监测、24-bit 信号 ADC 和 RF 热漂移。M3/M4 估计侧复用 v4 不含 RF 上表面的高斯相干包络。"""
    m1_text=f"""## M1 局部可辨识性

351 个候选中心波长覆盖 250–600 nm 整数点。缩放差分步长为 2.5 × 10⁻⁵。九参最大逐列步长减半相对差为 {deriv:.3g}。范数取所有中心波长的五个 ROI 实部和虚部的欧氏范数，分母为原步长列范数。导数由 16 节点 Gauss–Hermite 显式积分的无 RF 上表面四步前向模型获得。

缩放条件数取未加权雅可比。内部缩放为中心腔长和参考臂各 0.1 µm、两轴倾角各 0.001°、各层厚度 10 nm。Fisher 设计容差为中心腔长、参考臂各 1 nm，两轴各 0.002°，各层 0.5 nm。设计沿用容差归一 Fisher 的贪心加单交换规则。CRLB 使用 1 s 等总功率、24-bit 读出和散粒噪声。搜索统一使用全候选网格功率标尺，入选集合按实际功率重新估计协方差。下游从 D/E 设计中选择重算后最小 Fisher 特征值较大的波长组。
"""
    comparisons=table(['设计','秩','缩放条件数','最小 Fisher 特征值','$L_0$ 1σ (nm)','BARC 1σ (nm)','PSS 1σ (nm)'],
        [(f"{stack} {key.replace('_',' ')}",r['rank'],sig(r['kappa_scaled']),
          sig(r['tolerance_fisher_min_eigenvalue']),sig(r['crlb']['L0_nm']),
          sig(r['crlb']['BARC_nm']) if 'BARC_nm' in r['crlb'] else '—',sig(r['crlb']['PSS_nm']))
         for stack,items in metrics.items() for key,r in items.items()])
    names=['L0_nm','beta_x_deg','beta_y_deg',*[n+'_nm' for n in LAYERS],'dz_arm_nm']
    crlb=table(['同波长对照','$L_0$','$\\beta_x$','$\\beta_y$','PMMA','BARC','PSS','SOC','TiO₂','$\\Delta Z_{\\mathrm{arm}}$'],
        [(f'{stack} {key}',*[sig(d[n]) if n in d else '—' for n in names]) for key in (k10,k15)
         for stack,item in [('five',key),('four','from_five_'+key)] for d in [metrics[stack][item]['crlb']]])
    corr=metrics['five'][k10]['film_correlations']
    correlations=table(['膜层',*[k[:-3] for k in corr]],[(n[:-3],*[f'{v:.3f}' for v in cells.values()])
                                                        for n,cells in corr.items()])
    band_rows=[]
    for label,band in [('250–400',uv),('401–600',vis)]:
        single=[float(r['single_pass_power']) for r in band]
        double=[float(r['double_pass_power']) for r in band]
        ratios=[np.median([float(r[f'five_{k}_obs_dnorm_per_nm'])/float(r[f'transparent_{k}_obs_dnorm_per_nm'])
                           for r in band]) for k in ('L0','PSS','SOC','TiO2')]
        band_rows.append((label,f'{min(single):.1%}–{max(single):.1%}',f'{min(double):.1%}–{max(double):.1%}',
                          *[f'{r:.3f}' for r in ratios]))
    absorption=table(['波长 (nm)','单程保留','双程保留','$L_0$','PSS','SOC','TiO₂'],band_rows)
    wave_txt='\n\n'.join(f"五膜 {key} 的入选中心波长（nm）为 "+', '.join(f'{x:g}' for x in metrics['five'][key]['wave_nm'])+'。'
                         for key in (k10,k15))
    sensitivities=r"""单程内禀功率 $T_1=\exp[-4\pi d\,\operatorname{Im}(\tilde n\cos\theta)/\lambda]$，双程为 $T_1^2$。后四列为全腔复观测偏导范数的有损/透明反事实比值中位数。透明反事实保持 BARC 层厚度及实部折射率，仅将 $k$ 置为零。界面和腔内相干项可使带内个别比值超过 1。固定 BARC 的对照保持有损膜系，从估计向量中移除 BARC 厚度列。满秩与 CRLB 的适用范围限于所选参数点、波长及局部噪声模型。"""
    sections=[intro,terms,constants,spectra,spots,hardware,m1_text,comparisons,
              '下表的倾角单位为度，其余列的单位为 nm。',crlb,wave_txt,
              f'五膜 {k10} 的膜间相关矩阵来自逆 Fisher。',correlations,sensitivities,absorption,
              f"四膜 D10 移植至五膜时，最小 Fisher 特征值为 {metrics['five']['from_four_D10']['tolerance_fisher_min_eigenvalue']:.3g}，"
              f"四膜 E10 移植时为 {metrics['five']['from_four_E10']['tolerance_fisher_min_eigenvalue']:.3g}，"
              f"五膜自行优化 {k10} 时为 {metrics['five'][k10]['tolerance_fisher_min_eigenvalue']:.3g}。"
              f"在共享 {k10} 波长组时，PSS 的 CRLB 由透明反事实的 "
              f"{metrics['transparent']['from_five_'+k10]['crlb']['PSS_nm']:.3g} nm 变为有损的 "
              f"{metrics['five'][k10]['crlb']['PSS_nm']:.3g} nm。"]
    append_validation(sections,m2,groups,rows,frozen,design)
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text('\n\n'.join(sections)+'\n',encoding='utf-8')


def append_validation(sections,m2,groups,rows,frozen,design):
    sections.append(r"""## M2 宽窗零噪声闭合

搜索窗为 $L_0\in[90,110]$ µm、$\Delta Z_{\mathrm{arm}}\in[-10,10]$ µm、双轴倾角各在 ±0.05°。PMMA、BARC、PSS、SOC、TiO₂ 搜索范围依次为 20–40、30–70、1–20、30–50、30–50 nm。两组非名义输入来自冻结 mid_100um 的 11 和 17，五膜另加独立 BARC 厚度。

四膜与五膜均用 64 组 LHS 膜厚模板，冻结 v4 原用 48 组。每例采用这些模板及 1600 点 ROI0 模平方扫描，共 102,400 点。ROI0 位于零坐标，粗扫忽略有限圆盘的倾角平均。每个保留腔长用 1600 点参考臂复相量扫描。前 24 组候选用各轴的外圈 ROI 分别扫描 201 个倾角。再进行 64 个体、45 代的有界差分进化和最多 14 个起点的 TRF，每个 TRF 最多 250 次目标评估。M2 对所有包络拟合终点再用 0.05 nm 显式积分 TRF。零噪声观测及估计均去掉 RF 上表面，保留 RF 下界面。

闭合判定要求收敛、加权残差 RMS 严格小于 $10^{-8}$，且五个 ROI、全部膜层和参考臂误差均严格小于 0.001 nm。逐级候选和实际评价预算见每例求解 JSON。四个抽样实例验证全范围搜索流程。""")
    sections.append(table(['膜系','K / ID','包络 RMS','积分 RMS','$L_0$ 误差 (nm)','ROI 最大误差 (nm)',
                           '最大膜误差 (nm)','参考臂误差 (nm)','闭合'],
        [(r['stack'],f"{r['K']} / {r['case']}",*[sig(r[k]) for k in ('analytic_envelope_rmse','rmse','abs_L0',
          'geometry_roi_max_nm','max_film_error_nm','abs_dz_arm')],'通过' if r['closure_pass'] else '失败') for r in m2]))
    sections.append(r"""## M3 名义工况

每种膜系、波长数和求解工况各 20 例。C1 为 20 s 和 0.05 nm 窗的 EQ-99X 纯探测噪声。C2 沿用冻结 v2 定义，在 1 s 等总功率与探测噪声下叠加 B1b/E2 Tier 1。C3/C4 采用冻结 v3 的 20 s、单色仪效率 0.30 全扰动支路。三种全扰动估计复用同一观测。C4 先验由公开工艺名义厚度加 0.5 nm 高斯误差生成。

同 K、同种子的四与五膜共享可比外生扰动，NPZ 逐对核查 PZT 位移、材料扰动、空气扰动、ROI 位置、灯波动和漂移。光电子均值随膜系改变，条件相关的散粒噪声及监测 ADC 码可随前向结果改变。

几何主统计要求五个 ROI 中心的最大腔长绝对误差严格小于 1 nm，$L_i=L_0+x_i\tan\beta_x+y_i\tan\beta_y$。另保留冻结 v4 指标，要求中心腔长误差小于 1 nm 且两轴倾角误差均小于 0.002°。参考臂 1 nm 判定独立列出。

跳纹定义为中心腔长误差绝对值大于 100 nm。膜层触边带宽为 0.05 nm，腔长及参考臂为 0.1 nm，倾角为 0.000001°。联合膜厚通过要求求解成功、无跳纹、无膜层触边，且全部膜厚误差严格小于阈值。每个工况以全部输入为分母。存在返回值的失败例保留其误差。仅按膜误差阈值筛选的比例另列于 Wilson 表。""")
    metrics=['pass_films_p5nm','pass_films_1nm','pass_films_1p5nm','pass_films_2nm',
             'pass_geometry_roi_1nm','fringe_skip','boundary_hit','solver_success']
    names=['膜 <0.5 nm','膜 <1 nm（95% CI）','膜 <1.5 nm','膜 <2 nm','ROI <1 nm（95% CI）',
           '跳纹','任意触边','求解收敛']
    sections.append(table(['膜系','K','工况',*names],[(g['stack'],g['K'],g['condition'],
        *[count(g,key,key in ('pass_films_1nm','pass_geometry_roi_1nm')) for key in metrics])
        for g in groups if g['stage']=='M3']))
    sections.append('逐层中位数、95 分位和最大值见分组 JSON，所有阈值及标志的 Wilson 95% 区间见 `wilson_summary.csv`。')
    sections.append("""## M4 冻结 mid_100um 盲评

复用冻结 ID 10–19 的几何、四层厚度、参考臂偏移和 RF 温变。冻结第一层厚度用作 PMMA 厚度。五膜另抽独立均匀 BARC [40, 60] nm。两膜系采用相同五膜 K10 波长组及 1 s 等总功率全扰动观测。

A00/A01 不读取外部膜厚先验。A11 的共有层先验中心为冻结 v4 的模拟标定，采用相应真值加独立 0.5 nm 高斯误差。BARC 中心同样采用该层真值加独立 0.5 nm 高斯误差。A11 的先验中心含真值衍生信息，模拟具有外部膜厚标定的工况。""")
    sections.append(table(['膜系','方法',*names],[(g['stack'],g['condition'],
        *[count(g,key,key in ('pass_films_1nm','pass_geometry_roi_1nm')) for key in metrics])
        for g in groups if g['stage']=='M4']))
    for method in ('A01','A00','A11'):
        values=[]
        for r in sorted([r for r in rows if r['stage']=='M4' and r['method']==method],
                        key=lambda r:(r['case'],r['stack'])):
            marks=[x for key,x in [('fringe_skip','跳纹'),('boundary_hit','触边')] if r[key]]
            if not r['solver_success']:
                marks.append('求解失败')
            values.append((r['case'],r['stack'],*[sig(r['abs_'+k]) if 'abs_'+k in r else '—' for k in ('L0',*LAYERS)],
                           '、'.join(marks) or '—'))
        sections.extend([f'### {method} 逐例绝对误差',
            table(['ID','膜系','$L_0$ (nm)','PMMA (nm)','BARC (nm)','PSS (nm)','SOC (nm)','TiO₂ (nm)','标记'],values)])
    audit=read(OUT/'consistency_checks.json')
    replay=audit['v4_frozen_HSQ_observation_replay']['phasor_max_abs']
    diff=max(x for k,x in design['checks'].items() if 'minus' in k)
    gh=design['checks']['gauss_hermite_16_vs_frozen_integral_max_abs']
    sections.append(f"""## 模型边界与未验证项

- 本次验证在给定材料与扰动模型内达到 L2。实样 BARC 色散、PMMA 紫外吸收和 RF/PZT 硬件标定需要独立测量。M1 的局部协方差使用探测噪声，模型失配和全局跳纹由 M3/M4 评估。
- 四膜与冻结模型仅替换 PMMA，以及五膜令 BARC 厚度为零，两种退化的复反射和 DC 最大绝对差为 {diff:.3g}。16 节点积分和冻结梯形积分的复观测最大绝对差为 {gh:.3g}。校验包含 250 nm、600 nm 两端，材料公式覆盖线形积分实际支持区间，辐射度按中心波长取值。含 RF 上表面和全扰动的零厚度 BARC 在读出帧、复观测和噪声权重上准确退化到四膜。冻结 v4 历史 HSQ 观测复算的最大复振幅差为 {replay:.3g}。
- 冻结 v4 真值与观测封存指纹吻合。前后复核 {frozen['count']} 项输入。两份历史 Wiki 文档的当前内容与 v4 历史指纹不同，差异已在输入指纹文件登记。

## 产物与复现索引

- 代码目录 `{CODE_REL.as_posix()}/`。同目录 `REPRODUCE.md` 给出环境、精确命令及随机种子。
- 结果目录 `{OUT_REL.as_posix()}/` 含 264 份观测和 264 份求解断点、464 条评分、M1 设计和完整图件，以及输入指纹与排除自身的交付清单。求解真值在全部拟合指纹登记后由独立评分入口读取。""")
    for file,title in [('01_optics_observability.png','图 1 光学与局部可辨识性'),
                       ('02_nominal_film_errors.png','图 2 名义逐层误差'),('03_blind_mid100um.png','图 3 十组冻结盲评')]:
        sections.append(f'![{title}](../../{OUT_REL.as_posix()}/figures/{file})')
    sections.append("""### 待合并 BARC 材料章节

BARC 典型仿真光学常数采用本报告五振子 Lorentz 模型、配置系数和关键波长表。将 EPO §0051 与美国专利椭偏实例登记为背景来源，产品标定应另记实测配方、波长、膜厚及环境。保留 PMMA 紫外外推说明以及冻结 PSS/SOC/TiO₂/Cu 来源。

### 待合并代码索引、来源与日志条目""")
    entries={
        'fit_barc.py':'通过 248–606 nm 合成目标拟合 Lorentz 振子。SciPy。五振子系数已复验',
        'audit.py':'重放冻结 HSQ 观测并检查 BARC 零厚度全链退化。冻结 v4、NumPy。实算完成',
        'physics.py':'冻结膜系适配、带宽积分、材料和输入核对；NumPy/SciPy 与冻结 v3/v4；四膜退化及积分一致性已验证',
        'design.py':'从冻结几何与辐射度计算 M1 波长集、逐列差分、灵敏度及 CRLB；NumPy/SciPy；M1 已实算',
        'solver.py':'复观测与公开边界输入，返回逐级候选和有界解；SciPy 与冻结 v4；M2–M4 已实算',
        'run_cases.py':'观测与拟合分进程，输出封存 NPZ 和断点 JSON；本地 Windows Python；264 例已运行',
        'score.py':'全部求解封存后评分，输出逐例 CSV/JSON、配对审计及 Wilson 区间；NumPy 与冻结评分常数；464 条',
        'figures.py':'读取 M1/M3/M4 数据，输出三幅 300 dpi 图；Matplotlib/pandas；三图已生成',
        'report.py':'从完整数据生成中文报告；标准库与 NumPy；报告已生成',
        'publish.py':'核验输入和新产物，封存并安装到授权路径；标准库；安装后复核 SHA-256',
    }
    sections.append(table(['v1 路径','功能、接口、依赖及验证'],[(f'{CODE_REL.as_posix()}/{k}',v.replace('；','。'))
                                                                for k,v in entries.items()]))
    sections.append('待合并来源记录 v4 真值封存文件、冻结 TMM 及本报告文献。待合并日志记录各模块样本数、'
                    '逐例断点核验、配对边界和两份历史报告的指纹差异。')


if __name__=='__main__':
    main()
