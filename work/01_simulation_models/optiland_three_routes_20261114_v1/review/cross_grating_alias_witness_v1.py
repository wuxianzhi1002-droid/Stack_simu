from pathlib import Path
import math,json
import numpy as np
R=Path.cwd();T=R/'work/01_simulation_models/optiland_three_routes_20261114_v1';P=json.loads((T/'dispatch/baseline_snapshot/system_parameters_v3.json').read_text());K=P['K_nm']
def out(k,n,t,g,m,w,d):
 a=k@t+m*w*1e-6/d;b=k@g;q=1-a*a-b*b;assert q>0;return a*t+b*g+math.sqrt(q)*n
n=np.array([0.,0.,1.]);t=np.array([1.,0.,0.]);g=np.cross(n,t);kin=np.array([-math.sin(math.radians(46)),math.sin(math.radians(7.5)),0.]);kin[2]=-math.sqrt(1-kin[0]**2-kin[1]**2)
rows=[]
for ml in range(44,66):
 ms=2*ml;ws=K/ms;wl=2*ws
 ks=out(kin,n,t,g,ms,ws,1/54.49);kl=out(kin,n,t,g,ml,wl,1/54.49)
 nc=-ks/np.linalg.norm(ks);tc=np.cross(g,nc);tc/=np.linalg.norm(tc);gc=np.cross(nc,tc)
 os=out(ks,nc,tc,gc,2,ws,1/300);ol=out(kl,nc,tc,gc,1,wl,1/300)
 rows.append({'short_order':ms,'short_nm':ws,'short_cross_order':2,'long_order':ml,'long_nm':wl,'long_cross_order':1,'after_echelle_direction_difference':float(np.max(abs(ks-kl))),'after_cross_grating_direction_difference':float(np.max(abs(os-ol)))})
assert max(x['after_cross_grating_direction_difference'] for x in rows)<1e-12
j={'scope':'Algebraic geometrical alias witness for two pure reflective gratings with no intervening chromatic element; not a native candidate simulation and not an efficiency proof. Same input direction/source field for both colors.','main_grating_lines_per_mm':54.49,'example_cross_grating_lines_per_mm':300,'general_relation':'(m_main,m_cross,lambda) and (m_main/2,m_cross/2,2*lambda) coincide when both integer and propagating. Equal m*lambda at each grating gives equal directions and ray paths.','pairs':rows,'limitation':'Unwanted-order efficiencies must be measured/modeled; calculation does not prove suppression impossible by an appropriate groove profile/Bragg/coating. Wavelength-dependent prisms or simultaneous channels can break degeneracy.'}
(T/'review/cross_grating_alias_witness_v1.json').write_text(json.dumps(j,indent=2),encoding='utf8')
text=f'''# 双光栅高阶混叠定量守卫（设计提示，不是验收结果）

路线A不能只追交叉光栅选定+1级。使用冻结光栅接口的切向动量关系，若两色在主echelle上m_sλ_s=m_lλ_l，出射路径相同；其后纯交叉光栅若q_sλ_s=q_lλ_l，也给相同路径。例如主级130/λ={K/130:.6f}nm与主级65/λ={K/65:.6f}nm，分别走交叉光栅+2/+1级，存在完全重合几何路径。

示例交叉光栅300线/mm，m_l=44…65的22组倍频色对均满足传播条件、出射方向差<1e−12；约201–297nm的二级与403–595nm的一级。这是方程验证，不是新增原生整机，不计入Optiland原生射线数。

仅靠几何姿态不能宣称高阶不存在；若采用高阶效率抑制，必须给槽型/材料/偏振/波长模型或可靠数据及残余污染。不预设高阶效率必非零，也不宣称任何单级效率设计都不可能。单块全局长通滤片会删除要测量的UV，不能冒充同时覆盖；可研究额外棱镜打破n(λ)简并、并行分色通道或有充分效率证据的级次抑制。

参数及方程：本任务baseline_snapshot/system_parameters_v3.json及已有主光栅切向动量接口；本轮方程直接数值验证见review/cross_grating_alias_witness_v1.py/json。在线原厂方程检索暂未成功，不以未读取网页作效率证据。本说明来自协调审查的初始设计筛查，不是其他子线程中间状态。
'''
(T/'dispatch/CROSS_GRATING_ALIAS_NOTE_v1.md').write_text(text,encoding='utf8');print(json.dumps({'pairs':len(rows),'example':rows[-1],'max_error':max(x['after_cross_grating_direction_difference'] for x in rows)}))
