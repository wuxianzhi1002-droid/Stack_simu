# 可复现只读核算记录

日期：2026-11-05（Asia/Shanghai）。本文件将实际执行的 Python 源码保存于 Markdown，以遵守本任务仅新增 wiki Markdown 的写入范围。没有生成或修改 work 文件，没有调用 COMSOL 求解器。

运行环境、输入哈希、实际输出保存在下方。依赖 Python 3 与 NumPy，无随机采样。输入为现有 MPH 压缩包中的 dmodel.xml、既有光线日志和 CSV。输出仅为本文件末尾的文本记录。

从仓库根目录复现（仅读取，打印到终端，不追加结果）：

```powershell
@'
from pathlib import Path
p=Path("wiki/01_Projects/COMSOL_Echelle_Prism_Diagnosis_20261105/CALCULATION.md")
s=p.read_text(encoding="utf-8").split("```python\n",1)[1].split("\n```",1)[0]
exec(compile(s,str(p),"exec"))
'@ | python -X utf8 -
```

空气折射率只用现有 526 nm 棱镜前方向标定一个常数；因此本计算不能称为独立验证 Edlen 公式。其他波长的残差保留这一近似。玻璃按 SCHOTT 相对折射率计算，绝对玻璃 n=空气 n×相对玻璃 n。候选棱镜按固定入射角（526 nm 最小偏向）进行精确二维 Snell 计算，未在每个波长重新对准。

