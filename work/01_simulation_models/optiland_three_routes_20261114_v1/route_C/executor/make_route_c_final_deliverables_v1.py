from pathlib import Path
import csv,json,importlib.util,sys,math
import numpy as np
ROOT=Path.cwd();BASE=ROOT/'work/01_simulation_models/optiland_three_routes_20261114_v1/route_C/executor';R=BASE/'results'
spec=importlib.util.spec_from_file_location('route_c_engine_v15',BASE/'route_c_engine_v15.py');E=importlib.util.module_from_spec(spec);sys.modules[spec.name]=E;spec.loader.exec_module(E);ctx=E.context(200.,camera_fold=True)
ov=json.loads((R/'fold_occlusion_overlay_v2/route_c_fold_occlusion_summary_v1.json').read_text(encoding='utf-8'));sp=json.loads((R/'route_c_spacing_counterfactual_summary_v3.json').read_text(encoding='utf-8'))
rows=list(csv.DictReader((R/'route_c_A1_cross_order_spacing_counterfactual_v3.csv').open(encoding='utf-8-sig')));adj=min([x for x in rows if int(x['order_delta'])==1],key=lambda x:float(x['clearance_margin_mm']));cross=min(rows,key=lambda x:float(x['clearance_margin_mm']));a2=sp['A2']['global_min']
iv=sorted(ctx['intervals'],key=lambda x:float(x['lo']));gaps=[float(iv[i+1]['lo'])-float(iv[i]['hi']) for i in range(len(iv)-1)]
verts=[]
for n,c,_ in ctx['faces']:
 u,v,_,_=E.PR.face_frame(E.unit(n),ctx['F']['main'],ctx['H'])
 for a in (-25.,25.):
  for b in (-20.,20.):verts.append(np.asarray(c)+a*u+b*v)
