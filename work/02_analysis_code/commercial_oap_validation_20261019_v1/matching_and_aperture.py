"""Catalog/source matching and a SEPARATE ideal circular-aperture FFT control.

No measured radiance, source coherence, commercial coating or full-path claim.
FFT is evaluated against analytic Fraunhofer disk intensity on the same q grid.
"""
from pathlib import Path
import argparse,hashlib,json,platform,sys
import numpy as np
import scipy
from scipy.special import j1,jn_zeros
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main(output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    report={'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            'environment':{'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__,'platform':platform.platform()},
            'source':{'model':'EQ-99X','fwhm_um_xy':[100.,180.],'NA':.47,
                      'url':'https://www.energetiq.com/eq99x-high-brightness-broadband-light-source',
                      'assumptions':'Average manufacturer FWHM only; no measured wavelength-dependent radiance/coherence'},
            'clear_aperture_diameter_fraction':.9,'candidates':[],'circular_controls':[],
            'full_path_qualified':False,'absolute_throughput_qualified':False,
            'gates':{'disk_area_relative_2048':1e-3,'airy_core_max_abs_2048':2e-3,'parseval_relative':1e-12}}
    for efl,sku in ((203.2,'25-469'),(101.6,'25-468')):
        diameter=25.4;clear=diameter*.9
        report['candidates'].append({'sku':sku,'diameter_mm':diameter,'clear_diameter_mm':clear,'EFL_mm':efl,
             'parent_f_mm':efl/2,'parent_R_mm':efl,'conic':-1,'offset_deg':90,'coating_band_nm':[190,900],
             'source_angular_fwhm_mrad_xy':(np.array([.1,.18])/efl*1000).tolist(),
             'nominal_collection_NA_paraxial':diameter/(2*efl),
             'clear_collection_NA_paraxial':clear/(2*efl),
             'collection_note':'Small-angle design estimate, not exact off-axis clipping or absolute collected power'})
    wavelengths=np.array([200.,400.,600.]);diameter_mm=1.;width_mm=8.
    zero=float(jn_zeros(1,1)[0]/np.pi)
    report['one_mm_stop']={'diameter_mm':1.,'first_zero_coefficient':zero,
         'wavelengths_nm':wavelengths.tolist(),'first_zero_angles_mrad':(zero*wavelengths/1000).tolist(),
         'gaussian_w8_mm_transmission_control':float(-np.expm1(-2*(.5/8.)**2)),
         'note':'Fraunhofer disk scale, not total partial-coherent divergence. Gaussian fraction is only a w=8mm point-mode control, not EQ99X flux.'}
    stored={}
    for n in (512,1024,2048):
        dx=width_mm/n;x=(np.arange(n)-n//2)*dx
        disk=(x[:,None]**2+x[None,:]**2<=(diameter_mm/2)**2).astype(float)
        field=np.fft.fftshift(np.fft.fft2(np.fft.ifftshift(disk),norm='ortho'))
        power_in=float(np.sum(disk**2));power_out=float(np.sum(abs(field)**2))
        q=np.fft.fftshift(np.fft.fftfreq(n,dx));u=np.pi*diameter_mm*q
        analytic=np.ones_like(u);nonzero=u!=0;analytic[nonzero]=(2*j1(u[nonzero])/u[nonzero])**2
        profile=abs(field[n//2,:]/field[n//2,n//2])**2
        core=abs(q)<=3./diameter_mm
        area=float(disk.sum()*dx**2);expected=np.pi*(diameter_mm/2)**2
        row={'n':n,'width_mm':width_mm,'dx_mm':dx,'area_relative_error':abs(area/expected-1),
             'parseval_relative_error':abs(power_out/power_in-1),
             'airy_core_max_abs_error':float(np.max(abs(profile[core]-analytic[core])))}
        report['circular_controls'].append(row)
        stored[f'q_n{n}_per_mm']=q[core];stored[f'profile_n{n}']=profile[core];stored[f'analytic_n{n}']=analytic[core]
    row=report['circular_controls'][-1];g=report['gates']
    report['ideal_disk_fft_control_pass']=bool(row['area_relative_error']<g['disk_area_relative_2048'] and row['airy_core_max_abs_error']<g['airy_core_max_abs_2048'] and all(r['parseval_relative_error']<g['parseval_relative'] for r in report['circular_controls']))
    np.savez_compressed(output/'matching_and_disk_arrays.npz',**stored)
    (output/'matching_and_disk_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    fig,axes=plt.subplots(1,3,figsize=(13,3.7),layout='constrained')
    f=np.array([101.6,152.4,203.2])
    for size,label in ((.1,'100 um axis'),(.18,'180 um axis')):axes[0].plot(f,size/f*1000,'o-',label=label)
    axes[0].set(xlabel='OAP EFL (mm)',ylabel='Source angular FWHM (mrad)',title='Finite-source angular spread');axes[0].legend()
    for d in (.75,1.,1.5):axes[1].plot(wavelengths,zero*wavelengths/1000/d,'o-',label=f'D={d:g} mm')
    axes[1].set(xlabel='Wavelength (nm)',ylabel='First-zero angle (mrad)',title='SEPARATE ideal disk diffraction');axes[1].legend()
    q=stored['q_n2048_per_mm'];axes[2].plot(q,stored['analytic_n2048'],label='Analytic Airy')
    axes[2].plot(q,stored['profile_n2048'],'o',ms=3,label='2048 FFT')
    axes[2].set(xlabel='Spatial frequency (1/mm)',ylabel='Normalized intensity',title='Ideal disk numerical control');axes[2].legend()
    for ax in axes:ax.grid(alpha=.25)
    fig.savefig(output/'oap_matching_and_aperture.png',dpi=180);plt.close(fig)
    print(json.dumps(report,indent=2))
    return 0 if report['ideal_disk_fft_control_pass'] else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);sys.exit(main(p.parse_args().output))
