from pathlib import Path
import math,json,hashlib
T=Path(__file__).resolve().parents[1]
MATERIAL=Path.cwd()/'work/01_simulation_models/optiland_three_routes_20261114_v1/mother/executor/upstream/paper/material_caf2_2014.json'
mat=json.loads(MATERIAL.read_text(encoding='utf-8'))
def index(L):
 w2=(L/1000)**2
 return math.sqrt(1+sum(a*w2/(w2-b) for a,b in zip(mat['A'],mat['B_um2'])))
def map_one(L,Adeg,ideg,g,q,n=None):
 n=index(L) if n is None else n
 A=math.radians(Adeg);i=math.radians(ideg)
 r1=math.asin(math.sin(i)/n);r2=A-r1
 s=n*math.sin(r2)+q*L*1e-6*g
 return None if abs(s)>1 else i+math.asin(s)-A
models=[{'name':'CaF2_prism','apex_deg':60,'incidence_deg':30,'surface_grating_lines_mm':0,'science_q':0},{'name':'surface_grating_CaF2_grism','apex_deg':30,'incidence_deg':15,'surface_grating_lines_mm':600,'science_q':-1}]
allrows=[];checks=[]
for cfg in models:
 A=cfg['apex_deg'];i=cfg['incidence_deg'];g=cfg['surface_grating_lines_mm'];q=cfg['science_q']
 ref=map_one(400,A,i,g,q)
 rows=[]
 for L in range(200,601):
  n=index(L);r2=math.radians(A)-math.asin(math.sin(math.radians(i))/n)
  s0=n*math.sin(r2)
  if g:
   u=L*1e-6*g
   qs=list(range(math.ceil((-1-s0)/u),math.floor((1-s0)/u)+1))
   brute=[k for k in range(-100,101) if abs(s0+k*u)<=1]
   checks.append(qs==brute)
  else:qs=[0]
  delta=map_one(L,A,i,g,q)
  rows.append({'lambda_nm':L,'index':n,'relative_n2_environment':'n_out=1 in the tabulated relative-index reference','science_q':q,'science_deviation_rad':delta,'science_camera_y_over_f':None if delta is None else math.tan(delta-ref),'all_propagating_q':qs,'q0_is_retained':0 in qs})
 allrows.append({'geometry':cfg,'reference_deviation_400nm_rad':ref,'rows':rows})
# Physical limiting controls, independent from producer methods.
checks.extend(abs(map_one(400,A,i,0,0,n=1.0))<1e-14 for A,i in [(20,10),(30,15),(60,30)])
checks.extend(abs(map_one(L,30,15,0,-1)-map_one(L,30,15,0,0))<1e-14 for L in [200,400,600])
referr=[]
for L,n in mat['reference_points']:referr.append(abs(index(L)-n))
result={'scope':'Independent exact scalar chief-ray Snell plus surface grating tangential momentum controls, not native 3D optics, aperture/camera/PSF or full-fiber proof','task_id':'TASK_OPTILAND_MAROONX_UNSLICED_20261116_01','material_source':str(MATERIAL),'material_sha256':hashlib.sha256(MATERIAL.read_bytes()).hexdigest(),'primary_source_live_rechecked':'https://www.sydor.com/wp-content/uploads/Corning-Calcium-Fluoride-CaF2.pdf; 2014 Corning20C coefficient table page3, accessed2026-11-16','material_reference_max_abs_error':max(referr),'all_controls_pass':all(checks),'controls_count':len(checks),'models':allrows,'efficiency':'unknown; per-order geometric branches must not be summed as physical power'}
(T/'review/prism_grism_reference_controls_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'all_controls_pass':all(checks),'controls':len(checks),'material_reference_max_abs_error':max(referr),'maps':[{'name':v['geometry']['name'],'ends':[v['rows'][i] for i in [0,200,400]]} for v in allrows]},ensure_ascii=False))
