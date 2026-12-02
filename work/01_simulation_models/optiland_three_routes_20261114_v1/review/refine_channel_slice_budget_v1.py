from pathlib import Path
p=Path('work/01_simulation_models/optiland_three_routes_20261114_v1/review/independent_channel_slice_budget_v1.py');s=p.read_text(encoding='utf8')
s=s.replace('delta/.04','(delta/(math.sqrt(3)/2))/.04')
s=s.replace("'heuristic_min_equal_slice_count_per_fiber':ns","'heuristic_min_equal_slice_count_per_fiber':ns,'equal_width_strip_full_support_equivalent_nm':(delta/(math.sqrt(3)/2))/ns,'single_core_full_support_width_equivalent_nm':delta/(math.sqrt(3)/2)")
s=s.replace("alln=math.ceil(base['rows'][1]['uniform_circle_600nm_ILS_FWHM_estimate_nm']/.04)","alln=math.ceil(base['rows'][1]['uniform_circle_600nm_ILS_FWHM_estimate_nm']/(math.sqrt(3)/2)/.04)")
s=s.replace("'Source and pupil diffraction, aberration, finite detector integration and realistic UV components may invalidate optimistic estimates.'","'Equal-width central slices of a uniform circular face have nearly flat profiles; their FWHM cannot in general be estimated as the unsliced circular FWHM divided by N. This version uses full strip support as a more conservative geometrical sizing quantity. Actual ILS remains unvalidated.', 'Source and pupil diffraction, aberration, finite detector integration and realistic UV components may invalidate optimistic estimates.'")
s=s.replace('independent_channel_slice_budget_v1','independent_channel_slice_budget_v2')
s=s.replace('圆芯几何ILS FWHM按均匀圆盘投影估计。','圆芯几何ILS FWHM按均匀圆盘投影估计；切分数改按各等宽片的完整支撑宽度估计，不能简单把原圆芯FWHM除以片数。示例各通道几何支撑宽度约0.0391nm，留给像差/PSF/探测器的裕量很小，不能据此宣称达到0.04nm。')
p.with_name('independent_channel_slice_budget_v2.py').write_text(s,encoding='utf8')
