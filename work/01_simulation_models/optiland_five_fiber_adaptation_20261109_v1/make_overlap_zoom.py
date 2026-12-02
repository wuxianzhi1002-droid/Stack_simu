import json,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parent;D={'pixel_um':13.5,'pixels':[2048,2048],'active_side_mm':27.648};pitch=D['pixel_um']/1000;P=OUT/'five_fiber_preview'/'order_hits'
a=np.load(P/'order_123.npz');b=np.load(P/'order_124.npz');rows=[]
for ia,wa in enumerate(a['wavelengths_nm']):
 sa=(a['lambda_index']==ia)&(a['fiber_id']==2)&a['inside']&(a['intensity']>0);pa=set(map(tuple,np.column_stack([a['ix'][sa],a['iy'][sa]]).tolist()))
 for ib,wb in enumerate(b['wavelengths_nm']):
  sb=(b['lambda_index']==ib)&(b['fiber_id']==5)&b['inside']&(b['intensity']>0);pb=set(map(tuple,np.column_stack([b['ix'][sb],b['iy'][sb]]).tolist()));common=pa&pb
  rows.append({'fiber_a':2,'order_a':123,'lambda_a_nm':float(wa),'fiber_b':5,'order_b':124,'lambda_b_nm':float(wb),'support_pixels_a':len(pa),'support_pixels_b':len(pb),'common_pixels':len(common)})
rows.sort(key=lambda x:x['common_pixels'],reverse=True);best=rows[0];ia=int(np.argmin(abs(a['wavelengths_nm']-best['lambda_a_nm'])));ib=int(np.argmin(abs(b['wavelengths_nm']-best['lambda_b_nm'])))
sa=(a['lambda_index']==ia)&(a['fiber_id']==2)&a['inside']&(a['intensity']>0);sb=(b['lambda_index']==ib)&(b['fiber_id']==5)&b['inside']&(b['intensity']>0)
A=np.column_stack([a['u_mm'][sa],a['v_mm'][sa]]);B=np.column_stack([b['u_mm'][sb],b['v_mm'][sb]]);pixA=set(map(tuple,np.column_stack([a['ix'][sa],a['iy'][sa]]).tolist()));pixB=set(map(tuple,np.column_stack([b['ix'][sb],b['iy'][sb]]).tolist()));shared=np.array(sorted(pixA&pixB));centres=np.column_stack([(shared[:,0]+.5)*pitch-D['active_side_mm']/2,(shared[:,1]+.5)*pitch-D['active_side_mm']/2])
ha=A[ConvexHull(A).vertices];hb=B[ConvexHull(B).vertices];allp=np.vstack([A,B]);lo=allp.min(0)-.08;hi=allp.max(0)+.08
fig,ax=plt.subplots(figsize=(10,8),dpi=180);ax.fill(ha[:,0],ha[:,1],color='#3572b0',alpha=.22,label='Fiber 2, order 123');ax.plot(*np.vstack([ha,ha[0]]).T,color='#20558a',lw=1.4);ax.fill(hb[:,0],hb[:,1],color='#e07a24',alpha=.22,label='Fiber 5, order 124');ax.plot(*np.vstack([hb,hb[0]]).T,color='#ad4e00',lw=1.4);ax.scatter(centres[:,0],centres[:,1],s=6,c='black',alpha=.65,label=f'{len(shared)} shared CCD pixels');ax.set_xlim(lo[0],hi[0]);ax.set_ylim(lo[1],hi[1]);ax.set_aspect('equal');ax.set_xlabel('CCD main u (mm)');ax.set_ylabel('CCD cross v (mm)');ax.set_title(f"p=400 um local support overlap\n{best['lambda_a_nm']:.6f} nm / {best['lambda_b_nm']:.6f} nm; 13.5 um pixel pitch");ax.grid(alpha=.2);ax.legend(loc='best');fig.tight_layout();fig.savefig(OUT/'figures/five_fiber_worst_overlap_zoom.png');plt.close(fig)
np.savez_compressed(OUT/'five_fiber_preview'/'worst_overlap_support_f2m123_f5m124.npz',summary=np.array(json.dumps(best)),fiber2_order123_u_mm=A[:,0].astype('f4'),fiber2_order123_v_mm=A[:,1].astype('f4'),fiber5_order124_u_mm=B[:,0].astype('f4'),fiber5_order124_v_mm=B[:,1].astype('f4'),shared_pixels=shared.astype('i2'),shared_pixel_centers_mm=centres.astype('f4'))
(OUT/'five_fiber_preview'/'worst_local_overlap.json').write_text(json.dumps({'best_sampled_local_overlap':best,'scope':'Direct native ray hits assigned to the same square CCD pixels. Nine wavelength nodes/order; geometric ray-support evidence, not calibrated crosstalk.'},indent=2),encoding='utf8')
with open(OUT/'five_fiber_preview'/'worst_local_overlap_all_9x9.csv','w',encoding='utf-8-sig',newline='') as f:
 import csv;w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(json.dumps(best,indent=2))
