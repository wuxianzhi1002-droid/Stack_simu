from pathlib import Path
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
R=Path(__file__).resolve().parents[3];O=R/'work/04_results_and_datasets/michelson_eq99x_13paths_20261130_v1/corrected_v4';plt.rcParams['font.sans-serif']=['Microsoft YaHei'];plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(14,6.4));ax.set_xlim(0,14);ax.set_ylim(0,6);ax.axis('off')
def box(x,y,w,h,text,color='#e9f1fa'):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.08',facecolor=color,edgecolor='#31506d',linewidth=1.3));ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10)
def arrow(x1,y1,x2,y2,label=None):
 ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=15,color='#31506d',linewidth=1.6));
 if label:ax.text((x1+x2)/2,(y1+y2)/2+.14,label,fontsize=9,ha='center')
box(.2,2.7,1.65,.8,'EQ-99X 单一源\nGH5 × 双偏振');box(2.25,2.7,1.35,.8,'OAP 反射');box(4.,2.7,1.3,.8,'Ø1 mm 光阑\n仅一次');box(6.,2.7,1.2,.8,'BS 分束\n与合束','#fff0c9');box(8.,4.6,1.9,.8,'参考臂动镜\n±4 mm');box(8.,.8,2.1,.95,'固定样品臂\nRF 窗 + 13 路返回','#eaf5e9');box(10.1,2.7,1.45,.8,'合束后中继');box(12.1,2.7,1.65,.8,'五个 200 µm 芯\n0 / 1 / 2 / 4 / 3');arrow(1.85,3.1,2.25,3.1);arrow(3.6,3.1,4,3.1);arrow(5.3,3.1,6,3.1,'空气 30 mm');arrow(7.2,3.45,8,4.8,'参考臂');arrow(8,4.55,7.1,3.55);arrow(7.2,2.8,8,1.55,'样品臂');arrow(8,1.45,7.1,2.68);arrow(7.2,3.1,10.1,3.1);arrow(11.55,3.1,12.1,3.1);ax.text(7.,5.8,'固定样品臂迈克耳孙：本次仿真的接口示意',ha='center',fontsize=15,fontweight='bold');ax.text(7.,.15,'示意图非比例尺；射线路径的具体姿态、反射折叠和参考面由固定结构几何文件定义。',ha='center',fontsize=9);fig.tight_layout();fig.savefig(O/'architecture_overview_v4.png',dpi=170);fig.savefig(O/'architecture_overview_v4.svg')
