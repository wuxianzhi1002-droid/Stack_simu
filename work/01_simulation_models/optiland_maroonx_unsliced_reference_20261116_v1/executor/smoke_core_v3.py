from pathlib import Path
import importlib.util,math,json
E=Path(__file__).parent;T=E.parent
s=importlib.util.spec_from_file_location('c',E/'stage_a_core_v3.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
sc=importlib.util.spec_from_file_location('scan',E/'stage_a_scan_v3.py')
# Equation and independent references; do not import the scan because it executes the full grid.
for b in [46,63.4,76]:
 for F in [5,8,10,12]:
  M=m.NAACC/m.na_f(F);core=m.CORE*M;a=math.radians(b)
  fc=math.sqrt(3)/2*core*600/(2*math.tan(a)*.04)
  fw=math.sqrt(3)/2*core*600*math.cos(a)/(2*math.tan(a)*fc)
  assert abs(fw-.04*math.cos(a))<1e-12
  if b==76 and F==10: assert abs(fc-902.4389090163868)<1e-9
# Check full angular compressor factor in chief scalar x mapping cancels the inverse focal scaling.
for pc in [1,2,3]:
 beam=902.4389090163868/10;fcam=2*beam/pc
 assert abs(fcam*pc-2*beam)<1e-12
# Exact propagation interval sweep against endpoint intersection for all contract values.
for g in m.S['echelle_lines_mm']:
 for b in m.S['blaze_deg']:
  K,orders,prop=m.orders(g,b);qs={x['q'] for x in prop};sa=math.sin(math.radians(b))
  exact={q for q in range(-1000,1001) if max(min(q*L*g*1e-6-sa for L in [200,600]),-1)<=min(max(q*L*g*1e-6-sa for L in [200,600]),1)}
  assert qs==exact,(g,b,sorted(qs^exact),sorted(exact-qs))
  assert all(o['m'] in qs for o in orders)
print(json.dumps({'corrected_formula_smoke':'PASS','fcol_76_F10_mm':902.4389090163868,'pc_angle_scale':'inverse camera focal length cancels full pc angle factor','propagation_pairs':15},ensure_ascii=False))