from pathlib import Path
import ast,math,json,hashlib,sys
import numpy as np
T=Path(__file__).resolve().parents[1]
source=T/'executor'/sys.argv[1]
out=T/'review'/sys.argv[2]
contract=json.loads((T/'dispatch/frozen_contract_v1.json').read_text(encoding='utf-8'))
mat=json.loads((T/'executor/caf2_source_reference.json').read_text(encoding='utf-8-sig'))
na=.22;eta=.4;naacc=na*math.sqrt(eta)
ns={'math':math,'np':np,'json':json,'NA':na,'CORE':.2,'NAACC':naacc,'ETA':eta,'FIBERS':5,'MAT':mat,'C':contract,'S':contract['scan'],'Q':contract['requirements'],'SRC':contract['source']}
module=ast.parse(source.read_text(encoding='utf-8-sig'))
# Function definitions only: do not execute producer top-level scan or write output.
functions=ast.Module(body=[n for n in module.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))],type_ignores=[])
exec(compile(functions,str(source),'exec'),ns)
checks=[]
def check(name,ok,detail):checks.append({'name':name,'pass':bool(ok),'detail':detail})
check('NA40',abs(ns['na_f'](10)-1/math.sqrt(401))<1e-14,'Source and f-number convention')
order_results=[]
for a in [46,63.4,76]:
 for g in [31.6,54.49,79,120,200]:
  K,science=ns['scientific_orders'](g,a)
  paras=ns['parasitic_orders'](g,a)
  actual={int(r.get('q',r.get('m'))) for r in paras}
  absent=[r['m'] for r in science if r['m'] not in actual]
  amin=math.sin(math.radians(a));true=set()
  for m in range(-1000,1001):
   vals=[m*L*g*1e-6-amin for L in [200,600]]
   if max(min(vals),-1)<=min(max(vals),1):true.add(m)
  order_results.append({'blaze':a,'density':g,'science_count':len(science),'producer_parasitic_count':len(actual),'true_propagating_union_count':len(true),'missing_science':absent,'missing_parasitic':sorted(true-actual),'extra_parasitic':sorted(actual-true)})
check('science_subset_and_all_propagation',all(not r['missing_science'] and not r['missing_parasitic'] and not r['extra_parasitic'] for r in order_results),'Independent propagation union includes m=0; interval linear extrema at200/600nm')
ocs={(g,a):ns['scientific_orders'](g,a) for a in [46,63.4,76] for g in [31.6,54.49,79,120,200]}
pcs={(g,a):ns['parasitic_orders'](g,a) for a in [46,63.4,76] for g in [31.6,54.49,79,120,200]}
samples=[]
for pc in [1,2,3]:
 r=ns['calc']((.45,76,79,10,pc,2,13.5,4096,8192,1,'CaF2_prism'),ocs,pcs)
 keys=['relay_output_NA','relay_sine_invariant_M','pseudo_slit_core_mm','f_col_for_004nm_mm','beam_diameter_mm','camera_focal_length_mm','camera_core_support_mm','same_wavelength_fiber_edge_gap_px']
 samples.append({'pupil_compression':pc,**{k:r.get(k) for k in keys}})
expectedM=naacc*math.sqrt(401)
check('entrance_invariant_independent_of_downstream_pupil_compression',all(abs(s['relay_sine_invariant_M']-expectedM)<1e-12 and abs(s['relay_output_NA']-1/math.sqrt(401))<1e-12 for s in samples),{'expected_M':expectedM,'samples':samples})
if 'grism_map' in ns:
 maps,_=ns['grism_map'](100)
 q={int(x) for x in maps[0]['orders']}
 true={q for q in range(-30,31) if abs(q*200e-6*600)<=1}
 check('cross_normal_600lines_all_orders_at200nm',q==true,{'expected':sorted(true),'actual':sorted(q)})
result={'task_id':contract['task_id'],'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scope':'Independent physical-invariant controls; extracts definitions only; never executes top-level producer scan','checks':checks,'order_checks':order_results,'all_controls_pass':all(r['pass'] for r in checks),'native_trace':False,'instrument_qualified':False}
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'all_controls_pass':result['all_controls_pass'],'checks':[{k:r[k] for k in ['name','pass']} for r in checks],'output':str(out)},ensure_ascii=False))
