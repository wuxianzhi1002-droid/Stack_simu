"""Generate the three publication figures from sealed data."""
from physics import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import pandas as pd

NAVY='#173552'
TEAL='#008477'
ORANGE='#cb6822'
PURPLE='#7656a3'
STEEL='#94a9bd'
PANEL='#edf2f5'


def save(fig,name):
    path=OUT/'figures'/name
    path.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(path,dpi=300,facecolor='white')
    plt.close(fig)


def optical():
    design=read(OUT/'m1_design.json')
    dat=pd.read_csv(OUT/'m1_optical.csv')
    wave=dat.wavelength_nm
    fig,axs=plt.subplots(2,3,figsize=(15.5,8.8),layout='constrained')
    fig.suptitle('Opt250 · BARC absorption and local observability',fontweight='bold',color=NAVY,fontsize=20)
    a,b,c,d,e,f=axs.ravel()
    for col,axis in [('PMMA_n',a),('BARC_n',a)]:
        axis.plot(wave,dat[col],label=col.replace('_',' '),color=TEAL if col.startswith('PMMA') else NAVY)
    ak=a.twinx()
    ak.plot(wave,dat.BARC_k,color=ORANGE,label='BARC k')
    ak.set_ylabel('Extinction coefficient k',color=ORANGE)
    a.set(xlabel='Wavelength (nm)',ylabel='Refractive index n',title='Optical constants')
    a.legend(handles=a.lines+ak.lines,loc='center right',frameon=False)
    for k,color in [('single_pass_power',TEAL),('double_pass_power',NAVY)]:
        b.plot(wave,100*(1-dat[k]),label=k.replace('_power','').replace('_','-'),color=color)
    b.set(xlabel='Wavelength (nm)',ylabel='Power lost in BARC (%)',title='50 nm intrinsic absorption')
    b.legend(frameon=False)
    for k,color in [('L0',NAVY),('TiO2',PURPLE)]:
        c.plot(wave,dat[f'five_{k}_obs_dnorm_per_nm']/dat[f'transparent_{k}_obs_dnorm_per_nm'],
               label='PSS / SOC / TiO2' if k=='TiO2' else k,color=color)
    c.axhline(1,color=STEEL,ls='--')
    c.set(xlabel='Wavelength (nm)',ylabel='Absorbing / k = 0',title='Full-cavity derivative norms')
    c.legend(frameon=False,ncol=2)
    for stack,color in [('four',STEEL),('five',NAVY)]:
        for key,linestyle in [('D','--'),('E','-')]:
            d.plot([10,12,15],[design['metrics'][stack][f'{key}{k}']['kappa_scaled'] for k in [10,12,15]],
                   'o',ls=linestyle,color=color,label=f'{stack} · {key}-opt')
    d.set(xlabel='Channels',ylabel='Scaled condition number',title='D-opt and E-opt',xticks=[10,12,15])
    d.legend(frameon=False,ncol=2)
    k10=design['selected']['10']
    names=['L0','PMMA','BARC','PSS','SOC','TiO2','dz arm']
    lookup=[x.replace(' ','_')+'_nm' for x in names]
    for offset,(stack,key,color) in enumerate([('four','from_five_'+k10,STEEL),('five',k10,NAVY),
                                               ('transparent','from_five_'+k10,TEAL)]):
        xx=np.arange(len(names))+(offset-1)*.23
        values=design['metrics'][stack][key]['crlb']
        e.bar(xx,[values.get(key,np.nan) for key in lookup],width=.21,label=stack,color=color)
    e.set(ylabel='CRLB 1σ (nm)',yscale='log',title=f'Shared {k10} wavelengths',
          xticks=np.arange(len(names)),xticklabels=names)
    e.legend(frameon=False)
    corr=design['metrics']['five'][k10]['film_correlations']
    lab=[key[:-3] for key in corr]
    arr=np.array([list(row.values()) for row in corr.values()])
    img=f.imshow(arr,vmin=-1,vmax=1,cmap='RdBu_r')
    for (i,j),val in np.ndenumerate(arr):
        f.text(j,i,f'{val:.2f}',ha='center',va='center',fontsize=9,color='white' if abs(val)>.65 else NAVY)
    f.set(title=f'Five-film uncertainty correlations · {k10}',xticks=range(5),yticks=range(5),
          xticklabels=lab,yticklabels=lab)
    fig.colorbar(img,ax=f,shrink=.75)
    for ax in (a,b,c,d,e):
        ax.grid(alpha=.22)
        ax.set_axisbelow(True)
    save(fig,'01_optics_observability.png')


