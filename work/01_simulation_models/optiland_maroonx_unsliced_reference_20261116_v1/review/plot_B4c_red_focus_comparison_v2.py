from pathlib import Path
import json,importlib.util,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];plt.rcParams['font.sans-serif']=['Microsoft YaHei'];plt.rcParams['axes.unicode_minus']=False
old=json.loads((T/'executor/b4b/results/B4b_target_case_index_v3.json').read_text(encoding='utf-8'))['completed'];new=json.loads((T/'executor/b4c/results/B4c_final_mapped_index_v3.json').read_text(encoding='utf-8'))['cases'];colors=['#247BA0','#F29E4C','#8E6C8A','#4D9078','#D1495B'];fig,axs=plt.subplots(2,2,figsize=(11.5,7.6),constrained_layout=True)
for row,cid in enumerate(['fsr_m42_hi','fsr_m41_hi']):
 a=next(x for x in old if x['arm']=='red' and x['case_id']==cid);b=next(x for x in new if x['arm']=='red' and x['case_id']==cid);panels=[]
 for col,(rec,key,label) in enumerate([(a,'camera_ccd_uv_mm','原固定焦面'),(b,'camera_plane_uv_mm','统一焦移和倾斜后')]):
  path=rec.get('final_camera_mapped_raw',rec.get('mapped_raw'))
  with np.load(ROOT/path) as d:
   xy=d[key]/.015;fid=d['fiber_id'];good=d['camera_lens_valid'].astype(bool);ctrl=d['is_geometry_control'].astype(bool);mean=xy[good&~ctrl&(fid==3)].mean(0);xy-=mean;ax=axs[row,col]
   for f,c in enumerate(colors,1):
    p=xy[good&(fid==f)];h=p[ConvexHull(p).vertices];ax.fill(h[:,0],h[:,1],facecolor=c,edgecolor=c,alpha=.22,linewidth=1.2,label=f'{f}号光纤');ax.scatter(xy[good&~ctrl&(fid==f),0],xy[good&~ctrl&(fid==f),1],s=.4,c=c,alpha=.14,rasterized=True);cent=p.mean(0);ax.text(*cent,f'{f}号',ha='center',va='center',fontsize=8,bbox=dict(facecolor='white',edgecolor='none',alpha=.75,pad=1))
   ax.set_title(f"{a['lambda_nm']:.3f} nm · {label}",fontsize=12);ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_xlabel('像元方向 X（相对坐标，pixel）');ax.set_ylabel('像元方向 Y（相对坐标，pixel）');panels.append(ax)
 lo=min(ax.get_xlim()[0] for ax in panels);hi=max(ax.get_xlim()[1] for ax in panels);bottom=min(ax.get_ylim()[0] for ax in panels);top=max(ax.get_ylim()[1] for ax in panels)
 for ax in panels:ax.set_xlim(lo,hi);ax.set_ylim(bottom,top)
fig.suptitle('同一CCD焦面兼顾不同波长的光纤分离',fontsize=16)
fig.supxlabel('两波长共用同一CCD平面；图中仅为展示而平移至3号光纤中心。\n离散几何光线与完整样本包络，不是波动PSF、实测灰度或全波段光谱。',fontsize=10)
out=T/'review/B4c_red_focus_comparison_v2.png';fig.savefig(out,dpi=180);print(out)
