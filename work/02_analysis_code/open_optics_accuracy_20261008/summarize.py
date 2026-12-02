"""Persist completed result summary and figures; never rewrite old evidence."""
from pathlib import Path
import json, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'work/04_results_and_datasets/open_optics_accuracy_20261008_run01'

def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
q=read('pupil_quadrature.json');s=read('space_window.json')
roi=read('roi.json');wide=read('wide_pupil_quadrature.json')
spectral=read('spectral_convergence.json');ind=read('independent_checks.json')
transform=read('transform_check.json')
pipeline=read('receiver_direct_sum.json')
worst=read('worst_grid2048.json')
extra=read('wide_pupil_extra.json')
wide_roi=read('wide_roi_extra.json')
joint=read('joint_refinement.json')
assert len(wide_roi['rows'])==4 and len(joint['rows'])==4
assert len(q['rows'])==12 and len(s['rows'])==12 and len(roi['rows'])==3
assert len(wide['rows'])==4 and len(spectral['results'])==4
assert [r['step_nm'] for r in spectral['results']]==[5.,2.5,1.25,.625]
assert ind['passed'] and transform['passed'] and pipeline['passed']
for path,expected in ind['protected_sha256'].items():
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected

by_na=[]
for na in [.0003,.002,.0125]:
    sr=[r for r in s['rows'] if r['NA']==na]
    qr=[r for r in q['rows'] if r['NA']==na] if na<.01 else wide['rows']
    qm=max(r.get('quadrature_difference_R',r.get('difference_R',0)) for r in qr)
    sm={key:max(r['differences_R'][key] for r in sr) for key in sr[0]['differences_R']}
    rm=next(r['difference_R'] for r in roi['rows'] if r['NA']==na)
    if na>.01:rm=max(rm,max(r['difference_R'] for r in wide_roi['rows']))
    by_na.append(dict(NA=na,quadrature_max_abs_R=qm,space_max_abs_R=sm,
                     roi_max_abs_R=rm,sampled_pass=max(qm,rm,*sm.values())<2e-5))
finest=spectral['results'][-1]
a=np.load(OUT/'fullband_spectrum.npz')
assert len(a['wavelength_nm'])==20001 and np.all(np.isfinite(a['R']))
filehash={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted(OUT.glob('*.json')) if p.name!='summary.json'}
for p in [OUT/'fullband_spectrum.npz',
          ROOT/'work/02_analysis_code/open_optics_validation_20261002/interfaces.py',
          ROOT/'work/04_results_and_datasets/height_identifiability_20260915_inputs/input.npz']:
    filehash[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
codehash={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in sorted(Path(__file__).resolve().parent.glob('*.py'))}
summary=dict(criterion=2e-5,NA_results=by_na,spectral_results=spectral['results'],
             spectral_holdout_count=len(spectral['wavelengths_nm']),
             output_points=len(a['R']),transform_relative_complex_error=transform['relative_complex_error'],
             receiver_relative_complex_gram_error=pipeline['relative_complex_gram_error'],
             worst_point_grid2048=worst,wide_pupil_extra=extra,
             joint_refinement=joint,wide_roi_extra=wide_roi,
             finest_same_grid_interpolation_pass=finest['passed'],
             nominal_sampled_space_pass=by_na[-1]['sampled_pass'],
             report_scope='Nominal hard-edge illumination, controlled geometry, sampled convergence only. No inversion or full-bounds certification.',
             source_sha256=filehash,code_sha256=codehash,protected_sha256=ind['protected_sha256'])
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

plt.rcParams.update({'font.size':10})
fig,axes=plt.subplots(1,3,figsize=(15,4.3),layout='constrained')
for j,r in enumerate(by_na):
    axes[0].bar(j,max(r['quadrature_max_abs_R'],1e-16),color='#3c75b6')
    axes[1].bar(j,max(r['space_max_abs_R'].values()),color='#aa7032')
for ax,title in zip(axes[:2],['Pupil quadrature convergence','Spatial grid / window convergence']):
    ax.set_xticks(range(3),['0.0003','0.002','0.0125']);ax.set_xlabel('Physical receive NA')
    ax.set_yscale('log');ax.axhline(2e-5,color='red',ls='--',label='2e-5 threshold')
    ax.set_ylabel('Maximum sampled absolute R difference');ax.set_title(title);ax.legend(fontsize=8)
axes[2].plot([r['step_nm'] for r in spectral['results']],
             [r['max_abs_R'] for r in spectral['results']],'o-',color='#3c75b6')
axes[2].axhline(2e-5,color='red',ls='--');axes[2].set_xscale('log');axes[2].set_yscale('log')
axes[2].invert_xaxis();axes[2].set_xlabel('Wavelength node spacing / nm')
axes[2].set_xticks([5.,2.5,1.25,.625],['5','2.5','1.25','0.625'])
axes[2].xaxis.set_minor_locator(NullLocator())
axes[2].set_ylabel('Maximum direct-field holdout error');axes[2].set_title('Full-band node refinement')
fig.savefig(OUT/'accuracy_overview.png',dpi=180)
plt.close(fig)
fig,axes=plt.subplots(2,1,figsize=(10,6),layout='constrained')
axes[0].plot(a['wavelength_nm'],a['R'],lw=.4);axes[0].set_ylabel('Normalized spectral observation')
axes[0].set_title('Continuous pupil, hard illumination, strict original ILS')
mask=(a['wavelength_nm']>=398)&(a['wavelength_nm']<=402)
axes[1].plot(a['wavelength_nm'][mask],a['R'][mask]);axes[1].set_xlabel('Wavelength / nm')
axes[1].set_ylabel('Normalized spectral observation')
fig.savefig(OUT/'fullband_spectrum.png',dpi=180)
plt.close(fig)
print(json.dumps({k:v for k,v in summary.items() if k not in ['source_sha256','protected_sha256','spectral_results']},indent=2))
