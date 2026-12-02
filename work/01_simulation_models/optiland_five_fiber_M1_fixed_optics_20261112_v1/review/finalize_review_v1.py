from pathlib import Path
import json,csv,hashlib,sys
ROOT=Path.cwd();R=Path(__file__).resolve().parent;P=R.parent;E=P/'executor';W=ROOT/'wiki/01_Projects/Optiland_Five_Fiber_M1_Fixed_Optics_Review_20261112'
mp=(E/'checkpoints'/sys.argv[1]).resolve();md=json.loads(mp.read_text());items=md.get('artifacts',md.get('files'));assert isinstance(items,list);bad=[]
for row in items:
 q=E/row['path'];h=hashlib.sha256(q.read_bytes()).hexdigest() if q.is_file() else None;n=row.get('bytes',row.get('size_bytes'))
 if h!=row['sha256'] or (n is not None and q.stat().st_size!=n):bad.append(row['path'])
check=dict(task_id='TASK_OPTILAND_FIVE_FIBER_M1_FIXED_OPTICS_20261112_01',manifest=mp.relative_to(ROOT).as_posix(),manifest_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),checked_files=len(items),bad=bad,pass_check=not bad);(R/'final_executor_manifest_independent_check_v1.json').write_text(json.dumps(check,indent=2),encoding='utf8');assert not bad
hmap={x['path']:x['sha256'] for x in items}
for mode in ['formal','virtual']:
 d=json.loads((R/f'native_{mode}_independent_audit_v1.json').read_text())
 for row in d['rows']:assert hmap[f"raw/M1_m{row['order']:03d}_{mode}_v1.npz"]==row['sha256']
u=json.loads((R/'local96_independent_audit_v1.json').read_text())['union_sampled_requirements'];a=json.loads((R/'native_formal_independent_audit_v1.json').read_text());assert json.loads((R/'delivered_table_independent_audit_v1.json').read_text())['pass_M1_tables']
rows=[]
for title,key,fixed in [('光栅','grating','50×40'),('棱镜入口面','prism_entry','50×40'),('棱镜出口面','prism_exit','50×40'),('OAP','oap','直径68'),('CCD','ccd','24.192×48.384')]:
 q=u[key];need=('直径'+format(q['fixed_offset_OAP_diameter_mm'],'.2f')) if key=='oap' else '×'.join(format(x,'.2f') for x in q['fixed_center_required_rect_mm']);rows.append(dict(component=title,fixed_mm=fixed,sampled_zero_margin_required_mm=need,verdict='已找到超口径样本' if key in ['prism_exit','oap','ccd'] else '已采样范围未见超口径'))
