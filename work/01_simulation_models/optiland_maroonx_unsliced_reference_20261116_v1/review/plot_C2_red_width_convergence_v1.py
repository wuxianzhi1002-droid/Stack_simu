from pathlib import Path
import json,hashlib,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
T=Path(__file__).resolve().parents[1];p=T/'review/C2c_red_local_sampling_review_v1.json';d=json.loads(p.read_text(encoding='utf-8'));assert d['complete'];rows={(r['ncore'],r['nangle']):r for r in d['cases']};colors=['#247BA0','#F29E4C','#8E6C8A','#4D9078','#D1495B'];plt.rcParams['font.sans-serif']=['Microsoft YaHei'];plt.rcParams['axes.unicode_minus']=False;fig,axes=plt.subplots(1,2,figsize=(12,5.8),sharey=True)
for ax,vals,pairs,title in [(axes[0],[32,64,128,256],[(n,48) for n in [32,64,128,256]],'芯面加密（出射角固定48点）'),(axes[1],[48,96,192,384,768,1536],[(32,n) for n in [48,96,192,384,768,1536]],'出射角加密（芯面固定32点）')]:
 for fi,c in enumerate(colors):ax.plot(vals,[rows[q]['fibers'][fi]['profiles'][-1]['FWHM_nm'] for q in pairs],'-o',color=c,lw=1.8,ms=4)
 ax.axhline(.04,color='#B1262A',ls='--',lw=1.5);ax.set_xscale('log',base=2);ax.set_xticks(vals,labels=[str(n) for n in vals]);ax.set_ylim(.038,.056);ax.grid(alpha=.18);ax.set_title(title,fontsize=12);ax.set_xlabel('采样点数')
axes[0].set_ylabel('几何参考线宽（nm）');axes[1].text(52,.0405,'0.04 nm 要求',color='#B1262A',fontsize=10);fig.suptitle('红端591.89 nm：采样加密后的线宽仍高于目标',fontsize=16,y=.98);fig.legend([Line2D([0],[0],color=c,lw=2) for c in colors],[f'{i}号光纤' for i in range(1,6)],ncol=5,loc='upper center',bbox_to_anchor=(.5,.91),frameon=False)
fig.subplots_adjust(top=.78,bottom=.22,wspace=.1,left=.08,right=.98);fig.text(.5,.09,'同一光学结构，只改变数值采样。联合256×768采样的五纤参考线宽为0.0501–0.0530 nm。\n基线第5纤存在多个半高区域，其早期点为半高外包跨度；其余细采样为单半高区。\n仅验证此红端波长；模型含几何传播与像元响应，未包含波动衍射PSF或真实相机镜片。',ha='center',va='center',fontsize=9)
out=T/'review/C2_red_reference_width_convergence_v1.png';fig.savefig(out,dpi=190);fig.savefig(out.with_suffix('.svg'));out.with_suffix('.sources.json').write_text(json.dumps(dict(input=str(p.relative_to(T)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),scope='Local geometric reference widths only; source controls zero scientific weight.'),ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(out)
