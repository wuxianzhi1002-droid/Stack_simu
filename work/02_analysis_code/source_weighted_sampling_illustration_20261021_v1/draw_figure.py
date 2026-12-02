"""Paper-style illustration from saved GH5 nodes; no optical model is executed.

Panel a: actual saved source positions and quadrature weights over the nominal
Gaussian brightness. Panel b: conceptual equal-|k| plane-wave directions only;
angles are deliberately exaggerated, not measured/computed angular widths.
"""
import argparse,hashlib,json,platform
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch,Arc,Polygon
from matplotlib.lines import Line2D
from matplotlib import font_manager

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/data/field_400.000000.json'
CONFIG=ROOT/'work/04_results_and_datasets/oap_corrected_fullband_inverse_20261021_v1/bundle/code/config.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main(record):
    assert Path(record).name==record and record
    out=ROOT/'work/04_results_and_datasets'/HERE.name/record
    out.mkdir(parents=True,exist_ok=False)
    md=json.loads(SOURCE.read_text(encoding='utf-8'))
    config=json.loads(CONFIG.read_text(encoding='utf-8'))
    points=md['source_tables']['5'];xy=np.asarray([p['xy_mm'] for p in points])*1000
    weights=np.asarray([p['weight'] for p in points])
    assert len(points)==25 and abs(weights.sum()-1)<1e-13
    assert np.isfinite(xy).all() and (weights>0).all()
    fwhm=np.asarray(config['source']['fwhm_um']);sigma=fwhm/(2*np.sqrt(2*np.log(2)))
    selected=next(i for i,p in enumerate(points) if p['id']=='3_2')
    font_path=font_manager.findfont('Times New Roman',fallback_to_default=False)
    plt.rcParams.update({'font.family':'Times New Roman','mathtext.fontset':'stix',
       'font.size':10,'axes.labelsize':11,'axes.titlesize':11,'xtick.labelsize':9,'ytick.labelsize':9,
       'axes.linewidth':.75,'lines.linewidth':1.,'svg.fonttype':'none','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(10.2,4.8),facecolor='white')
    ax=fig.add_axes([.075,.23,.365,.68])
    axis=np.linspace(-250,250,501);X,Y=np.meshgrid(axis,axis)
    brightness=np.exp(-.5*((X/sigma[0])**2+(Y/sigma[1])**2))
    image=ax.imshow(brightness,extent=(-250,250,-250,250),origin='lower',cmap='Blues',vmin=0,vmax=1,
                    interpolation='bilinear',rasterized=True)
    ax.contour(X,Y,brightness,levels=[.5],colors=['white'],linewidths=[.95],linestyles=['--'])
    sizes=480*weights/weights.max()
    ax.scatter(xy[:,0],xy[:,1],s=sizes,c='#e7a53b',edgecolors='#252525',linewidths=.45,zorder=4)
    ax.scatter(*xy[selected],s=sizes[selected]+115,facecolors='none',edgecolors='#a3292c',linewidths=1.25,zorder=5)
    ax.annotate(r'$j$',xy=xy[selected],xytext=(135,45),fontsize=12,color='#a3292c',
                arrowprops={'arrowstyle':'-','color':'#a3292c','lw':.8},zorder=6)
    ax.set(xlim=(-250,250),ylim=(-250,250),xticks=[-200,-100,0,100,200],yticks=[-200,-100,0,100,200],
           xlabel=r'Source-plane $x$ ($\mu$m)',ylabel=r'Source-plane $y$ ($\mu$m)')
    ax.set_aspect('equal');ax.tick_params(direction='in',top=True,right=True,length=3)
    ax.set_title('(a)  Nominal source brightness and GH5 sampling',loc='left',pad=10)
    cax=fig.add_axes([.452,.23,.012,.68]);cb=fig.colorbar(image,cax=cax,ticks=[0,.5,1])
    cb.set_label(r'Brightness $I/I_0$',labelpad=5);cb.ax.tick_params(length=2)
    legend=[]
    for weight in (.005,.05,.2):
        legend.append(ax.scatter([],[],s=480*weight/weights.max(),c='#e7a53b',edgecolors='#252525',linewidths=.45,label=f'{weight:g}'))
    ax.legend(handles=legend,title='Quadrature weight (marker area)',loc='upper center',bbox_to_anchor=(.5,-.18),
              ncol=3,frameon=False,fontsize=9,title_fontsize=9,handletextpad=.4,columnspacing=1.3)

    b=fig.add_axes([.565,.23,.405,.68]);b.set_xlim(0,1.04);b.set_ylim(0,1);b.axis('off')
    b.set_title('(b)  One source-position mode: not one ray',loc='left',pad=10)
    # A reference-plane field patch, not a drawing of the physical OAP or a raytrace.
    corners=np.array([[.045,.40],[.215,.46],[.215,.76],[.045,.70]])
    b.add_patch(Polygon(corners,facecolor='#e5edf4',edgecolor='#4d6478',linewidth=.8))
    for t in np.linspace(.2,.8,4):
        p=(1-t)*corners[0]+t*corners[1];q=(1-t)*corners[3]+t*corners[2]
        b.plot([p[0],q[0]],[p[1],q[1]],color='#99acbc',lw=.45)
        p=(1-t)*corners[0]+t*corners[3];q=(1-t)*corners[1]+t*corners[2]
        b.plot([p[0],q[0]],[p[1],q[1]],color='#99acbc',lw=.45)
    b.text(.13,.84,r'$\mathbf{E}_j(x,y)$',ha='center',fontsize=13)
    b.text(.13,.31,'Downstream\ncomplex field',ha='center',va='top',fontsize=10)
    b.add_patch(FancyArrowPatch((.245,.57),(.435,.57),arrowstyle='->',mutation_scale=11,color='#333333',linewidth=.9))
    b.text(.34,.67,'Angular-spectrum\ndecomposition',ha='center',va='bottom',fontsize=9)
    b.text(.34,.49,'Coherent\ncomponents',ha='center',va='top',fontsize=9,color='#555555')
    origin=np.array([.54,.22]);radius=.51
    b.add_patch(FancyArrowPatch((.52,.22),(1.02,.22),arrowstyle='->',mutation_scale=9,color='#222222',linewidth=.75))
    b.add_patch(FancyArrowPatch((.54,.20),(.54,.91),arrowstyle='->',mutation_scale=9,color='#222222',linewidth=.75))
    b.text(1.02,.16,r'$k_x$',ha='right',fontsize=12);b.text(.515,.92,r'$k_z$',ha='right',fontsize=12)
    central_angle=30.
    for angle in (15.,42.,53.):
        end=origin+radius*np.array([np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))])
        b.add_patch(FancyArrowPatch(origin,end,arrowstyle='->',mutation_scale=10,color='#8b949d',linewidth=.95,zorder=2))
    end=origin+radius*np.array([np.sin(np.deg2rad(central_angle)),np.cos(np.deg2rad(central_angle))])
    b.add_patch(FancyArrowPatch(origin,end,arrowstyle='->',mutation_scale=12,color='#245e91',linewidth=1.8,zorder=3))
    b.text(end[0]+.012,end[1]+.025,r'$\mathbf{k}_{c,j}$',ha='left',va='bottom',color='#245e91',fontsize=12)
    b.add_patch(Arc(origin,.30,.30,theta1=60,theta2=90,color='#245e91',linewidth=.8))
    b.text(.595,.395,r'$\theta_{c,j}$',fontsize=11,color='#245e91')
    b.annotate('Other plane-wave\ndirections',xy=(.897,.527),xytext=(.845,.865),ha='center',va='center',fontsize=9,
               arrowprops={'arrowstyle':'-','color':'#666666','lw':.65})
    b.text(.76,.075,'Same wavelength; different directions',ha='center',fontsize=9)
    fig.text(.565,.09,'Direction angles exaggerated; no angular width inferred.',fontsize=9,color='#555555')
    fig.text(.075,.02,r'Nominal FWHM: $100\times180\ \mu$m.  Position $j$ represents one source contribution, not a finite pixel or a single ray.',fontsize=9)
    fig.savefig(out/'source_sampling_and_angular_modes.png',dpi=400)
    fig.savefig(out/'source_sampling_and_angular_modes.svg')
    plt.close(fig)
    record_data={'input_source':str(SOURCE),'source_sha256':sha(SOURCE),'config_sha256':sha(CONFIG),
        'script_sha256':sha(__file__),'fwhm_um':fwhm.tolist(),'sigma_um':sigma.tolist(),'order':5,
        'positions_um':xy.tolist(),'weights':weights.tolist(),'weight_sum':float(weights.sum()),
        'selected_id':points[selected]['id'],'conceptual_directions_degrees':[15,30,42,53],
        'right_panel_is_schematic_not_a_computed_angular_spectrum':True,'nominal_not_measured_source':True,
        'no_optical_model_or_GPU_job_executed':True,'rng':'none',
        'environment':{'python':platform.python_version(),'numpy':np.__version__,'matplotlib':matplotlib.__version__,'font':font_path},
        'command':f'"D:/Users/wuxianzhi/anaconda3/python.exe" -B -X utf8 "{__file__}" --record {record}',
        'outputs':{p.name:sha(p) for p in out.iterdir() if p.is_file()}}
    (out/'figure_manifest.json').write_text(json.dumps(record_data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(out),'checks_pass':True,'actual_GH5_points':25,'weights_sum':float(weights.sum())},ensure_ascii=False))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--record',required=True)
    main(parser.parse_args().record)
