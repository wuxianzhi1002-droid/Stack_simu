"""Persist QA, figures and machine-readable audit for this isolated study."""
import argparse,hashlib,json,py_compile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from spatial import ROOT,Cavity
from threadpoolctl import threadpool_limits
threadpool_limits(2)
from run_tests import save

def main(out):
    out=out.resolve()
    before=json.loads((out/'input_manifest.json').read_text())
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in before['sha256']}
    unchanged={p:hashes[p]==h for p,h in before['sha256'].items()}
    scripts=list(Path(__file__).parent.glob('*.py'))
    for f in scripts:py_compile.compile(str(f),doraise=True)
    gate=json.loads((out/'gates.json').read_text());sp=json.loads((out/'spatial.json').read_text())
    sg=json.loads((out/'spectral_gate512.json').read_text());hard_paired=json.loads((out/'paired.json').read_text())
    refined=json.loads((out/'spatial_gate512.json').read_text())
    paired=json.loads((out/'smooth_paired.json').read_text())
    smooth_gate=json.loads((out/'smooth_spectral_gate.json').read_text())
    smooth_grid=json.loads((out/'smooth_spatial_gate.json').read_text())
    released_checks=[]
    for pp,spg,gr in [(hard_paired,sg,refined),(paired,smooth_gate,smooth_grid)]:
        allowed={r['case']:r['passed'] for r in gr['checks']}
        for row in pp['rows']:
            if row['released']:
                j=spg['cases'].index(row['case'])
                released_checks.append(allowed[row['case']] and spg['max_abs_R_per_case'][j]<spg['criterion_max_abs_R'] and row['success'])
    ps=np.load(out/'smooth_paired_spectra.npz'); ss=np.load(out/'sensitivity_spectra.npz')
    c=Cavity(400,n=256,beta_deg=(.0008,.0006),beam_profile='supergaussian8');path=c.paths()
    total=np.sum(path*np.exp(1j*np.arange(len(path))*c.phi)[:,None,None,None],axis=0)
    np.savez_compressed(out/'smooth_fields_400nm.npz',x_m=c.x,y_m=c.y,total_field=total,image_nominal=c.image(total)[0])
    field=np.load(out/'smooth_fields_400nm.npz')
    checks={'protected_files_unchanged':all(unchanged.values()),'core_gates_passed':gate['passed'],
        'final_kernel_recheck_passed':json.loads((out/'final_kernel_recheck/gates.json').read_text())['passed'],
        'all_delivered_fits_pass_their_own_grid_and_spectral_gates':bool(released_checks) and all(released_checks),
        'spectra_20001_samples':len(ps['w_nm'])==20001,'spectra_span_200_600':bool(np.allclose(ps['w_nm'][[0,-1]],[200,600])),
        'all_paired_fits_converged':all(r['success'] for r in paired['rows'] if r['released']),
        'finite_saved_spectra':bool(np.all(np.isfinite(ps['truth'])) and np.all(np.isfinite(ps['residual'])))}
    fig,ax=plt.subplots(2,2,figsize=(13,9),layout='constrained')
    fig.suptitle('Separate smooth-edge illumination hypothesis: NOT certification of the hard aperture',fontsize=12)
    x=field['x_m'][0]*1e6; im=np.sum(abs(field['image_nominal'])**2,axis=0)
    ax[0,0].imshow(im,extent=[x[0],x[-1],x[0],x[-1]],origin='lower',cmap='magma')
    ax[0,0].add_patch(Circle((0,0),100,fill=False,edgecolor='cyan',lw=1.5))
    ax[0,0].set(xlim=(-550,550),ylim=(-550,550),xlabel='Object-referred x (um)',ylabel='y (um)',title='Computed coherent image |E|^2, 400 nm; cyan: ROI')
    for name in ['nominal','roi400','offset_x50']:
        if name in ps['case_names']:
            j=list(ps['case_names']).index(name);mask=(ps['w_nm']>=399)&(ps['w_nm']<=401)
            ax[0,1].plot(ps['w_nm'][mask],ps['truth'][j,mask],label=name)
    ax[0,1].set(xlabel='Wavelength (nm)',ylabel='Instrument response',title='Actual fringes after original ILS');ax[0,1].legend()
    for j,name in enumerate(ps['case_names']):ax[1,0].plot(ps['w_nm'][::5],ps['residual'][j,::5],lw=.7,label=name)
    ax[1,0].set(xlabel='Wavelength (nm)',ylabel='Fit - spatial truth',title='Fullband systematic residuals');ax[1,0].legend(fontsize=7,ncol=2)
    rows=[r for r in paired['rows'] if r['released']]
    ax[1,1].barh([r['case'] for r in rows],[r['height_bias_vs_ROI_center_nm'] for r in rows],color='#327aab')
    ax[1,1].axvline(0,color='k',lw=.7);ax[1,1].set(xlabel='Height bias relative to ROI center (nm)',title='Conditional local fit; not absolute accuracy')
    fig.savefig(out/'validation_overview.png',dpi=170);fig.savefig(out/'validation_overview.svg');plt.close(fig)
    sens=json.loads((out/'sensitivity.json').read_text())['rows']
    fig,ax=plt.subplots(figsize=(11,5),layout='constrained')
    ax.barh([r['case'] for r in sens],[-r['gap_bias_vs_origin_nm'] for r in sens],color='#ac5631')
    ax.set(xlabel='Apparent height bias (nm)',title='Separate hypothetical sensitivities; not measured uncertainties')
    ax.axvline(0,color='k',lw=.7);fig.savefig(out/'sensitivity_overview.png',dpi=170);plt.close(fig)
    files=[f for f in out.rglob('*') if f.is_file() and f.name!='audit.json']+scripts
    save(out/'audit.json',{'checks':checks,'protected_files':unchanged,
       'branch_release':{'hard_nominal_spectral_passed':sg['nominal_pass'],
           'hard_released_cases':[r['case'] for r in hard_paired['rows'] if r['released']],
           'smooth_released_cases':[r['case'] for r in paired['rows'] if r['released']]},
       'files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
       'scientific_limits':['Only planar isotropic tilted wafer; RF upper face/own wedge/ghost absent.',
        'Ideal RF-lower-plane conjugate; focus100 is air-equivalent defocus, not a real wafer objective prescription.',
        'Small pupil cases excluded from fullband due to sampling failures.',
        'No global height identifiability or interval coverage claim.','Not a real EQ99X source/coating/ILS uncertainty calibration.']})
    print(json.dumps(checks),flush=True)
    if not all(checks.values()):raise RuntimeError('Delivery checks failed')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);args=ap.parse_args();main(Path(args.out))