```python
from pathlib import Path
import sys, json, math, re, zipfile, hashlib, platform
import xml.etree.ElementTree as ET
import numpy as np
ROOT=Path.cwd()
P=ROOT/'work/01_simulation_models/comsol_echelle_prism_20261104_v1/step1_beam_grating_prism'
def unit(x):
 x=np.asarray(x,dtype=float);return x/np.linalg.norm(x)
def angle(a,b):return math.atan2(np.linalg.norm(np.cross(a,b)),np.dot(a,b))
def emit(k,x):print(k+' '+json.dumps(x,ensure_ascii=False,default=lambda v:v.tolist() if isinstance(v,np.ndarray) else float(v)))
def rows(f):return np.array([[float(t) for t in l.split(',')[1:]] for l in (P/f).read_text(encoding='utf-8',errors='replace').splitlines() if l.startswith('RAY,')])
def parsemat(s):return np.array([[float(t) for t in re.findall(r"'([^']*)'",r)] for r in s.split('|')[1:]])
with zipfile.ZipFile(P/'echelle_prism_three_orders_visual_v1.mph') as z:
 xml=ET.fromstring(z.read('dmodel.xml'))
 bases={}
 for e in xml.iter('WorkPlaneFeature'):
  q=next((c for c in e.findall('propertyValue') if c.get('name')=='p:buildwpmatrix'),None)
  if q is not None:
   a=parsemat(q.get('valueMatrix'));bases[e.get('tag')]=(a[:,0],unit(a[:,1]-a[:,0]),unit(a[:,2]-a[:,0]))
 O,T,G=bases['wp4'];N=unit(np.cross(T,G))
 Q,U,V=bases['wppr'];W=unit(np.cross(U,V));k=.21/6
 H1=-U;H2=-unit(U+k*V)
 emit('geometry',dict(grating_origin_mm=O,grating_normal=N,periodicity=-T,groove=G,prism_origin_mm=Q,prism_U=U,prism_V=V,prism_extrusion=W,entry_forward_normal=H1,exit_forward_normal=H2,apex_deg=np.degrees(angle(H1,H2))))
 for tag in ['ray_three','pg_three','r1','r2','r3']:
  nodes=[n for n in xml.iter() if n.get('tag')==tag and n.tag in ['DatasetFeature','ResultFeature']]
  for n in nodes:emit('dataset_plot_'+tag,[q.attrib for q in n.findall('propertyValue') if q.get('name') in ['p:solution','p:data','p:looplevel']])
 sol=next(n for n in xml.iter('SolverSequence') if n.get('tag')=='sol2')
 emit('sol2_parameter_lists',[e.text for e in sol.find('SolutionInfo').findall('pLists')])
# Actual arrays are exported from the saved COMSOL parametric solution; units are nm and mm.
a=rows('evaluate_three_orders_v1_stdout.log');ctrl=rows('evaluate_three_orders_control_stdout.log')
assert a.shape==(819,12) and ctrl.shape==(9,12) and np.isfinite(a).all()
ref=a[(a[:,0]==2)&(a[:,1]==1)][0]
S=unit(ref[9:12]-ref[6:9]);C=unit(np.array([-S[2],0,S[0]]));M=unit(np.cross(S,C))
if M[1]<0:M=-M
# n_air is inferred ONLY from the existing pre-prism m=68,526nm ray and tangential grating equation.
# It is an explicit calibration of the air model, not an independent verification of Edlen.
before=np.array([.3420127123977659,.009180628598872753,-.9396504778995499])
si=np.array([0.,0.,1.]);na=68*526/(20000*np.dot(si-before,T))
emit('air_reference_calibration',dict(n_air_526=na,source='analyze_prism_directions_stdout.log:8'))
BK=([1.03961212,.231792344,1.01046945],[.00600069867,.0200179144,103.560653])
SF=([1.73759695,.313747346,1.898781010],[.013188707,.0623068142,155.236290])
def glass(l,coeff=BK):
 x=(l/1000)**2;b,c=coeff;return math.sqrt(1+sum(bi*x/(x-ci) for bi,ci in zip(b,c)))
def grating(l,m,air=na):
 t=si-np.dot(si,N)*N-m*l/(air*20000)*T
 assert np.dot(t,t)<1
 return unit(t+math.sqrt(1-np.dot(t,t))*N)
def refract(s,h,n1,n2):
 assert np.dot(s,h)>0
 t=(s-np.dot(s,h)*h)*(n1/n2);v=1-np.dot(t,t)
 if v<0:raise ValueError('total internal reflection')
 return unit(t+math.sqrt(v)*h)
def hit(p,s,h,point):return p+s*np.dot(point-p,h)/np.dot(s,h)
def coords(p):return np.array([np.dot(p-Q,x) for x in [U,V,W]])
def inside(p,tol=1e-7):
 u,v,w=coords(p);return u<=-35+tol and u+k*v>=-40.105-tol and -3-tol<=v<=3+tol and -tol<=w<=40+tol
# Explicit convex clipping detects whether the input segment hits the prism before the grating.
def incident_intersection(p,s,maxdist):
 q=coords(p);d=np.array([np.dot(s,x) for x in [U,V,W]])
 A=np.array([[1,0,0],[-1,-k,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])
 b=np.array([-35,40.105,3,3,40,0]);lo,hi=0.,maxdist
 for aa,bb in zip(A,b):
  v=bb-np.dot(aa,q);dd=np.dot(aa,d)
  if abs(dd)<1e-13:
   if v<0:return False
  elif dd>0:hi=min(hi,v/dd)
  else:lo=max(lo,v/dd)
 return lo<=hi and hi>=0
# Frozen index control changes ONLY prism n in this independent two-interface calculation.
results=[];allhits=[];errors=[];n1errors=[];orig=[]
for r in a:
 m=int(r[0])+66;l=r[2];p=r[3:6];pg=hit(p,si,N,O);di=grating(l,m)
 pin=hit(pg,di,H1,Q-35*U);ng=glass(l);dg=refract(di,H1,na,na*ng)
 pout=hit(pin,dg,H2,Q-40.105*U);do=refract(dg,H2,na*ng,na)
 actual=unit(r[9:12]-r[6:9]);errors.append(angle(actual,do))
 pred=hit(pout,do,S,ref[9:12]);measured=hit(r[9:12],actual,S,ref[9:12]);orig.append((np.dot(measured-ref[9:12],M),np.dot(measured-ref[9:12],C)))
 allhits.append((not incident_intersection(p,si,np.linalg.norm(pg-p)),inside(pin),inside(pout),abs(np.dot(pg-O,T))<=25+1e-7 and abs(np.dot(pg-O,G))<=12.5+1e-7))
 if int(r[1])==1:
  fixed=refract(refract(di,H1,na,na*glass(526)),H2,na*glass(526),na)
  results.append(dict(order=m,lambda_nm=l,n_relative=ng,source_mm=p,grating_hit_mm=pg,entry_mm=pin,exit_mm=pout,entry_local=coords(pin),exit_local=coords(pout),incoming=di,outgoing_actual=actual,outgoing_snell=do,snell_error_urad=angle(actual,do)*1e6,cross_angle_urad=math.atan2(np.dot(actual,C),np.dot(actual,S))*1e6,main_angle_urad=math.atan2(np.dot(actual,M),np.dot(actual,S))*1e6,cross_plane_um=np.dot(measured-ref[9:12],C)*1000,plane_error_um=np.linalg.norm(pred-measured)*1000,frozen_index_direction=fixed))
for r in ctrl:
 l=r[2];m=int(r[0])+66;di=grating(l,m)
 out=refract(refract(di,H1,na,1.),H2,1.,na)
 n1errors.append(angle(out,unit(r[9:12]-r[6:9])))
emit('basis',dict(plane_point_mm=ref[9:12],S=S,C=C,M=M,orthogonality=[np.dot(S,C),np.dot(S,M),np.dot(C,M)]))
emit('counts',dict(rays=len(a),path_checks_columns=['no_prism_before_grating','entry_in_face','exit_in_face','grating_in_aperture'],passed=np.sum(allhits,axis=0),max_direction_error_urad=max(errors)*1e6,max_n1_control_direction_error_urad=max(n1errors)*1e6))
emit('chief_centers',results)
cs=[r for r in results]
for x,y in zip(cs,cs[1:]):
 emit('center_pair',dict(orders=[x['order'],y['order']],delta_cross_urad=x['cross_angle_urad']-y['cross_angle_urad'],full_angle_urad=angle(x['outgoing_actual'],y['outgoing_actual'])*1e6,delta_plane_um=x['cross_plane_um']-y['cross_plane_um'],frozen_index_angle_urad=angle(x['frozen_index_direction'],y['frozen_index_direction'])*1e6))
# Fully independent local main axis from d(s_out)/d(lambda), projected on the reference tangent plane.
dl=.001
z=[]
for l in [526-dl,526+dl]:
 di=grating(l,68);ng=glass(l);z.append(refract(refract(di,H1,na,na*ng),H2,na*ng,na))
D=z[1]-z[0];D=unit(D-np.dot(D,S)*S)
if np.dot(D,M)<0:D=-D
CD=unit(np.cross(D,S))
if np.dot(CD,C)<0:CD=-CD
emit('local_main_axis_check',dict(derivative_main=D,derivative_cross=CD,main_rotation_deg=np.degrees(angle(D,M)),center_cross_urad=[math.atan2(np.dot(r['outgoing_actual'],CD),np.dot(r['outgoing_actual'],S))*1e6 for r in cs]))
# Recompute projection and compare with delivered CSV and full sampled widths.
import csv
with (P/'three_orders_plane_rays_v1.csv').open(encoding='utf-8',newline='') as f:stored=list(csv.DictReader(f))
err=max(np.linalg.norm(np.array(v)-np.array([float(w['main_mm']),float(w['cross_mm'])])) for v,w in zip(orig,stored))
emit('projection_check',dict(max_csv_difference_mm=err,widths_mm=[float(np.ptp(np.array(orig)[(a[:,0]==o)&np.isclose(a[:,2],526*68/(o+66),atol=1e-7,rtol=0),1])) for o in [1,2,3]],common_bend_deg=np.degrees(angle(before,S))))
# Candidate single prisms: each has fixed i0 set for minimum deviation at 526nm.
# Same input direction across center wavelengths isolates cross dispersion; air/glass ratio n_relative.
# These are angular designs, no geometry placement, clipping, COMSOL rerun or throughput claim.
for name,co,apex in [('BK7',BK,2.004534),('BK7',BK,30),('BK7',BK,45),('BK7',BK,60),('N-SF11',SF,30),('N-SF11',SF,45),('N-SF11',SF,60)]:
 A=math.radians(apex);n0=glass(526,co);i=math.asin(n0*math.sin(A/2));ds=[];inside_exit=[]
 for l in [526*68/67,526,526*68/69]:
  n=glass(l,co);r1=math.asin(math.sin(i)/n);r2=A-r1;e=math.asin(n*math.sin(r2));ds.append(i+e-A);inside_exit.append(math.degrees(r2))
 emit('candidate',dict(material=name,apex_deg=apex,fixed_incidence_deg=math.degrees(i),center_deviation_deg=math.degrees(ds[1]),adjacent_urad=[abs(ds[0]-ds[1])*1e6,abs(ds[1]-ds[2])*1e6],exit_internal_deg=inside_exit,critical_526_deg=math.degrees(math.asin(1/n0)),image_scale_um_per_100mm=[abs(ds[0]-ds[1])*1e5,abs(ds[1]-ds[2])*1e5]))
emit('environment',dict(python=sys.version,numpy=np.__version__,platform=platform.platform(),seed='none'))
for f in ['echelle_prism_three_orders_visual_v1.mph','echelle_prism_three_orders_n1_control.mph','BuildBeamGratingPrismV3.java','RunThreeOrdersV1.java','EvaluateThreeOrdersV1.java','evaluate_three_orders_v1_stdout.log','three_orders_plane_rays_v1.csv','analyze_prism_directions_stdout.log']:
 emit('sha256',dict(path=str((P/f).relative_to(ROOT)),sha256=hashlib.sha256((P/f).read_bytes()).hexdigest()))

```

