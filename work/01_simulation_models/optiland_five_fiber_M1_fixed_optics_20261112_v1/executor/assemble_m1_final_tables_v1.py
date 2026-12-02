import csv,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent

def rd(name):return list(csv.DictReader(open(HERE/name,encoding='utf-8-sig')))
def wr(name,rows):
 with open(HERE/name,'w',newline='',encoding='utf-8-sig') as f:
  z=csv.DictWriter(f,fieldnames=rows[0].keys());z.writeheader();z.writerows(rows)
rawspec=[('M0.1','results_M0p1_all_fiber_union_v1.csv','M0.1 all-fiber union'),('M1 formal','results_footprints_M1_v4.csv','M1_formal'),('M1 virtual','results_footprints_M1_v4.csv','M1_virtual')]
clear={'Echelle':(50.,40.),'Prism entrance':(50.,40.),'Prism exit':(50.,40.),'OAP':(68.,float('nan')),'Fixed CCD':(24.192,48.384)}
coarse=[]
for label,file,key in rawspec:
 data=[r for r in rd(file) if r.get('model',r.get('mode'))==key and (('surface_index' not in r) or int(r['surface_index'])>0)]
 for surf,(cw,ch) in clear.items():
  rr=[r for r in data if r['surface']==surf]
  if not rr:continue
  if label=='M0.1':
   z=rr[0];coarse.append({'surface':surf,'model':label,'clear_width_or_diameter_mm':cw,'clear_height_mm':ch,'sampled_required_width_or_diameter_mm':float(z['required_width_or_diameter_mm']),'sampled_required_height_mm':float(z['required_height_mm']),'width_or_radial_margin_mm':float(z['margin_width_or_radial_mm']),'height_margin_mm':float(z['margin_height_mm']),'union_u_min_mm':z['u_min_mm'],'union_u_max_mm':z['u_max_mm'],'union_v_min_mm':z['v_min_mm'],'union_v_max_mm':z['v_max_mm'],'scope':'all five fibers; old 88 orders x17 anchors; finite sample'});continue
  if surf=='OAP':W=max(float(r['fixed_center_width_required_mm']) for r in rr);H=W;lo=hi=vl=vh=np.nan
  else:
   lo=min(float(r['u_min_mm']) for r in rr);hi=max(float(r['u_max_mm']) for r in rr);vl=min(float(r['v_min_mm']) for r in rr);vh=max(float(r['v_max_mm']) for r in rr);W=2*max(abs(lo),abs(hi));H=2*max(abs(vl),abs(vh))
  coarse.append({'surface':surf,'model':label,'clear_width_or_diameter_mm':cw,'clear_height_mm':ch,'sampled_required_width_or_diameter_mm':W,'sampled_required_height_mm':H,'width_or_radial_margin_mm':cw/2-W/2,'height_margin_mm':ch/2-H/2 if np.isfinite(ch) else np.nan,'union_u_min_mm':lo,'union_u_max_mm':hi,'union_v_min_mm':vl,'union_v_max_mm':vh,'scope':'all five fibers; all 88 orders x 17 wavelength anchors; finite sample'})
wr('results_size_all_fibers_union_v1.csv',coarse)
# Final observed support combines all-band virtual inner rays, independent edge marginal guards, and selected full joint-boundary refinement.
guards=rd('results_boundary_guard_union_v2.csv');local=rd('results_local96_union_v2.csv');combined=[]
for surf,(cw,ch) in clear.items():
 c=[r for r in coarse if r['surface']==surf and r['model']=='M1 virtual'][0];g=[r for r in guards if r['surface']==surf];l=[r for r in local if r['surface']==surf and r['mode']=='virtual']
 candw=[('allband_virtual_32x48',float(c['sampled_required_width_or_diameter_mm']))]
 candh=[('allband_virtual_32x48',float(c['sampled_required_height_mm']))]
 candw += [('marginal_zero_weight_guard',max(float(r['required_width_or_diameter_mm']) for r in g)),('selected_96x96_population',max(float(r['required_width_or_diameter_mm']) for r in l))]
 candh += [('marginal_zero_weight_guard',max(float(r['required_height_mm']) for r in g)),('selected_96x96_population',max(float(r['required_height_mm']) for r in l))]
 aw=max(candw,key=lambda x:x[1]);ah=max(candh,key=lambda x:x[1]);gw=aw[1];gh=ah[1]
 combined.append({'surface':surf,'current_fixed_clear_width_or_diameter_mm':cw,'current_fixed_clear_height_mm':ch,'required_sampled_width_or_diameter_mm':gw,'required_sampled_height_mm':gh,'width_deficit_or_margin_mm':cw-gw,'height_deficit_or_margin_mm':ch-gh if np.isfinite(ch) else np.nan,'width_witness_sampling_tier':aw[0],'height_witness_sampling_tier':ah[0],'scope':'union all five fibers, fixed center and pose; sampled support only; not continuous minimum or mechanical allowance'})
wr('results_size_demand_final_v1.csv',combined)
# Add pilot replay count to execution summary; original first run plus separate preserved rerun.
p=HERE/'results_execution_summary_v1.json';d=json.loads(p.read_text());d['M44_pilot_original_histories']=15360;d['M44_pilot_preservation_rerun_histories']=15360;d['total_native_ray_histories_including_original_and_pilot_preservation_rerun']=25651200;d['count_note']='Unique main full-band formal and virtual populations are 11,489,280 each. Total actual histories also includes M44 test/replay, all-order marginal guards (including extra label-trace calls), selected local 96x96 plus joint boundary rays, and two exact-wavelength coarse 32x48 pairs.';p.write_text(json.dumps(d,indent=2),encoding='utf-8')
meta={'file':'results_size_demand_final_v1.csv','units':'all lengths in mm; counts are native geometric rays or ray-node histories','aperture_coordinates':'fixed original component local axes/center; union over all five fibers','models':{'M0.1':'existing 88-order same-ID source comparator; unchanged hardware geometry','M1 formal':'M=1 physical finite apertures; incoming footprint at each element before that element clips it','M1 virtual':'same optic surfaces, material, pose and spacing with finite apertures disabled; geometric size diagnostic only and excluded from physical power','combined sampled support':'maximum observed across all-band inner samples, marginal zero-weight source/pupil edge guards, and selected 96x96 interior plus joint-edge refinements'},'margin':'positive means sample fits inside present half-aperture; negative means observed sample exceeds it','omissions':'No safety clearance, mount thickness, manufacturing tolerance, continuous-field proof, PSF or resolving-power claim. OAP demand is diameter about fixed offset 50 mm aperture center; not a freely recentered footprint.'}
(HERE/'results_table_units_and_modes_v1.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps({'size_demand':combined,'integrated_per_fiber':d['fiber_band_integrated_CCD_conditional_fraction'],'total_histories':d['total_native_ray_histories_including_original_and_pilot_preservation_rerun']},indent=2))