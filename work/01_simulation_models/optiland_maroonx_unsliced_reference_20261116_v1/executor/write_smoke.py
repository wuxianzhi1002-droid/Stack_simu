from pathlib import Path
p=Path('work/01_simulation_models/optiland_maroonx_unsliced_reference_20261116_v1/executor/smoke_stage_a.py')
p.write_text('''import json,itertools,importlib.util,math
from pathlib import Path
src=Path(__file__).with_name("stage_a_scan_v2.py")
spec=importlib.util.spec_from_file_location("stagea",src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
gs=[31.6,54.49,79,120,200];bl=[46,63.4,76]
cache={(g,b):m.scientific_orders(g,b) for g in gs for b in bl};pcache={(g,b):m.parasitic_orders(g,b) for g in gs for b in bl}
test=[(p,b,g,f,c,fc,px,nx,ny,arms,cd) for p,b,g,f,c,fc,px,nx,ny,arms,cd in [(.45,46,31.6,5,1,2,13.5,4096,4096,1,"CaF2_prism"),(.6,63.4,54.49,8,2,2.8,15,6144,6144,2,"transmission_grating_grism_geometry"),(.8,76,79,10,3,4,13.5,8192,8192,3,"CaF2_prism"),(1.2,46,120,12,1,5.6,15,4096,8192,1,"transmission_grating_grism_geometry"),(.45,63.4,200,5,2,8,13.5,6144,4096,2,"CaF2_prism"),(.6,76,31.6,8,3,2,15,8192,6144,3,"transmission_grating_grism_geometry"),(.8,46,54.49,10,1,2.8,13.5,4096,6144,1,"CaF2_prism"),(1.2,63.4,79,12,2,4,15,6144,8192,2,"transmission_grating_grism_geometry"),(.45,76,120,5,3,5.6,13.5,8192,4096,3,"CaF2_prism"),(.8,63.4,200,8,1,8,15,4096,8192,1,"transmission_grating_grism_geometry")]]
for v in test:
 r=m.calc(v,cache,pcache)
 assert r['candidate_PASS'] is False and r['classification']=='packable_upper_bound'
 assert abs(r['acceptance_fraction_full_source']-.4)<1e-12
 assert r['uniform_circle_geometric_FWHM_600nm_nm']<=.0400000001
 assert r['science_order_count']>0 and r['propagating_grating_order_count']>=r['science_order_count']
 assert r['camera_focal_length_mm']>0 and r['cross_disperser_span_mm']>0
print(json.dumps({'smoke_rows':len(test),'science_order_cache':len(cache),'max_parasitic_count':max(len(x) for x in pcache.values()),'accepted_NA':m.NAACC,'F2_core_px_13p5':.2*(m.NAACC/m.na_f(2))/.0135,'F10_core_mm':.2*(m.NAACC/m.na_f(10))},ensure_ascii=False))
''',encoding='utf-8')
print('smoke script written')
