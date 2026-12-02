"""Persist cross-artifact checks; does not relabel partial tests as full passes."""
import hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np
from run_validation import ROOT,HERE,save

BASE=ROOT/'work/04_results_and_datasets'
r1=BASE/'open_optics_validation_20261002_run01'
r2=BASE/'open_optics_validation_20261002_run02'
r3=BASE/'open_optics_validation_20261002_run03'
def read(folder,name):return json.loads((folder/name).read_text(encoding='utf-8'))

def main():
    p0=read(r2,'p0.json');p1=read(r1,'p1.json');dt=read(r3,'dtmm_quality.json')
    full=read(r3,'fullband_limit.json');spec=read(r2,'spectrometer_check.json')
    a=np.load(r3/'fullband_spectra.npz');pair=full['worst_observed_pair']
    spectra=np.vstack([a['truth'],a['candidates']]);i,j=pair['spectrum_indices_with_truth_first']
    rho=float(np.linalg.norm((spectra[i]-spectra[j])/a['sigma']))
    bestdt=next(x for x in dt if x['passes']==49 and x['diffraction']==1)
    initial=read(r1,'manifest.json')
    preserved={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
               for name,digest in initial['input_sha256'].items()}
    checks={'formal_and_baseline_and_user_survey_unchanged_before_report_update':all(preserved.values()),
        'P0_core_thresholds':p0['pass_core'],
        'dtmm_reflected_E_lt_1e_minus8':bestdt['relative_reflected_E_error']<1e-8,
        'dtmm_transmitted_E_lt_1e_minus8':bestdt['relative_transmitted_E_error']<1e-8,
        'dtmm_shared_flux_conservation_lt_1e_minus8':abs(bestdt['R_plus_T_from_E_angular_flux']-1)<1e-8,
        'fullband_strict_legacy_closure_lt_1e_minus9':full['legacy_strict_adapter_max_R_error']<1e-9,
        'fullband_strict_physical_closure_lt_1e_minus9':full['physical_raw_adapter_max_R_error']<1e-9,
        'reported_pair_rho_le_2':rho<=2.,
        'reported_pair_saved_spectrum_matches_score':abs(rho-pair['rho'])<1e-10,
        'reported_Dh_is_pair_gap_difference':abs(abs(pair['a_nm'][0]-pair['b_nm'][0])-full['observed_Dh_lower_bound_nm'])<1e-8,
        'saved_spectra_finite':bool(np.isfinite(spectra).all()),
        'P3_full_system_NOT_claimed':not full['all_other_solutions_excluded'] and not full['global_profile_interval_coverage_verified'],
        'P2_proxy_ILS_NOT_promoted':not spec['can_replace_old_ILS']}
    records=[]
    for folder in [r1,r2,r3]:
        for p in folder.iterdir():
            if p.is_file() and p.suffix in ['.json','.npz','.py'] and p.name!='audit.json':
                records.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    save(r3/'audit.json',{'checks':checks,'all_audit_checks_pass':all(checks.values()),'preserved_inputs':preserved,
        'stage_scope':{'P0':'core kernels and independent finite slab PASS; full project finite tilted 2D dtmm comparison not complete',
          'P1':'partial: circular finite beam, small wedge, ROI, assumed source, OAP and 1D exact tilt comparisons; no full relay/RF-top transfer',
          'P2':'diagnostics run; full instrument forward NOT released',
          'P3':'wideband ideal limit searched; actual system global identifiability NOT certified'},
        'superseded':['run01/dtmm_execution.json: unadapted release API failure',
          'run01/p0.json: energy summary selected wrong cases; use run02/p0.json',
          'run02/dtmm.json and dtmm_quality.json: independent comparator clipped valid angular modes; use run03',
          'run02/fullband_limit.json: interval envelope was not a pairwise Dh; use run03 pairwise-checked result'],
        'interrupted_optional_test':'dtmm diffraction=inf benchmark stopped after >10 minutes; no result claimed; corrected reference=1 homogeneous Fourier comparison passed',
        'scripts_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')},
        'artifacts':records})
    # Snapshot dependency metadata in the result folder, not in the formal environment.
    packages=json.loads(subprocess.check_output([sys.executable,'-m','pip','list','--format=json'],text=True))
    save(r3/'environment_packages.json',packages)
    print(json.dumps(checks,indent=2),flush=True)
    if not all(checks.values()):raise SystemExit(1)

if __name__=='__main__':main()