def nominal(rows):
    conditions=['C1_E1_filt20s','C2_S3_B1bE2_T1','C3_free_closedPZT','C3_floor001_closedPZT',
                'C4_prior_closedPZT']
    labels=['C1 detector','C2 B1b + E2','C3 WLS','C3 floor','C4 prior']
    fig,axs=plt.subplots(2,2,figsize=(14.8,9.7),sharex=True,sharey=True,layout='constrained')
    fig.suptitle('Nominal 100 µm · Absolute film error across 20 paired draws',fontweight='bold',
                 color=NAVY,fontsize=20)
    colors=dict(zip(LAYERS,[NAVY,ORANGE,TEAL,PURPLE,'#bb486b']))
    for ax,(stack,k) in zip(axs.ravel(),[(s,i) for s in ('four','five') for i in (10,15)]):
        films=[x for x in LAYERS if x!='BARC' or stack=='five']
        for j,name in enumerate(films):
            for i,condition in enumerate(conditions):
                sel=[r for r in rows if r['stack']==stack and r['K']==k and r['condition']==condition]
                vals=np.array([r[f'abs_{name}'] for r in sel])
                x=i+(j-(len(films)-1)/2)*.145
                q50,q95=np.quantile(vals,[.5,.95])
                ax.vlines(x,max(q50,1e-7),max(q95,1e-7),color=colors[name],lw=2)
                ax.scatter(x,max(q50,1e-7),color=colors[name],s=20,
                           label=name if i==0 else None,zorder=3)
                xx=x+np.linspace(-.024,.024,len(sel))
                ax.scatter(xx,np.maximum(vals,1e-7),color=colors[name],s=6,alpha=.27)
                failed=np.array([not r['solver_success'] or r['fringe_skip'] or r[f'bound_{name}'] for r in sel])
                ax.scatter(xx[failed],np.maximum(vals[failed],1e-7),color='#bd2a34',marker='x',s=18,zorder=4)
        ax.axhline(.5,color='#aa630d',ls='--',lw=1)
        ax.axhline(2,color=STEEL,ls=':',lw=1)
        ax.set(yscale='log',ylabel='Absolute error (nm)',title=f'{stack.capitalize()} films · K{k}',
               xticks=range(5),xticklabels=labels)
        ax.grid(axis='y',alpha=.20)
        ax.legend(frameon=False,ncol=len(films),loc='upper center',fontsize=9)
    fig.supxlabel('Dot: median · Vertical bar: median to 95th percentile · Red ×: fringe skip, layer bound, or solver failure',
                  fontsize=10,color=NAVY)
    save(fig,'02_nominal_film_errors.png')


def blind(rows):
    fig,axs=plt.subplots(3,2,figsize=(15.2,10.7),layout='constrained')
    fig.suptitle('Frozen mid_100um draws · K10 absolute errors (nm)',fontweight='bold',color=NAVY,fontsize=20)
    keys=['L0',*LAYERS]
    im=None
    for row_id,method in enumerate(('A00','A01','A11')):
        for col_id,stack in enumerate(('four','five')):
            ax=axs[row_id,col_id]
            params=[x for x in keys if x!='BARC' or stack=='five']
            sel=sorted((r for r in rows if r['method']==method and r['stack']==stack),key=lambda r:r['case'])
            a=np.array([[r[f'abs_{p}'] for r in sel] for p in params])
            im=ax.imshow(np.maximum(a,1e-4),aspect='auto',cmap='viridis',
                         norm=LogNorm(vmin=1e-3,vmax=max(30.,max(r['abs_L0'] for r in rows))))
            for (i,j),value in np.ndenumerate(a):
                ax.text(j,i,f'{value:.2g}',ha='center',va='center',fontsize=8.8,
                        color='white' if im.norm(max(value,1e-4))<.60 else '#112439')
            ax.set(title=f'{stack.capitalize()} films · {method}',yticks=range(len(params)),
                   yticklabels=params,xticks=range(len(sel)),xticklabels=[
                       f"{r['case']}" + (' ×' if not r['solver_success'] or r['fringe_skip']
                                         else ' †' if r['film_boundary_hit'] else '') for r in sel])
    fig.colorbar(im,ax=axs.ravel().tolist(),label='Absolute error (nm)',shrink=.66,pad=.01)
    fig.supxlabel('Frozen case ID · ×: solver failure or fringe skip · †: film bound',fontsize=10,color=NAVY)
    save(fig,'03_blind_mid100um.png')


def main():
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,
                         'axes.labelsize':10,'axes.titlesize':12,'figure.dpi':110})
    rows=read(OUT/'all_scored_cases.json')
    optical()
    nominal([r for r in rows if r['stage']=='M3'])
    blind([r for r in rows if r['stage']=='M4'])


if __name__=='__main__':
    main()