## 实际运行输出

```text
geometry {"grating_origin_mm": [0.0, 0.0, 200.0], "grating_normal": [0.07357911053142709, -0.9057907851659375, -0.4172878718605162], "periodicity": [0.15728891919156707, 0.42372520990433704, -0.8920297878384298], "groove": [-0.9848077530122076, -1.04713468441925e-17, -0.17364817766693363], "prism_origin_mm": [-2.1265768495757766e-16, 20.0, 200.0], "prism_U": [-0.3420201433256705, 0.0, 0.9396926207859078], "prism_V": [-0.9396926207859082, 0.0, -0.3420201433256693], "prism_extrusion": [-0.0, -1.0, 0.0], "entry_forward_normal": [0.3420201433256705, -0.0, -0.9396926207859078], "exit_forward_normal": [0.3746799638140915, -0.0, -0.9271542076247462], "apex_deg": 2.004534032105904}
dataset_plot_ray_three [{"T": "30", "value": "none", "name": "p:solution", "Reference": "/sol/sol2", "ReferenceContainerList": "/sol", "CompositeIndex": "1"}]
dataset_plot_pg_three [{"T": "30", "value": "none", "name": "p:data", "Reference": "/result/dataset/ray_three", "ReferenceContainerList": "/result/dataset", "CompositeIndex": "1"}, {"T": "30", "valueMatrix": "1|2,'last','3'", "name": "p:looplevel"}]
dataset_plot_r1 [{"T": "30", "value": "parent", "name": "p:data", "Reference": "/result/dataset/ray_three", "ReferenceContainerList": "/result/dataset", "CompositeIndex": "1"}, {"T": "30", "valueMatrix": "1|2,'last','1'", "name": "p:looplevel"}]
dataset_plot_r2 [{"T": "30", "value": "parent", "name": "p:data", "Reference": "/result/dataset/ray_three", "ReferenceContainerList": "/result/dataset", "CompositeIndex": "1"}, {"T": "30", "valueMatrix": "1|2,'last','2'", "name": "p:looplevel"}]
dataset_plot_r3 [{"T": "30", "value": "parent", "name": "p:data", "Reference": "/result/dataset/ray_three", "ReferenceContainerList": "/result/dataset", "CompositeIndex": "1"}, {"T": "30", "valueMatrix": "1|2,'last','3'", "name": "p:looplevel"}]
sol2_parameter_lists ["0.0,1.6678204759907604E-11,3.335640951981521E-11,5.0034614279722803E-11,6.671281903963042E-11,8.339102379953802E-11,1.0006922855944561E-10,1.1674743331935323E-10,1.3342563807926083E-10,1.501038428391684E-10,1.6678204759907604E-10,1.8346025235898364E-10,2.0013845711889121E-10,2.1681666187879884E-10,2.3349486663870647E-10,2.5017307139861404E-10,2.6685127615852167E-10,2.8352948091842924E-10,3.002076856783368E-10,3.1688589043824445E-10,3.3356409519815207E-10,3.5024229995805965E-10,3.669205047179673E-10,3.8359870947787485E-10,4.0027691423778243E-10,4.1695511899769005E-10,4.336333237575977E-10,4.503115285175053E-10,4.669897332774129E-10,4.836679380373204E-10,5.003461427972281E-10,5.170243475571357E-10,5.337025523170433E-10,5.503807570769509E-10,5.670589618368585E-10,5.837371665967662E-10,6.004153713566736E-10,6.170935761165813E-10,6.337717808764889E-10,6.504499856363965E-10,6.671281903963041E-10", "67.0,68.0,69.0"]
air_reference_calibration {"n_air_526": 1.0002735718327223, "source": "analyze_prism_directions_stdout.log:8"}
basis {"plane_point_mm": [48.536496983, 1.336199997, 60.946704353], "S": [0.3248541143034023, 0.009180628594313742, -0.9457195781407749], "C": [0.9457594351470179, 0.0, 0.32486780516141256], "M": [-0.0029824906614368102, 0.9999578571412964, 0.008682666113652726], "orthogonality": [0.0, 0.0, -4.336808689942018e-19]}
counts {"rays": 819, "path_checks_columns": ["no_prism_before_grating", "entry_in_face", "exit_in_face", "grating_in_aperture"], "passed": [819, 819, 819, 819], "max_direction_error_urad": 0.8438800382327196, "max_n1_control_direction_error_urad": 9.543314779498104}
chief_centers [{"order": 67, "lambda_nm": 533.850746269, "n_relative": 1.5193705997550095, "source_mm": [0.0, 0.0, 150.0], "grating_hit_mm": [0.0, 0.0, 200.0], "entry_mm": [11.970949424283166, 0.3213355430647219, 167.1108472296883], "exit_mm": [13.716982305734378, 0.3521824431000476, 162.31373431555522], "entry_local": [-34.99999999999999, -0.0002600934383618636, 19.678664456935277], "exit_local": [-40.10499002285289, -0.00028506134641048675, 19.647817556899952], "incoming": [0.3420127123977629, 0.00918062860164115, -0.939650477899524], "outgoing_actual": [0.32486868340101943, 0.009181358997221828, -0.9457145664481711], "outgoing_snell": [0.32486859119670286, 0.009180628601641153, -0.9457146052125601], "snell_error_urad": 0.737212329063822, "cross_angle_urad": 15.406999109960053, "main_angle_urad": 0.7304347828599126, "cross_plane_um": 1.6514504912204329, "plane_error_um": 0.10690902101344851, "frozen_index_direction": [0.3248540207849845, 0.00918062860164115, -0.9457196102642198]}, {"order": 68, "lambda_nm": 526.0, "n_relative": 1.5198104126171559, "source_mm": [0.0, 0.0, 150.0], "grating_hit_mm": [0.0, 0.0, 200.0], "entry_mm": [11.970949424283015, 0.32133554296782735, 167.11084722968823], "exit_mm": [13.716982299030828, 0.3521735159881609, 162.3137343128462], "entry_local": [-34.99999999999999, -0.0002600934382019915, 19.678664457032173], "exit_local": [-40.104990023105785, -0.0002850541205976498, 19.64782648401184], "incoming": [0.34201271239776737, 0.009180628598873086, -0.9396504778995496], "outgoing_actual": [0.3248541143034023, 0.009180628594313742, -0.9457195781407749], "outgoing_snell": [0.3248540207849891, 0.009180628598873088, -0.945719610264245], "snell_error_urad": 0.09888180295724502, "cross_angle_urad": 0.0, "main_angle_urad": 0.0, "cross_plane_um": 0.0, "plane_error_um": 0.010599626988696478, "frozen_index_direction": [0.3248540207849891, 0.009180628598873088, -0.945719610264245]}, {"order": 69, "lambda_nm": 518.376811594, "n_relative": 1.5202562212524113, "source_mm": [0.0, 0.0, 150.0], "grating_hit_mm": [0.0, 0.0, 200.0], "entry_mm": [11.97094942428293, 0.32133554290881056, 167.1108472296882], "exit_mm": [13.716982292239923, 0.352164472491481, 162.3137343101019], "entry_local": [-34.99999999999999, -0.00026009343810962093, 19.67866445709119], "exit_local": [-40.10499002336197, -0.0002850468006236895, 19.64783552750852], "incoming": [0.3420127123977701, 0.009180628597187102, -0.9396504778995649], "outgoing_actual": [0.32483934653678614, 0.009179885894648299, -0.945724657940415], "outgoing_snell": [0.3248392516506007, 0.009180628597187103, -0.9457246833226033], "snell_error_urad": 0.7491693432233236, "cross_angle_urad": -15.617017973674391, "main_angle_urad": -0.7427298442234439, "cross_plane_um": -1.6739654473641676, "plane_error_um": 0.10854418388553136, "frozen_index_direction": [0.32485402078499215, 0.009180628597187102, -0.9457196102642603]}]
center_pair {"orders": [67, 68], "delta_cross_urad": 15.406999109960053, "full_angle_urad": 15.424304086263819, "delta_plane_um": 1.6514504912204329, "frozen_index_angle_urad": 2.768181462515596e-06}
center_pair {"orders": [68, 69], "delta_cross_urad": 15.617017973674391, "full_angle_urad": 15.634669744204134, "delta_plane_um": 1.6739654473641676, "frozen_index_angle_urad": 1.6860592963318544e-06}
local_main_axis_check {"derivative_main": [-0.0014806542699288478, 0.9999565963776357, 0.009198533784646848], "derivative_cross": [0.9457629788076318, -0.0015878978139719276, 0.3248536077950304], "main_rotation_deg": 0.09098371558883539, "center_cross_urad": [15.40581977977113, -1.1102230246251568e-10, -15.615818854703752]}
projection_check {"max_csv_difference_mm": 0.0, "widths_mm": [1.8666063895693779, 1.8666047335412472, 1.8666030559003821], "common_bend_deg": 1.042815629057371}
candidate {"material": "BK7", "apex_deg": 2.004534, "fixed_incidence_deg": 1.5233576087063365, "center_deviation_deg": 1.0421812174126732, "adjacent_urad": [15.391821609311851, 15.601656505354056], "exit_internal_deg": [1.0019768437302778, 1.002267, 1.002560940480746], "critical_526_deg": 41.14575439312218, "image_scale_um_per_100mm": [1.539182160931185, 1.5601656505354056]}
candidate {"material": "BK7", "apex_deg": 30, "fixed_incidence_deg": 23.16347387380366, "center_deviation_deg": 16.32694774760732, "adjacent_urad": [247.6153945455417, 251.012548424856], "exit_internal_deg": [14.995555900172677, 14.999999999999998, 15.004501965895285], "critical_526_deg": 41.14575439312218, "image_scale_um_per_100mm": [24.76153945455417, 25.1012548424856]}
candidate {"material": "BK7", "apex_deg": 45, "fixed_incidence_deg": 35.563598261434656, "center_deviation_deg": 26.12719652286931, "adjacent_urad": [413.75415967825904, 419.4986614809437], "exit_internal_deg": [22.49312991768411, 22.500000000000004, 22.50695933448399], "critical_526_deg": 41.14575439312218, "image_scale_um_per_100mm": [41.3754159678259, 41.94986614809437]}
candidate {"material": "BK7", "apex_deg": 60, "fixed_incidence_deg": 49.455841799168795, "center_deviation_deg": 38.911683598337596, "adjacent_urad": [676.3651809214011, 686.0653247315885], "exit_internal_deg": [29.990423933161313, 29.999999999999996, 30.009700016431854], "critical_526_deg": 41.14575439312218, "image_scale_um_per_100mm": [67.63651809214011, 68.60653247315884]}
candidate {"material": "N-SF11", "apex_deg": 30, "fixed_incidence_deg": 27.702152145914333, "center_deviation_deg": 25.404304291828666, "adjacent_urad": [1004.74416738916, 1029.1493825295152], "exit_internal_deg": [14.985293063038712, 14.999999999999998, 15.015026994216374], "critical_526_deg": 33.831293734942214, "image_scale_um_per_100mm": [100.47441673891599, 102.9149382529515]}
candidate {"material": "N-SF11", "apex_deg": 45, "fixed_incidence_deg": 43.42094833461059, "center_deviation_deg": 41.84189666922118, "adjacent_urad": [1809.9242402267457, 1855.9351666476155], "exit_internal_deg": [22.477263958259716, 22.5, 22.523228586577563], "critical_526_deg": 33.831293734942214, "image_scale_um_per_100mm": [180.99242402267458, 185.59351666476152]}
candidate {"material": "N-SF11", "apex_deg": 60, "fixed_incidence_deg": 63.905541524875815, "center_deviation_deg": 67.81108304975163, "adjacent_urad": [3893.117923609246, 4016.8524707184793], "exit_internal_deg": [29.96830698276563, 29.999999999999996, 30.03237453086139], "critical_526_deg": 33.831293734942214, "image_scale_um_per_100mm": [389.31179236092464, 401.6852470718479]}
environment {"python": "3.12.4 | packaged by Anaconda, Inc. | (main, Jun 18 2024, 15:03:56) [MSC v.1929 64 bit (AMD64)]", "numpy": "1.26.4", "platform": "Windows-11-10.0.26100-SP0", "seed": "none"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\echelle_prism_three_orders_visual_v1.mph", "sha256": "c364f5faf9a118b065690ffa0e4d13f9e1e10e542e8fa0da476be67881feacd1"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\echelle_prism_three_orders_n1_control.mph", "sha256": "d6af8f1252ae3f0fb889cd18519f43058091b9b4402564fa1f278c5ab88c44c2"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\BuildBeamGratingPrismV3.java", "sha256": "4076683c034a1905b928a0f42a27fb5e9f9bf1658ac8f92e165a8ccfb7ba8c24"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\RunThreeOrdersV1.java", "sha256": "e716cdfa26b7e5b2f7cb714d6ed8f460acb10fc3053001532fd5a9ab70dda056"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\EvaluateThreeOrdersV1.java", "sha256": "9bc093a119ce753342017157d8b3ec1aae967c1743797f3ef9ce0b5715cbfefb"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\evaluate_three_orders_v1_stdout.log", "sha256": "1fb7e82b4f3df7bf309bc1e0aa6b66a1924eac6b1608f54f528101ecb316eb8f"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\three_orders_plane_rays_v1.csv", "sha256": "f6af7d7e41241dd9bf1e62e0ded3c4451d943249b90bd4f9f194791dd90b8b5e"}
sha256 {"path": "work\\01_simulation_models\\comsol_echelle_prism_20261104_v1\\step1_beam_grating_prism\\analyze_prism_directions_stdout.log", "sha256": "316cc45ad9da76aced164648e72ee78826964806ea6341a4a647de99a14d0834"}
```

## 版本说明

本初稿的恒定空气与真空 n=1 近似已由 CALCULATION_V2.md 的官方 Edlen1953 与材料参考空气换算替代。诊断定量结论以 V2 为准。初稿保留，不作为最终验证。
