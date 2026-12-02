"""Plot saved native irradiance and wrapped phase, no field or surface fitting."""
from pathlib import Path
import argparse,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from common import OUT,save
from native_fields import read_zbf
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case',type=Path,required=True);p.add_argument('--name',required=True);args=p.parse_args()
    d=json.loads((args.case/'complete.json').read_text(encoding='utf-8'));output=OUT/args.name;output.mkdir(exist_ok=False)
    fields=[read_zbf(d[k]['path']) for k in ('upstream','downstream')]
    fig,axes=plt.subplots(2,2,figsize=(11,9),layout='constrained')
    for j,(f,title) in enumerate(zip(fields,('After OAP, real reflected branch','Incident RF port'))):
        intensity=(abs(f['Ex'])**2+abs(f['Ey'])**2)/(f['dx_m']*f['dy_m'])*1e-6
        extent=[f['x_m'][0]*1e3,f['x_m'][-1]*1e3,f['y_m'][0]*1e3,f['y_m'][-1]*1e3]
        image=axes[0,j].imshow(intensity,origin='lower',extent=extent,cmap='inferno',norm=LogNorm(vmin=intensity.max()*1e-6,vmax=intensity.max()))
        axes[0,j].set_title(title+' | W/mm2');fig.colorbar(image,ax=axes[0,j])
        dominant=f['Ex'] if np.sum(abs(f['Ex'])**2)>=np.sum(abs(f['Ey'])**2) else f['Ey']
        phase=np.ma.array(np.angle(dominant),mask=intensity<intensity.max()*1e-4)
        image=axes[1,j].imshow(phase,origin='lower',extent=extent,cmap='twilight',vmin=-np.pi,vmax=np.pi)
        axes[1,j].set_title('Native wrapped phase (rad), no wavefront fit');fig.colorbar(image,ax=axes[1,j])
        if j==0:
            axes[0,j].set(xlim=(-15,15),ylim=(-15,15));axes[1,j].set(xlim=(-15,15),ylim=(-15,15))
        for ax in axes[:,j]:ax.set(xlabel='Native beam x (mm)',ylabel='Native beam y (mm)')
    fig.suptitle(f'Real-reflection correction | {d["wavelength_nm"]:g} nm, {d["polarization"]} polarization, N={d["grid"]}')
    fig.savefig(output/'native_field_irradiance_phase.png',dpi=150);plt.close(fig)
    save(output/'figure_sources.json',{'case':str(args.case),'native_files':[d[k] for k in ('upstream','downstream')],
         'no_optical_forward_or_fitting':True,'phase':'Native per-pixel phase, wrapped, one arbitrary piston retained'})
