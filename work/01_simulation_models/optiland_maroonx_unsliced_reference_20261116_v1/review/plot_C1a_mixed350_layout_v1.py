from pathlib import Path
import json,hashlib,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import ConvexHull
from matplotlib.lines import Line2D
T=Path(__file__).resolve().parents[1];ROOT=T.parents[2];plt.rcParams['font.sans-serif']=['Microsoft YaHei'];plt.rcParams['axes.unicode_minus']=False
items={}
for rel in ['executor/b4c/results/B4c_final_mapped_index_v3.json','executor/c1a_post/results/C1a_post_case_index_v1.json','executor/c1a_uv121/results/C1a_uv121_case_index_v1.json']:
 d=json.loads((T/rel).read_text(encoding='utf-8'));rows=d.get('cases',d.get('mapped_cases',[]))
 for r in rows:
  L=r.get('actual_lambda_nm',r.get('lambda_nm'));items[(r['arm'],r['order'],round(L,9))]=dict(arm=r['arm'],order=r['order'],lambda_nm=L,mapped_raw=r['mapped_raw'],mapped_sha256=r['mapped_sha256'])
assert len(items)==350;colors=['#247BA0','#F29E4C','#8E6C8A','#4D9078','#D1495B'];fig,axs=plt.subplots(1,2,figsize=(11.5,9));centers={}
for r in items.values():
 path=ROOT/r['mapped_raw'];assert hashlib.sha256(path.read_bytes()).hexdigest()==r['mapped_sha256']
 with np.load(path) as d:
  xy=d['camera_plane_uv_mm']/.015;ok=d['native_valid'].astype(bool);fid=d['fiber_id'];arm=r['arm'];ax=axs[0 if arm=='blue' else 1]
  for fi,c in enumerate(colors,1):
   pts=xy[ok&(fid==fi)];h=pts[ConvexHull(pts).vertices];ax.fill(h[:,0],h[:,1],facecolor=c,edgecolor=c,linewidth=.35,alpha=.8);centers.setdefault((arm,r['order'],fi),[]).append((r['lambda_nm'],pts.mean(0)))
for (arm,m,fi),nodes in centers.items():
 nodes.sort(key=lambda r:r[0]);p=np.array([r[1] for r in nodes]);ax=axs[0 if arm=='blue' else 1];ax.plot(p[:,0],p[:,1],color=colors[fi-1],ls='--',lw=.5,alpha=.65)
 if fi==3 and (m%5==0 or m in (41,123)):
  ax.text(p[len(p)//2,0],p[len(p)//2,1]+55,f'm={m}',fontsize=6,ha='center',va='bottom',color='#444444')
for a,arm,height,title in zip(axs,['blue','red'],[8192,6144],['蓝臂：200–352 nm','红臂：348–600 nm']):
 a.set_xlim(-2048,2048);a.set_ylim(-height/2,height/2);a.set_aspect('equal');a.set_xlabel('CCD X（pixel，相对探测器中心）');a.set_ylabel('CCD Y（pixel，相对探测器中心）');a.set_title(title);a.grid(alpha=.12)
fig.suptitle('五光纤光谱格式：全83级原生初筛与紫外局部加密',fontsize=16,y=.99);fig.legend([Line2D([0],[0],color=c,lw=2) for c in colors],[f'{f}号光纤' for f in range(1,6)],ncol=5,loc='upper center',bbox_to_anchor=(.5,.955),frameon=False)
fig.subplots_adjust(top=.89,bottom=.14,wspace=.32)
fig.text(.5,.06,'每级以3个原生波长点初筛，部分级次已有17点加密；350组不同的级次/波长/光谱臂条件。\n实线小色块是离散光线包络，虚线只用于引导阅读；不是连续CCD灰度或λ–power曲线。\n348–352 nm包含诊断重叠区；科学通道在350 nm处分配，功率不重复计入。PSF与分辨率尚未验收。',ha='center',va='center',fontsize=9)
out=T/'review/C1a_mixed350_spectral_layout_v1.png';fig.savefig(out,dpi=210);fig.savefig(out.with_suffix('.svg'));(T/'review/C1a_mixed350_spectral_layout_sources_v1.json').write_text(json.dumps(dict(unique_cases=len(items),inputs=list(items.values()),scope='Actual fixed CCD mapped ray envelopes and visual guide lines only'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(out)
