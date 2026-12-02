"""Audit Optiland trace results and draw shared 400 nm planar geometry."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'optiland_audit_01';O.mkdir(parents=True,exist_ok=False)
d=json.loads((R/'optiland_michelson_02/report.json').read_text(encoding='utf8'));run=d['runs'];rows=[]
for xy in [(0.,0.),(-.25,0.),(.25,0.),(0.,-.25),(0.,.25)]:
 for direction in [(0.,0.),(.002,0.),(0.,.002)]:
  key=lambda arm,m:f'{xy}_{direction}_{arm}_{m:+.3f}mm'
  a=run[key('reflected',0)][-1];b=run[key('transmitted',0)][-1];plus=run[key('transmitted',4.)][-1];minus=run[key('transmitted',-4.)][-1]
  rows.append({'input_xy_mm':xy,'input_direction_xy':direction,'p1_position_difference_mm':float(np.linalg.norm(np.array(a['xyz_mm'])-b['xyz_mm'])),'p1_direction_difference':float(np.linalg.norm(np.array(a['direction'])-b['direction'])),'opd_zero_mm':b['opd_mm']-a['opd_mm'],'opd_plus_4mm':plus['opd_mm']-b['opd_mm'],'opd_minus_4mm':minus['opd_mm']-b['opd_mm']})
r={'scope':'Optiland 400 nm, 3 directions and 5 starting positions; physical glass planes but ideal geometry only. Not wavefront overlap, coherence, actual source, five fiber mapping or fullband.','rows':rows,'max_output_position_difference_mm':max(q['p1_position_difference_mm'] for q in rows),'max_direction_difference':max(q['p1_direction_difference'] for q in rows),'max_abs_zero_opd_mm':max(abs(q['opd_zero_mm']) for q in rows),'max_scan_opd_deviation_from_8_mm':max(abs(abs(q[k])-8) for q in rows for k in ['opd_plus_4mm','opd_minus_4mm'])}
(O/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
fig,ax=plt.subplots(figsize=(8,7));keys=[f'{(0.,0.)}_{(0.,0.)}_{arm}_{0.:+.3f}mm' for arm in ['reflected','transmitted']]
for key,color in zip(keys,['tab:blue','tab:orange']):
 points=[(0,0,-100)]+[v['xyz_mm'] for v in run[key]];points=np.array(points);ax.plot(points[:,0],points[:,2],'-o',markersize=3,label=key.split('_')[-2],color=color)
ax.plot([-24,24],[-24,24],color='black',lw=3,label='BS front (schematic extent)');ax.plot([82,118],[-18,18],color='gray',lw=2,label='compensator front (schematic extent)');ax.set(xlabel='x / mm',ylabel='z / mm',title='Optiland central rays: geometry control');ax.set_aspect('equal');ax.grid();ax.legend();fig.tight_layout();fig.savefig(O/'layout2d.png',dpi=150)
fig=plt.figure(figsize=(8,7));ax=fig.add_subplot(111,projection='3d')
for key,color in zip(keys,['tab:blue','tab:orange']):
 pts=np.array([(0,0,-100)]+[v['xyz_mm'] for v in run[key]]);ax.plot(pts[:,0],pts[:,1],pts[:,2],'-o',color=color,markersize=3)
ax.set(xlabel='x / mm',ylabel='y / mm',zlabel='z / mm',title='Optiland central rays: planar configuration');fig.tight_layout();fig.savefig(O/'layout3d.png',dpi=150)
print(json.dumps({k:v for k,v in r.items() if k!='rows'},indent=2))