with (R/'independent_size_comparison_v1.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
text="""# M=1固定后级尺寸：独立审查

2026-11-12；TASK_OPTILAND_FIVE_FIBER_M1_FIXED_OPTICS_20261112_01。

## 结论

只改变公共理想入口倍率M=.1到1，芯和阵列中心同步恢复物理尺寸；五纤200µm圆芯/400µm外径/NA.22/p=.8mm/源−15度一次不变。准直f300和25mm瞳、光栅、单60度CaF2两面、OAP450/off50/350间距/−1度姿态、固定CCD均未更改。没有使用双棱镜示意或米级高通量前端。

正式器件未放大，发现棱镜出口/OAP/CCD越界。尺寸诊断是在独立数学延拓面上保持原面型、材料、位置和姿态，仅移除截断以估计包络；其接收结果不计入正式功率。

| 元件或接收面 | 正式固定尺寸/mm | 已采样需求/mm | 判断 |
|---|---:|---:|---|
"""
text+='\n'.join('| '+r['component']+' | '+r['fixed_mm']+' | '+r['sampled_zero_margin_required_mm']+' | '+r['verdict']+' |' for r in rows)
text+="""

以上固定原中心与局部轴，无安全余量；是全88级内点、全带边际guard与5例96×96联合边界发现的几何下限，不是连续全场严格最小口径或制造规格。“未见越界”不等于连续全域通过。OAP以原off50通光片中心计算圆形口径；棱镜表列折射面清口径，不是晶体外形长宽高。

M1没有迫使后级整体乘十：25mm入射束径保持，改变的是芯像/阵列视场。之前米级方案同时增加接受角与准直焦距，条件不同。本次元件布局与参考间距不变；未建机械外壳CAD，不能据此给出完整机箱长宽高。

## 逐面接收与分母

m44首节点588.2417337702772nm的正权存活数逐面为[7680,7680,7680,7680,7680,6144]，Fiber5在CCD面全部失效。这是该节点CCD覆盖不足，不是上游光栅/棱镜裁光。内点网格还发现少量OAP截光；完整边界另外发现棱镜出口不足。

M1入口接受估计约3.58079%，分母为完整NA=.22均匀辐亮度光纤输出；这是理想入口预算，没有实体中继/准直器全NA追迹，更不等于60%。
"""
text+='\n对已进入25mm瞳的条件光束，五纤全带17节点积分到CCD的比例分别为：'+', '.join(format(x*100,'.5f')+'%' for x in a['band_mean_physical_CCD_fraction'])+'。\n'
text+='乘入口因子后，相对完整光纤输出的几何预算分别约：'+', '.join(format(x*100,'.5f')+'%' for x in a['complete_fiber_to_CCD_geometric_fraction_estimate'])+'。\n'
text+="""

这些带平均值不能覆盖局部光谱缺失，也不是包含实际光栅效率、镀膜、吸收或QE的硬件效率。32×48源瞳求积和17波长积分未证明全带收敛。边界guard零权，不计功率。局部96×96网格非嵌套，边界相对内点包络变化不能当积分收敛。

## 实际执行和审查

- 正式与虚拟各88×17×7680=11,489,280条已存档原生历程，主双模式合计22,978,560。guard、pilot和局部另列，不把主数量当整轮总调用数。
- 全带边际guard存档1,436,160；源脚本生成标签又额外追了253,440。五条件两模式96×96内点及联合边界共921,600；补同波长粗点30,720。失败保存前的计算及pilot以执行日志为准。
- 本线程独立读取两模式全部88文件，核对源/标识/波长/条件权重/CCD投影/OAP弧矢反射及冻结参数，验证M1实际改变源方向而非仅改JSON。五代表级另重算光栅方程与Snell关系，残差约1e−15。没有新增原生光线。
- 正式功率表44880唯一行、CCD表7480行，与独立原始数组带积分一致；未对幸存光线再归一。主样本未见提前CCD或回程有限棱镜截获。
- 同波长局部比较最大波长差为0。早期用最近波长比较、重复统计或性能问题的版本保留为历史，正式表以v4及后续同波长/最终合并表为准。
- 旧M0.1比较列有float32累加到1.000012159的舍入误差，不能解释为增益。当前M1 float64账目通过独立检查。M0.1入射OAP足迹可超过68mm，而通过口径的足迹≤68，二者不是同一种包络。
- pilot原同路径被全带文件覆盖后执行端另恢复单节点，不将恢复件当原时刻不可变证据。主原生数据已经逐文件审查并绑定哈希。
- Input plane只是计算源平面，不是物理光纤端面/准直镜；不得把其坐标范围当元件尺寸。

## 验证等级与文件

L1实际运行与输出完成；有限L2源/几何/矢量光学/账目/离散尺寸反例通过审查。未证明连续支持收敛、精确最小口径、PSF/波前、真实效率、五路盲提取或全带0.04nm分辨率。

新任务根目录：work/01_simulation_models/optiland_five_fiber_M1_fixed_optics_20261112_v1/。dispatch冻结输入；executor为Optiland实际执行；review为独立代码和证据。旧工程只读。

图：review/M1_fixed_optics_geometry_review_v2.png，为原M.1与M1正式/虚拟全带稀疏几何对照和OAP边界。图仅为17锚点的射线抽样，不是连续CCD强度图或PSF；定量统计用全部数组。

数据：executor/results_size_demand_final_v1.csv、results_per_surface_power_v4.csv、results_local96_same_wavelength_v3.csv；独立尺寸摘要review/independent_size_comparison_v1.csv。复现命令与环境见双方REPRODUCE.md。
"""
text+='\n最终执行清单独立核验'+str(len(items))+'项大小与SHA256通过，详见review/final_executor_manifest_independent_check_v1.json。任务完成后停止，不自动放大器件或优化。\n';(W/'FINAL_REVIEW.md').write_text(text,encoding='utf8')
for name,extra in [('TASK_STATE.md','最终：原线程完成，独立全部88级/两模式及局部边界审查完成；仅M1，实际器件尺寸未变，发现出口棱镜/OAP/CCD不足。最终清单核验通过，结论FINAL_REVIEW.md。停止，不启动后续优化。'),('log.md','完成源/矢量光学/几何/功率/同波长与联合边界独立检查，新增review图/CSV/审查与复现记录，最终执行清单核验通过。'),('sources.md','独立证据：review/native_formal_independent_audit_v1.json、native_virtual_independent_audit_v1.json、baseline_and_marginal_boundary_audit_v3.json、local96_independent_audit_v1.json、cached_grating_snell_check_v1.json、delivered_table_independent_audit_v1.json、final_executor_manifest_independent_check_v1.json；原生与执行代码在executor。')]:
 p=W/name;p.write_text(p.read_text(encoding='utf8')+'\n\n'+extra+'\n',encoding='utf8')
cmds=['audit_m1_native_v1.py --mode formal','audit_m1_native_v1.py --mode virtual','audit_m01_and_boundary_v3.py','check_snell_grating_v1.py','audit_local96_v1.py','audit_tables_v1.py','draw_geometry_review_v2.py','finalize_review_v1.py '+sys.argv[1]]
doc='# 独立审查复现\n\n根目录执行。只读缓存raw，无新追迹。Python3.12/NumPy1.26.4/Matplotlib；使用work/06_environment/open_optics_validation_20261001/Scripts/python.exe，-B -X utf8，OPENBLAS_NUM_THREADS=1。无随机数。实际执行命令参数：\n\n'
for c in cmds:doc+='    work/06_environment/open_optics_validation_20261001/Scripts/python.exe -B -X utf8 '+R.relative_to(ROOT).as_posix()+'/'+c+'\n'
doc+='\n旧audit_m01_and_boundary_v1/v2保存失败的路径/JSON标量错误版本；成功版本v3。图v2改善显示抽样，不改数据。结果有限L2几何/账目审查，不是连续最小尺寸/真实仪器分辨率认证。\n';(R/'REPRODUCE.md').write_text(doc,encoding='utf8')
files=[p for p in R.iterdir() if p.is_file() and p.name!='review_manifest_v1.json']+[W/x for x in ['FINAL_REVIEW.md','TASK_STATE.md','sources.md','log.md']]
(R/'review_manifest_v1.json').write_text(json.dumps(dict(task_id=check['task_id'],verdict='FIXED_GEOMETRY_VALIDATED_APERTURE_CCD_FAILURES_FOUND',artifacts=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]),indent=2,ensure_ascii=False),encoding='utf8');print(json.dumps(dict(executor_files=len(items),review_files=len(files),complete=True)))
