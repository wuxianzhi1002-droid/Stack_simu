from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/smoke_core_v3.py')
p.write_text('''import importlib.util,math,json
from pathlib import Path
E=Path(__file__).parent
s=importlib.util.spec_from_file_location("c",E/"stage_a_core_v3.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
OC={(g,b):m.orders(g,b) for g in m.S['echelle_lines_per_mm'] for b in m.S['blaze_deg']}
# F/10 input relay is invariant to downstream compression; test three values via same tuple.
sm=[]
for pc in (1,2,3):
 v=(.45,76,79,10,pc,2,13.5,4096,8192,1,'CaF2_prism')
 # map focus needed for this geometry
 r0=m.calc(v,OC,{})
 F=r0['camera_focal_length_mm']; MP={('CaF2_prism',round(F,9)):m.cross_map('CaF2_prism',F)}
 r=m.calc(v,OC,MP);sm.append(r)
assert max(x['input_relay_magnification'] for x in sm)-min(x['input_relay_magnification'] for x in sm)<1e-12
assert all(abs(x['input_relay_magnification']-m.NAACC/m.na_f(10))<1e-12 for x in sm)
assert all(abs(x['pseudo_slit_core_full_support_mm']-.5572561350043623)<1e-12 for x in sm)
# F/2 camera support invariant expected 8.499 px at 13.5um.
assert abs(.2*(m.NAACC/m.na_f(2))/.0135-8.499108320856788)<1e-12
# Full science orders are a subset of propagating q for all 15 configurations.
for (g,b),(K,science,prop) in OC.items():
 q={x['q'] for x in prop};assert all(x['m'] in q for x in science)
 for o in science:
  for L in (o['lambda_min_nm'],o['lambda_max_nm']):assert abs(o['m']*L*1e-6*g-2*math.sin(math.radians(b)))<=1+1e-10
# Full fixed-geometry mappings agree with root controls at endpoints after chief-axis normalization.
ref=json.loads((m.ROOT/'review/prism_grism_reference_controls_v1.json').read_text(encoding='utf-8'))
for model,kind in zip(ref['models'],['CaF2_prism','surface_grating_CaF2_grism']):
 cfg=model['geometry'];F=1000.;mp,_=m.cross_map(kind,F)
 for idx,L in [(0,200),(200,400),(400,600)]:
  expected=model['rows'][idx]['science_camera_y_over_f']*F
  got=mp[idx]['camera_y_mm'] if kind=='CaF2_prism' else mp[idx]['orders']['-1']['camera_y_mm']
  assert abs(got-expected)<1e-7,(kind,L,got,expected)
# Bare transmission q propagating at 200nm are +/-1..8; grism q orders are explicitly enumerated.
assert len(ref['models'][1]['rows'][0]['all_propagating_q'])==17
assert all('0' in x['orders'] for x in m.cross_map('surface_grating_CaF2_grism',100)[0])
print(json.dumps({'smoke':'PASS','rows':10,'input_relay_M_pc123':[x['input_relay_magnification'] for x in sm],'F10_core_mm':sm[0]['pseudo_slit_core_full_support_mm'],'F2_pixels_13p5':.2*(m.NAACC/m.na_f(2))/.0135,'order_cache_pairs':len(OC),'root_controls':ref['all_controls_pass'],'check_count':ref['controls_count']},ensure_ascii=False))
''',encoding='utf-8')
print('smoke saved')
