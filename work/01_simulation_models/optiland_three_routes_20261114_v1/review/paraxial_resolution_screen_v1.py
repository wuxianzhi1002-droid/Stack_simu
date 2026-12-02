from pathlib import Path
import math,json
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';O=T/'review';a=math.radians(46);NA=.22;fraction=.4;NAa=NA*math.sqrt(fraction);cone=math.tan(math.asin(NAa));w=.2;L=150;fmax=L*math.cos(a)/(2*cone)
rows=[]
for f in [75.,fmax]:
 rf=2*math.tan(a)*f/w
 rows.append({'collimator_f_mm':f,'circular_beam_diameter_for_40_percent_mm':2*f*cone,'approx_projected_grating_length_mm':2*f*cone/math.cos(a),'slit_full_width_R':rf,'uniform_circle_600nm_ILS_FWHM_estimate_nm':math.sqrt(3)/2*600/rf})
req=15000*math.sqrt(3)/2*w/(2*math.tan(a))
j={'scope':'Paraxial near-Littrow circular uniform source screening; not a rigorous general optical bound or substitute for native ray / wave PSF. Assumes same angular acceptance model and nominal incidence46deg, no image slicing. FWHM uses projected uniformly bright circular face sqrt(3)/2 full diameter.','formulae':{'R_slit_full_width':'2*tan(alpha)*f_col/w','circle_FWHM_nm':'sqrt(3)/2*lambda/R_slit_full_width','D_for_acceptance':'2*f_col*tan(asin(NA*sqrt(eta)))','projected_grating_length':'D/cos(alpha)'},'accepted_NA':NAa,'angle_deg':math.degrees(math.asin(NAa)),'rows':rows,'unsliced_f_for_600nm_FWHM_004_mm':req,'required_beam_mm':2*req*cone,'required_grating_projected_length_mm':2*req*cone/math.cos(a),'heuristic_slice_factor_at_150mm_grating':math.sqrt(3)/2*600/(2*math.tan(a)*fmax/w)/.04,'interpretation':'Routes A/B must investigate source-limited resolution as well as separating orders. Changing only cross dispersion or splitting wavelength bands does not automatically narrow the primary slit-equivalent line. Slicing or another validated full-etendue reformater may be required; hybrids permitted. These are planning estimates only.','source':'https://www.newport.com/n/instrument-imaging ; https://www.newport.com/n/resolving-power ; equations derived from differential grating equation in paraxial Littrow limit'}
(O/'paraxial_resolution_screen_v1.json').write_text(json.dumps(j,indent=2),encoding='utf8')
text=f'''# 设计筛查说明（不是验收结果）

固定46°近Littrow、均匀200µm圆芯的近轴估算，在入口仍接受全NA功率40%时，NA_acc约{NAa:.5f}。若主光栅沿色散长度最多150mm，理想圆束尺寸/投影约束给f_col约{fmax:.1f}mm；此时600nm圆芯投影ILS的几何FWHM量级约{j['rows'][1]['uniform_circle_600nm_ILS_FWHM_estimate_nm']:.3f}nm，仍高于0.04nm。

不切分的简单近Littrow方案达到该线宽量级需要f_col约{req:.0f}mm、光束约{j['required_beam_mm']:.0f}mm、光栅投影长度约{j['required_grating_projected_length_mm']:.0f}mm；或在150mm级光栅预算下，需要有效狭缝宽度压缩约{j['heuristic_slice_factor_at_150mm_grating']:.1f}倍。这不是严格全设计下界，真实倾斜源、非Littrow、自由曲面及像切分均需原生与波动复核。

因此A/B也需检查主色散方向的全芯线宽，不能只把级次分开就声称A4通过。允许混合切分/重排设计；不能通过丢弃全芯/NA光线制造窄线。详细公式、假设和数值在review/paraxial_resolution_screen_v1.json。

参考：[MKS/Newport仪器成像](https://www.newport.com/n/instrument-imaging)、[分辨本领](https://www.newport.com/n/resolving-power)。具体数值为本任务近轴计算，不是文献给定整机结论。
'''
(T/'dispatch/PARAXIAL_SCREENING_NOTE_v1.md').write_text(text,encoding='utf8');print(json.dumps(j,ensure_ascii=False))