bbox=np.ptp(verts,axis=0);pix=.0135;adef=-float(adj['clearance_margin_mm']);cdef=-float(cross['clearance_margin_mm'])
components=[
['Entrance OAP','Ø25 clear','25×25×10 mm assumed','Physical drawing absent'],
['Five-fiber reformatter','5×Ø0.2 mm cores; Ø0.4 mm cladding','132×10×10 mm proposed','120 mm route; guide propagation/FRD/loss not modeled'],
['Echelle','50×40 mm clear','50×40×8 mm assumed','Groove efficiency/coating unspecified'],
['CaF2 prism','Two 50×40 mm faces; 60 deg',f'{bbox[0]:.3f}×{bbox[1]:.3f}×{bbox[2]:.3f} mm global hull AABB','45 mm is internal reference path, not body thickness'],
['Camera OAP','Ø68 clear; f450/off50','68×68×20 mm assumed','Substrate/mount unverified'],
['Camera fold mirror','150×150 mm clear','150×150×8 mm assumed','At 150 mm limit; zero edge/mount margin; intersects upstream beam'],
['CCD','1792×5926 at 13.5 µm = 24.192×80.001 mm','Active area only','Package unknown; direct-path weight zero']]
with (R/'route_c_component_size_evidence_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['element','clear_aperture_geometry','physical_envelope_mm','evidence_limit']);w.writerows(components)
entr=np.mean([v['input_full_source_band_fraction'] for v in ov['per_fiber_band_integral'].values()])
assess=[
('A1 adjacent-order and cross-order fiber separation','FAIL',f"All {ov['totals']['formal_ccd_rays_preempted']:,} direct CCD histories are blocked. Counterfactual worst adjacent m{adj['order_a']}/m{adj['order_b']} fiber{adj['fiber_a']}: edge gap {float(adj['v_gap_mm']):.6f} mm at u={float(adj['u_bin_center_mm']):.6f} mm, vs 0.0405 mm budget; extra center displacement required {adef:.6f} mm. Worst cross-order/fiber deficit {cdef:.6f} mm.",'17 nodes/order, ray hulls only, no PSF; values are not physical CCD output.'),
('A2 complete five-fiber image clearance','FAIL',f"Overlay leaves zero direct CCD weight. Counterfactual min ray-hull net gap={float(a2['min_net_gap_after_pixel_footprint_mm']):.6f} mm vs 0.027 mm, but all {sp['A2']['condition_groups_with_missing_full_source_rays']:,} fiber/order/node groups miss source rays.",'Cannot qualify complete images or PSF tails.'),
('A3 simultaneous 200–600 nm coverage','FAIL',f"88 half-open FSR intervals tile 200–600 nm; largest boundary mismatch={max(abs(x) for x in gaps):.3e} nm. After fold overlay, direct-path CCD weight is zero for all samples.",'FSR bookkeeping is not detector acceptance.'),
('A4 resolution <=0.04 nm','FAIL / NOT VERIFIED','No wave PSF, pixel-area integration, or FWHM calculation; direct path is blocked.','No resolution pass claim.'),
('A5 physical component size <=150 mm and no intersections','FAIL',f"Fold body 150×150×8 mm assumed, exactly at limit. {ov['totals']['body_intersections']:,} OBB path intersections, {ov['totals']['plane_intersections']:,} front-plane intersections; no early CCD intersections. Witness at mirror local u/v=(-6.400753,16.088036) mm.",'Mount/bevel not sized; front-plane witness independent of body thickness.'),
('A6 full-band physical optical throughput','FAIL / NOT IDENTIFIED',f"Full-source entrance geometric acceptance mean={100*entr:.3f}%; post-overlay intended CCD branch=0. Coating, grating order efficiency, prism loss, fiber transfer and CCD QE are not specified.",'Geometric weights are not photon efficiency; reflected stray paths not retraced.'),
('A7 manufacturability/alignment','FAIL / NOT VERIFIED','132 mm custom fiber routing; 150 mm mirror with no mechanical margin and beam collision; no tolerance, mount, thermal or FRD analysis.','No CAD/tolerance package.')]
with (R/'route_c_a1_a7_assessment_v1.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['criterion','status','evidence','limitation']);w.writerows(assess)
sources="""# Efficiency source assessment

Factorized path: eta_detect = eta_entrance_geometry × R_entrance_OAP × eta_echelle(m,lambda,pol,AOI) × T_CaF2_entry × T_CaF2_exit × R_camera_OAP × R_fold × QE_CCD, plus fiber guide transmission/FRD.

- [Corning OptiGrade CaF2 datasheet](https://www.corning.com/media/worldwide/csm/documents/Corning_AdvancedOptics_OpticalGradeCaF2_DataSheet.pdf) states a 0.12–9 um transmission range; it does not give this prism's coating/finish/thickness throughput.
- [HORIBA grating efficiency notes](https://www.horiba.com/int/scientific/technologies/diffraction-gratings/diffraction-gratings-ruled-and-holographic/) explain dependence on geometry, coating and order; no matched echelle profile/polarization curve is present.
- [Thorlabs UV-enhanced Al example](https://www.thorlabs.com/catalogpages/Obsolete/2021/LMM-40X-UVV-160.pdf) reports >80% per surface over 200 nm–20 um for a different product; not a guarantee for these mirrors.
- [Andor iKon-L QE specification](https://andor.oxinst.com/downloads/uploads/Andor_iKon-L_936_Specifications.pdf) belongs to a different sensor and is not assigned to this virtual CCD.

Full-NA geometric entrance acceptance averages 53.6%. The no-body formal CCD values are counterfactual; after the global mirror overlay no intended direct CCD ray remains. No total photon efficiency is claimed.
"""
(R/'route_c_efficiency_sources_v1.md').write_text(sources,encoding='utf-8')
report=f"""# TASK_OPTILAND_THREE_ROUTES_20261114_01_C — Route C

## 判定

**FAIL：当前固定回折镜候选没有预期直达CCD的可用光路。** Native全带扫描完成88级×17节点/级×7,680 rays/条件，共11,489,280条历史。全局150×150×8 mm镜体/薄镜面overlay发现，原来所有{ov['totals']['formal_ccd_rays_preempted']:,}条CCD正权重历史都在相机OAP之前遇镜；修正后预期直达CCD权重为**0**。这不表示光能消失，非预期反射支路没有继续追迹。

## 冻结模型

五根200 µm完整圆芯、400 µm包层、NA0.22；0.8→0.45 mm纤间距的完整光纤重排，120 mm路线、132×10×10 mm外包络；f75/D25入口OAP，OAP至光栅200 mm；54.49线/mm、46° blaze、gamma7.5°、m44–131；60° CaF2棱镜，两面50×40 mm、45 mm玻璃参考段；f450相机OAP、off50、Ø68；150×150 mm折镜、8 mm厚度假设；CCD 1792×5926、13.5 µm、24.192×80.001 mm。未扩大器件。

88个半开FSR区间覆盖200–600 nm，最大边界不连续={max(abs(x) for x in gaps):.3e} nm。独立边界smoke和全带末点在route_C checkpoint留存。区间覆盖不等于实际CCD接收。

## 遮挡审计

| 指标 | 数值 |
|---|---:|
| 条件/总ray-condition历史 | {ov['condition_count']:,}/{ov['total_histories']:,} |
| 折镜实体段相交 | {ov['totals']['body_intersections']:,} |
| 反射面相交 | {ov['totals']['plane_intersections']:,} |
| 提前CCD平面交点 | {ov['totals']['early_ccd_intersections']:,} |
| 原CCD正权重/被提前截获 | {ov['totals']['formal_ccd_positive']:,}/{ov['totals']['formal_ccd_rays_preempted']:,} |
| overlay后预期直达CCD band weight | {ov['totals']['remaining_intended_weight_band_fraction']:.6g} |

精确见证：m44, λ{ov['witnesses'][0]['wavelength_nm']:.12f} nm, fiber{ov['witnesses'][0]['fiber_id']} ray{ov['witnesses'][0]['ray_id']}, 棱镜出口→相机OAP光段，薄镜面交点t={ov['witnesses'][0]['thin_surface_t']:.10f}，镜面局部(u,v)=({ov['witnesses'][0]['thin_surface_uv_mm'][0]:.6f},{ov['witnesses'][0]['thin_surface_uv_mm'][1]:.6f}) mm，在±75 mm清口径内，原CCD权重{ov['witnesses'][0]['formal_CCD_weight']:.12g}。这个见证不依赖8 mm背衬厚度。父线程独立计数与本地overlay一致。

## 全源权重账

入口全NA几何接受率平均{100*entr:.3f}%，每纤约53.6%，高于40%入口目标。镜体遮挡前的CCD权重是反事实计算；overlay后五纤直达CCD均为0。模型未计真实镀膜、光栅级次效率、棱镜吸收/反射、探测器QE或导光纤损失。效率来源边界见route_c_efficiency_sources_v1.md。

## A1–A7

| 项目 | 判定 | 数值证据 |
|---|---|---|
"""+''.join(f"| {x[0]} | **{x[1]}** | {x[2]} {x[3]} |\n" for x in assess)+f"""
### 反事实间距诊断

仅用镜体修正前的17点ray hull；并非真实CCD图。A1直接比较两束包络边缘净空与27 µm，额外保守加13.5 µm像元宽度，不重复扣像高。
- 相邻级最差m45/fiber5–m46/fiber5，u={float(adj['u_bin_center_mm']):.6f} mm：edge gap={float(adj['v_gap_mm']):.6f} mm，要求≥0.0405 mm；需要额外中心分离{adef:.6f} mm。两束像高{float(adj['image_height_a_mm']):.6f}/{float(adj['image_height_b_mm']):.6f} mm，中心距{float(adj['center_distance_mm']):.6f} mm，所需中心距{float(adj['required_center_distance_mm']):.6f} mm。
- 全跨级不同纤最差m{cross['order_a']}/fiber{cross['fiber_a']}–m{cross['order_b']}/fiber{cross['fiber_b']}：edge gap={float(cross['v_gap_mm']):.6f} mm，预算缺口{cdef:.6f} mm。
- 反事实A2最小ray-hull净空{float(a2['min_net_gap_after_pixel_footprint_mm']):.6f} mm，但{sp['A2']['condition_groups_with_missing_full_source_rays']:,}个纤/级/节点组均缺少源光线，不能证明完整像间距。

## 器件尺寸

| 元件 | 口径/外形 | 实体依据 |
|---|---|---|
"""+''.join(f"| {a} | {b} | {c}; {d} |\n" for a,b,c,d in components)+"""
棱镜全局面点包围盒见尺寸表；45 mm是内部参考光程。折镜恰为150 mm，未含倒角、边缘、镜架，无法声称装配实体有余量。Fiber reformatter仅几何包络，不含实际导光效率。

## 图和验证

- route_c_camera_fold_obstruction_3d_v1.html：交互三维布局和薄镜面命中见证。
- route_c_fullband_ccd_counterfactual_vs_overlay_v1.png：五纤稀疏质心反事实布局及遮挡后的空直达CCD视图，非相机实测数据。
- L1：全带Optiland执行及逐条件raw/检查点完成；遮挡overlay与独立审计计数一致。
- 有限L2：实体相交和稀疏几何间距；没有连续光场/波动PSF收敛。
- A4无PSF，A6产品效率不明，A7无CAD/公差。该FAIL仅针对当前Route C候选。

复现说明：REPRODUCE_ROUTE_C_v1.md。最终manifest见executor根目录。
"""
(R/'FINAL_REPORT_ROUTE_C_v1.md').write_text(report,encoding='utf-8')
repro="""# Route C reproduction
Windows repository root: D:\\\\激光干涉仪\\\\simulation\\\\Lumerical_simulation\\\\STACK_simu. Python: work/06_environment/open_optics_validation_20261001/Scripts/python.exe. One numerical thread; no remote host or dependency install.
Frozen read-only contract: dispatch/COMMON_CONTRACT_v1.md and ROUTE_C_v1.md. Local source hashes: input_manifest_route_c_v1.json. Broken v14/v1 attempts are retained; use v15 engine and v2 runner.
Executed: run_route_c_camera_fold_150pilot_v1.py (edge pilot), run_route_c_fullband_camera_fold_v2.py (1496 conditions; 11,489,280 histories; 17 linspace nodes/order with final nextafter(hi,lo)), audit_route_c_fold_occlusion_overlay_v2.py (all raw size/SHA checked; 150x150x8 body + thin mirror + early CCD), compute_route_c_spacing_counterfactual_v5.py (17-node ray hull; corrected A1 edge-gap criterion), make_route_c_final_deliverables_v1.py and make_route_c_layout3d_v1.py.
Formal raw and per-condition checkpoints are preserved. Overlay does not alter them and does not retrace unintended reflected branches. L1 native run and overlay completed; A1–A7 candidate FAIL/unverified as in FINAL_REPORT_ROUTE_C_v1.md. No wave PSF, resolution, matched optical coatings/QE, tolerance or CAD test ran.
"""
(BASE/'REPRODUCE_ROUTE_C_v1.md').write_text(repro,encoding='utf-8')
print('report, tables, sources and reproduction saved')
