"""Aggregate persisted witnesses and diagnostics; never infer completion from exit alone."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from run import dump,csvout,sha

LABEL={'structure':'Structure only','material_axis':'Material / interface / wavelength','geometry':'Geometry / ROI / reference'}

def read(path):return json.loads(path.read_text(encoding='utf-8'))

def main():
    p=argparse.ArgumentParser();p.add_argument('--search',type=Path,required=True);p.add_argument('--constructive',type=Path,required=True)
    p.add_argument('--joint',type=Path);p.add_argument('--extra',type=Path,nargs='*',default=[])
    p.add_argument('--coverage-root',type=Path);p.add_argument('--global-extra',type=Path,nargs='*',default=[])
    p.add_argument('--require-grid-guard',action='store_true');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    records=[];roots=[a.search,a.constructive]
    if a.joint:roots.append(a.joint)
    roots.extend(a.extra)
    for root in roots:
        for path in sorted(root.glob('*_pair.json')):
            record=read(path);record['source']=str(path.resolve())
            guarded=root/'guarded_witnesses.json'
            if guarded.exists():
                for g in read(guarded):
                    if g['name']==record['name']:record.update(g)
            audit=root/'pair_grid_audit.json'
            if audit.exists():
                gg=[g for g in read(audit)['rows'] if g['name']==record['name']]
                if len(gg)==3:record['feasible_all_grids']=all(g['feasible_rho_le_2'] for g in gg)
            records.append(record)
    rows=[{'stage':r['stage'],'name':r['name'],'Dh_nm':r['Dh_nm'],'rho':r['rho'],'feasible_rho_le_2':r['feasible'],
           'optimal_two_point_average_error':float(norm.cdf(-r['rho']/2)),
           **{f'uniform95_within_{tol:g}nm_disproved':bool(r['Dh_nm']>2*tol and norm.cdf(-r['rho']/2)>.05) for tol in [.3,1.,3.]},
           'spectral_RMSE':r['spectral_RMSE'],'fringe_cycles_at400nm':r['propagation_cycles_at400nm'],
           'different_fringe_order_at400nm':r['different_fringe_order_at400nm'],'source':r['source']} for r in records]
    csvout(out/'all_witnesses.csv',rows)
    winners=[]
    for stage in LABEL:
        available=[r for r in records if r['stage']==stage and r['feasible'] and (not a.require_grid_guard or r.get('feasible_all_grids',False))]
        if available:winners.append(max(available,key=lambda r:(r['Dh_nm'],-r['rho'])))
    dump(out/'largest_verified_witnesses.json',winners)
    fig,ax=plt.subplots(figsize=(9,4.6))
    if winners:
        vals=[r['Dh_nm'] for r in winners];bars=ax.bar([LABEL[r['stage']] for r in winners],vals,color=['#4383bf','#df9a35','#b74c50'][:len(winners)])
        ax.bar_label(bars,labels=[f'{v:.6g} nm' for v in vals],padding=4)
    ax.set(ylabel='Largest found feasible height separation (nm)',title='Constructive lower bounds; NOT certified global maxima')
    ax.margins(y=.2);fig.tight_layout();fig.savefig(out/'height_separation_summary.png',dpi=180);plt.close(fig)
    for r in winners:
        source=Path(r['source']);data_path=source.with_name(source.name.replace('_pair.json','_spectra.npz'))
        with np.load(data_path) as f:
            w=f['wavelength_nm'];ya=f['spectrum_a'];yb=f['spectrum_b'];res=f['whitened_residual']
        fig,axs=plt.subplots(3,1,figsize=(12,8))
        axs[0].plot(w,ya,lw=.5,label='A');axs[0].plot(w,yb,lw=.5,alpha=.6,label='B')
        axs[0].set(ylabel='Normalized intensity',title=f"{LABEL[r['stage']]}: Dh={r['Dh_nm']:.6g} nm, rho={r['rho']:.5g}");axs[0].legend()
        ix=(w>=398)&(w<=402);axs[1].plot(w[ix],ya[ix],label='A');axs[1].plot(w[ix],yb[ix],'--',label='B')
        axs[1].set(ylabel='Intensity',title='Zoom only; full-band residual is evaluated below')
        axs[2].plot(w,res,lw=.6);axs[2].set(xlabel='Reported wavelength (nm)',ylabel='(B - A) / sigma',title='All 20,001 residual points; no per-spectrum offset removal')
        fig.tight_layout();fig.savefig(out/(r['stage']+'_worst_pair.png'),dpi=180);plt.close(fig)
    profiles=[]
    for path in sorted([p for root in [a.search]+a.global_extra for p in root.glob('*_global.json')]):
        g=read(path)
        for j,f in enumerate(g['fits']):
            profiles.append({'tag':g['tag'],'stage':g['stage'],'candidate':j,'Air_nm':f['parameters'][0],
                             'q':f['q'],'local_success':f['success'],'global_generations':g['generations'],
                             'population':g['population'],'candidate_evaluations':g['strict_candidate_evaluations'],
                             'global_seed_slab':str(g['slab']),'runtime_s':g['global_seconds']})
    csvout(out/'global_basin_candidates.csv',profiles)
    if profiles:
        rr=[r for r in profiles if r['stage']=='structure' and r['tag'].startswith('structure_00')]
        fig,ax=plt.subplots(figsize=(10,4.5));ax.scatter([r['Air_nm'] for r in rr],[max(r['q'],1e-12) for r in rr],s=20)
        ax.axhline(4,color='crimson',ls='--',label='Pair feasibility q = 4');ax.set_yscale('log')
        ax.set(xlim=(95000,105000),xlabel='Air at locally refined candidate (nm)',ylabel='Full-band whitened squared distance',title='Full-domain candidate search: sampled basin evidence, not a rigorous lower envelope')
        ax.legend();fig.tight_layout();fig.savefig(out/'structural_global_basins.png',dpi=180);plt.close(fig)
    cp=(a.coverage_root or a.search)/'coverage_cases.json';coverage=[]
    if cp.exists():
        cases=read(cp)
        fig,axs=plt.subplots(1,3,figsize=(13,4))
        for ax,stage in zip(axs,LABEL):
            rr=[r for r in cases if r['stage']==stage]
            valid=[r for r in rr if r['unrestricted_success'] and r['fixed_height_success'] and not r['negative_unclipped_LR']]
            n=len(valid);k=sum(r['nominal_95_profile_set_contains_truth'] for r in valid)
            if n:
                ph=k/n;z=norm.ppf(.975);center=(ph+z*z/(2*n))/(1+z*z/n);half=z*np.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/(1+z*z/n)
                errors=np.array([r['Air_error_nm'] for r in valid])
                coverage.append({'stage':stage,'processed':len(rr),'valid':n,'invalid':len(rr)-n,'covered':k,'valid_not_covered':n-k,'fraction':ph,'Wilson95_low':center-half,'Wilson95_high':center+half,
                                 'all_draws_definitely_covered_fraction':k/len(rr),'all_draws_possible_coverage_fraction':(k+len(rr)-n)/len(rr),
                                 'conditional_Air_MAE_nm':float(np.mean(abs(errors))),'conditional_Air_bias_nm':float(errors.mean()),'boundary_cases':sum(r['boundary_hit'] for r in valid)})
                values=[r['LR_at_true_height'] for r in valid]
                ax.hist(values,bins=np.linspace(0,max(4.,max(values)*1.05),13))
                if stage=='geometry' and max(values)<1e-6:
                    ax.text(.43,.83,'Exact-gauge LR ~ 0',transform=ax.transAxes)
            elif rr:
                coverage.append({'stage':stage,'processed':len(rr),'valid':0,'invalid':len(rr),'covered':0,'valid_not_covered':0,'fraction':None,'Wilson95_low':None,'Wilson95_high':None,
                                 'all_draws_definitely_covered_fraction':0.,'all_draws_possible_coverage_fraction':1.,
                                 'conditional_Air_MAE_nm':None,'conditional_Air_bias_nm':None,'boundary_cases':None})
            ax.axvline(3.841458820694124,color='crimson',ls='--');ax.set(title=f'{LABEL[stage]}\n{k}/{n} valid covered; {len(rr)-n} invalid / {len(rr)} total',xlabel='Profile LR at true height')
        fig.suptitle('Conditional local profile-set coverage; not full-global or hardware coverage');fig.tight_layout();fig.savefig(out/'profile_coverage.png',dpi=180);plt.close(fig)
        csvout(out/'coverage_table.csv',coverage)
        gg=[r for r in cases if r['stage']=='geometry' and 'same_spectrum_height_interval_nm' in r]
        if gg:
            fig,ax=plt.subplots(figsize=(9,5))
            for r in gg:
                truth=r['parameters'][0]-r['Air_error_nm'];lo,hi=np.asarray(r['same_spectrum_height_interval_nm'])-truth
                valid=r['unrestricted_success'] and not r['negative_unclipped_LR'];color='#3279ad' if valid else '#999999'
                ax.plot([lo,hi],[r['realization']+1]*2,color=color,lw=3)
                ax.plot(r['Air_error_nm'],r['realization']+1,'o',color=color)
            ax.axvline(0,color='crimson',ls='--',label='True height (evaluation only)')
            ax.set(xlabel='Air minus true Air (nm)',ylabel='Noise realization',
                   title='Exactly equal-spectrum height sets through fitted states\nNot full 95% confidence intervals; gray = fit termination not verified')
            ax.legend();fig.tight_layout();fig.savefig(out/'geometry_same_spectrum_height_sets.png',dpi=180);plt.close(fig)
    dump(out/'aggregation_manifest.json',{'witness_count':len(records),'winners':len(winners),'global_local_candidate_count':len(profiles),
          'coverage':coverage,'upstream_manifest':read(a.search/'run_manifest_all.json') if (a.search/'run_manifest_all.json').exists() else None,
          'upstream_stop_audit':read(a.search/'campaign_stop_audit.json') if (a.search/'campaign_stop_audit.json').exists() else None,
          'bounded_campaign_manifest':read(out/'campaign_manifest.json') if (out/'campaign_manifest.json').exists() else None,
          'script_sha256':sha(__file__),'interpretation':'No result here certifies a global maximum, exact 95% calibration, actual wedge optics, or experimental precision.'})
    print(json.dumps({'witness_count':len(records),'winners':[{'stage':r['stage'],'Dh_nm':r['Dh_nm'],'rho':r['rho']} for r in winners],'coverage':coverage},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
