"""Layout overview from recorded component centers; not a ray-clearance proof."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[3];R=ROOT/'work/04_results_and_datasets/michelson_5roi_20261124_v1';O=R/'goal1_layout_figure_01'
if O.exists():raise FileExistsError(O)
g=json.loads((R/'unified_geometry_02/geometry.json').read_text());f=json.loads((R/'folded_layout_02/layout.json').read_text());p=json.loads((R/'folded_plate_mapping_02/mapping.json').read_text());O.mkdir();fig=plt.figure(figsize=(12,5.5));ax=fig.add_subplot(121);bs=np.array([0.,0.]);p0=np.array([0.,-100.]);fixed=np.array([200.,0.]);scan=np.array([0.,200.]);p1=np.array([-100.,.9575412395817]);
for x,label in [(p0,'P0'),(bs,'beam splitter'),(fixed,'fixed mirror'),(scan,'scan mirror'),(p1,'P1')]:ax.scatter(*x,s=35);ax.annotate(label,x,xytext=(4,5),textcoords='offset points',fontsize=8)
for seq in ([p0,bs,fixed,bs,p1],[p0,bs,scan,bs,p1]):z=np.array(seq);ax.plot(z[:,0],z[:,1],lw=1.3)
ax.scatter(100,0,marker='s',label='compensator',s=32);ax.set(xlabel='FTS X (mm)',ylabel='FTS Z (mm)',title='FTS component-center schematic');ax.set_aspect('equal');ax.grid(alpha=.25);ax.legend(fontsize=8)
ax=fig.add_subplot(122,projection='3d');P1=np.zeros(3);mirror=np.array([0.,0.,g['mirror_z_from_p1_mm']]);fold=np.array(f['fold_center_p1_mm']);fiber=np.array(f['fiber_plane_origin_p1_mm']);plate=fold+(fiber-fold)*.25
for seq in ([P1,mirror,fold,fiber],):z=np.array(seq);ax.plot(z[:,0],z[:,1],z[:,2],lw=1.5)
for x,label in [(P1,'P1'),(mirror,'spherical mirror'),(fold,'fold mirror'),(plate,'correction plate'),(fiber,'fiber plane')]:ax.scatter(*x,s=26);ax.text(*(x+np.array([0.,30.,35.])),label,fontsize=7)
ax.set(xlabel='P1 x (mm)',ylabel='P1 y (mm)',zlabel='P1 z (mm)',title='Relay centers in P1 frame');ax.view_init(elev=20,azim=-55);fig.tight_layout();fig.savefig(O/'layout_overview.png',dpi=180);plt.close(fig);r={'scope':'Component-center schematic based on saved Optiland/geometry, FTS arms represented by schematic segments and return not resolved to every surface; not a ray trace, engineering drawing, aperture clearance or hardware validation.','inputs':['unified_geometry_02/geometry.json','folded_layout_02/layout.json','folded_plate_mapping_02/mapping.json'],'figure':'layout_overview.png'};(O/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
