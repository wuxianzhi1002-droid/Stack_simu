"""Audit v72's completed 400 nm/56-order Huygens batch and rebuild final metrics.
Uses stored v71/v72 PSFs, performs only chief-ray dispersion checks (no Huygens)."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, sys, traceback
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
CODE=Path(__file__).resolve().parent
OUT=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v75'
V71=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71'
V71CODE=ROOT/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v71'
V72=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v72'
V72CODE=ROOT/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v72'
V68=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68'
V53=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v53'
V57MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'
V72MODEL=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v72/fixed_v57_181node_full_core_400nm_order56.zmx'
V8=ROOT/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v8'
TASK='TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
REPORT='REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
FIBER_Y=[-1.6,-0.8,0.0,0.8,1.6]
WAVE=400.0; ORDER=56; PIXEL_UM=9.0; SUBPIXEL_UM=0.5
ROOT_SCRIPT='run_181node_core_huygens_resume.py'

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def dump(p,obj):
    Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def fwhm_profile(x,y):
    x=np.asarray(x,dtype=float); y=np.asarray(y,dtype=float)
    if len(y)<3 or not np.isfinite(y).all() or y.max()<=0: return None
    peak=int(np.argmax(y)); half=float(y[peak]/2)
    left=next((i for i in range(peak-1,-1,-1) if y[i]<half<=y[i+1]),None)
    right=next((i for i in range(peak,len(y)-1) if y[i]>=half>y[i+1]),None)
    if left is None or right is None: return None
    xl=x[left]+(half-y[left])*(x[left+1]-x[left])/(y[left+1]-y[left])
    xr=x[right]+(half-y[right])*(x[right+1]-x[right])/(y[right+1]-y[right])
    return float(xr-xl)
def load_pixel(path):
    with np.load(path) as z:
        p=np.asarray(z['pixel_power'],dtype=np.float64)
        ix=np.asarray(z['pixel_ix'],dtype=np.int64); iy=np.asarray(z['pixel_iy'],dtype=np.int64)
        x=np.asarray(z['detector_pixel_center_x_um'],dtype=np.float64)
        y=np.asarray(z['detector_pixel_center_y_um'],dtype=np.float64)
    if p.shape!=(len(iy),len(ix)) or x.shape!=(len(ix),) or y.shape!=(len(iy),): raise ValueError(f'pixel shape mismatch: {path}')
    if not (np.isfinite(p).all() and np.isfinite(x).all() and np.isfinite(y).all()) or np.any(p<0) or p.sum()<=0: raise ValueError(f'pixel array invalid: {path}')
    return p,ix,iy,x,y
def profile_lsf(power,x,y,pminus_mm,pplus_mm,step_nm):
    d=(np.asarray(pplus_mm)-np.asarray(pminus_mm))/(2*step_nm)*1000.0
    mag=float(np.linalg.norm(d)); dhat=d/mag
    xx,yy=np.meshgrid(x,y); center=(np.asarray(pminus_mm)+np.asarray(pplus_mm))*500.0
    coord=(xx-center[0])*dhat[0]+(yy-center[1])*dhat[1]
    bins=np.floor((coord+PIXEL_UM/2)/PIXEL_UM).astype(int)
    b=np.arange(int(bins.min()),int(bins.max())+1)
    prof=np.asarray([power[bins==q].sum() for q in b],dtype=np.float64)
    fw=fwhm_profile(b*PIXEL_UM,prof)
    return d,mag,center,b,prof,fw,(None if fw is None else float(fw/mag))
def centroid(power,x,y):
    xx,yy=np.meshgrid(x,y); s=float(power.sum())
    return [float((power*xx).sum()/s),float((power*yy).sum()/s)]
def align_l1(a,ix_a,iy_a,b,ix_b,iy_b):
    ma={(int(y),int(x)):float(a[j,i]) for j,y in enumerate(iy_a) for i,x in enumerate(ix_a)}
    mb={(int(y),int(x)):float(b[j,i]) for j,y in enumerate(iy_b) for i,x in enumerate(ix_b)}
    keys=set(ma)|set(mb); l1=sum(abs(ma.get(k,0.0)-mb.get(k,0.0)) for k in keys)
    return float(l1/max(sum(abs(v) for v in ma.values()),1e-300))
def verify_inputs():
    cp=V72/'continuation.json'; pre=V72/'recovery_preflight.json'
    j=json.loads(cp.read_text(encoding='utf-8')); audit=json.loads(pre.read_text(encoding='utf-8'))
    if j.get('task_id')!=TASK or j.get('report_id')!=REPORT: raise ValueError('v72 TASK_ID/REPORT_ID mismatch')
    if len(j.get('fields',[]))!=905 or j.get('errors'): raise ValueError(f"v72 incomplete/has errors: {len(j.get('fields',[]))}/{len(j.get('errors',[]))}")
    if j.get('status')!='Huygens case 905/905 completed': raise ValueError(f"unexpected v72 terminal checkpoint: {j.get('status')}")
    if audit.get('task_id')!=TASK or audit.get('report_id')!=REPORT or audit.get('imported_completed_fields')!=552 or audit.get('errors')!=0: raise ValueError('v72 recovery preflight identity/count mismatch')
    imported=audit.get('imported_files',[])
    if len(imported)!=1656: raise ValueError(f'expected 1656 imported v71 files, got {len(imported)}')
    verified=[]; seen=set(); per_fiber={i:0 for i in range(1,6)}
    for k,r in enumerate(j['fields'],1):
        f=int(r['fiber']); n=int(r['node']); key=(f,n)
        if key in seen or not (1<=f<=5 and 1<=n<=181): raise ValueError(f'duplicate/out-of-range node {key}')
        seen.add(key); per_fiber[f]+=1
        if n!=sum(1 for q in j['fields'][:k] if int(q['fiber'])==f): raise ValueError(f'node order gap at case {k}')
        if abs(float(r['area_weight'])-1/181)>1e-14: raise ValueError(f'area weight mismatch at {key}')
        g=r['grid']
        if g.get('shape_yx')!=[256,256] or not g.get('finite') or not np.isfinite(float(g['integrated_sum_um2'])) or float(g['integrated_sum_um2'])<=0: raise ValueError(f'grid gate failed {key}')
        if abs(float(g['dx_um'])-.5)>1e-12 or abs(float(g['dy_um'])-.5)>1e-12 or float(r['chief_center_delta_um'])>0.001: raise ValueError(f'sampling/center gate failed {key}')
        for typ,keyname,ext in [('npz','npz','npz'),('cfg','cfg','CFG'),('text','text','txt')]:
            p=(ROOT/Path(r[keyname])).resolve()
            expected=f'huygens_400nm_order56_f{f:02d}_n{n:03d}.{ext}'.lower()
            if p.name.lower()!=expected or not p.is_file(): raise ValueError(f'file missing/name mismatch {key} {typ}')
            entry={'path':p.relative_to(ROOT).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p),'role':typ,'fiber':f,'node':n}
            verified.append(entry)
            if typ=='npz':
                with np.load(p) as z:
                    dat=np.asarray(z['intensity_yx'],dtype=np.float64); xg=np.asarray(z['x_local_um']); yg=np.asarray(z['y_local_um'])
                if dat.shape!=(256,256) or xg.shape!=(256,) or yg.shape!=(256,) or not np.isfinite(dat).all() or dat.sum()<=0: raise ValueError(f'PSF NPZ invalid {key}')
    if per_fiber!={i:181 for i in range(1,6)}: raise ValueError(f'fiber node counts invalid: {per_fiber}')
    # Verify every imported v71 hash against the recovery ledger.
    for q in imported:
        p=ROOT/Path(q['path'])
        if not p.is_file() or p.stat().st_size!=int(q['size_bytes']) or sha(p)!=q['sha256']: raise ValueError(f'imported v71 hash mismatch: {q["path"]}')
    # Verify frozen inputs and model identity against the checkpoint's hashes.
    for rel,h in j.get('input_sha256',{}).items():
        p=ROOT/Path(rel)
        if not p.is_file() or sha(p)!=h: raise ValueError(f'v72 frozen input SHA mismatch: {rel}')
    model_sha=sha(V57MODEL)
    old68=json.loads((V68/'full_core_huygens_400nm.json').read_text(encoding='utf-8'))
    if old68.get('input_sha256',{}).get('work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx')!=model_sha: raise ValueError('v68 local-dispersion anchor does not use the same v57 model hash')
    if not V72MODEL.is_file(): raise FileNotFoundError(V72MODEL)
    generated=[{'path':p.relative_to(ROOT).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p),'role':'v72_generated'} for p in sorted(V72.glob('huygens_*')) if p.is_file()]
    if len([p for p in generated if p['path'].endswith('.npz')])!=353: raise ValueError('v72 must contain exactly 353 new Huygens NPZs')
    if len([p for p in generated if p['path'].endswith('.CFG')])!=353 or len([p for p in generated if p['path'].endswith('.txt')])!=353: raise ValueError('v72 must contain exactly 353 new CFG/TXT files')
    evidence=[(V71/'continuation.json','v71_checkpoint'),(V71CODE/'run_181node_core_huygens_400nm.py','v71_source'),
      (V71CODE/'REPRODUCTION.md','v71_reproduction'),(ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v71_console.log','v71_console_exit_evidence'),
      (V71/'huygens_400nm_order56_f04_n010.CFG','v71_uncompleted_next_case_cfg'),(V72/'continuation.json','v72_checkpoint'),
      (V72/'recovery_preflight.json','v72_import_hash_ledger'),(V72CODE/'recovery_notes.txt','v72_recovery_notes'),
      (V72CODE/'run_181node_core_huygens_resume.py','v72_source'),(V72CODE/'REPRODUCTION.md','v72_reproduction'),
      (ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v72_console.log','v72_postprocess_failure_log'),
      (V72MODEL,'v72_saved_model'),(V57MODEL,'frozen_v57_model'),
      (V68/'full_core_huygens_400nm.json','v68_dispersion_anchor')]
    for k in range(1,6): evidence.append((V68/f'pixel_integrated_fiber{k}_400nm_order56.npz','v68_pixel_anchor'))
    for p,role in evidence:
        if not p.is_file(): raise FileNotFoundError(p)
        verified.append({'path':p.relative_to(ROOT).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p),'role':role})
    for k in range(1,6):
        p=V72/f'pixel_integrated_fiber{k}_400nm_order56.npz'
        if not p.is_file(): raise FileNotFoundError(p)
        verified.append({'path':p.relative_to(ROOT).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p),'role':'v72_pixel_response'})
    return j,audit,verified,generated,old68,model_sha

def main():
    if any(OUT.iterdir()): raise FileExistsError(OUT)
    OUT.mkdir(parents=True,exist_ok=True)
    report={'task_id':TASK,'report_id':REPORT,'version':'v75','phase':'P2 400 nm/order56 full-core Huygens postprocessing recovery',
      'started_utc':datetime.now(timezone.utc).isoformat(),'status':'preflight','errors':[],
      'qualification_boundary':'400 nm/order 56 anchor only; not fullband qualification. Source-node sets 37/91/181 are nonnested; density comparisons are sensitivity checks, not strict quadrature convergence.',
      'prior_v71_exit_reason':'unknown; PIDs 25332 and 1848 disappeared after case 552/905; no exit code or cause was persisted.',
      'v72_postprocess_failure':'final SHA collection referenced missing filename run_181node_core_huygens_400nm.py instead of run_181node_core_huygens_resume.py; all 905 Huygens cases and five pixel response NPZ files were already saved.',
      'huygens_rerun':False,'v71_inputs_modified':False}
    app=None
    try:
        j,audit,verified,generated,old68,model_sha=verify_inputs()
        report['preflight']={'v72_fields':len(j['fields']),'errors':len(j['errors']),'imported_v71_files':len(audit['imported_files']),
          'v71_per_file_hashes_verified':True,'v72_per_file_hashes_verified':True,'all_905_arrays_finite_nonzero':True,
          'fiber_node_counts':{str(i):181 for i in range(1,6)},'v57_model_sha256':model_sha,'v72_model_sha256':sha(V72MODEL)}
        report['input_files']=verified+generated
        report['reused_dispersion_anchor']={'source':'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v68/full_core_huygens_400nm.json',
          'same_v57_model_sha256':model_sha,'wavelength_nm':400,'order':56,'difference_step_nm':0.005}
        # Use a single new local ZOS-API application only for chief-ray dispersion checks; no PSF analyses are run.
        sys.path.insert(0,str(V8)); import native_common as nc
        report['prelaunch_opticstudio_processes']=nc.processes()
        if report['prelaunch_opticstudio_processes']: raise RuntimeError('OpticStudio process exists; refuse dispersion-only launch')
        Z,app=nc.connect(); system=app.PrimarySystem
        system.LoadFile(str(V72MODEL),False)
        geo=json.loads((V53/'native_candidate_replay.json').read_text(encoding='utf-8'))
        surfaces=geo['native_model']['surface_table']
        detector=int(next(q['surface'] for q in surfaces if q['name']=='Fixed_8192_detector'))
        grating=int(next(q['surface'] for q in surfaces if q['name']=='Echelle_79lpm'))
        R,origin=nc.frame(system,detector)
        if np.max(np.abs(R-np.eye(3)))>1e-12 or np.linalg.norm(origin)>1e-9: raise ValueError('detector frame mismatch')
        directions=np.tile([[0.0,0.0,1.0]],(5,1)); origins=np.asarray([[0.0,y,0.0] for y in FIBER_Y])
        dispersions={}
        for step in (0.005,0.0025):
            rays=[]
            for sign in (-1,1):
                system.SystemData.Wavelengths.GetWavelength(1).Wavelength=(WAVE+sign*step)/1000.0
                system.LDE.GetSurfaceAt(grating).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=ORDER
                system.UpdateStatus(); rays.append(nc.batch(Z,system,origins,directions,detector))
            per=[]
            for k in range(5):
                pminus=(R.T@(rays[0][k,3:6]-origin))[:2]
                pplus=(R.T@(rays[1][k,3:6]-origin))[:2]
                d=(pplus-pminus)/(2*step)*1000.0
                per.append({'fiber':k+1,'pminus_mm':pminus.tolist(),'pplus_mm':pplus.tolist(),
                            'dispersion_vector_um_per_nm':d.tolist(),'dispersion_um_per_nm':float(np.linalg.norm(d)),
                            'direction_unit':(d/np.linalg.norm(d)).tolist()})
            dispersions[str(step)]={'step_nm':step,'same_order':ORDER,'fibers':per}
        for a,b in zip(dispersions['0.005']['fibers'],dispersions['0.0025']['fibers']):
            a['step_magnitude_relative_change_vs_halfstep']=float(abs(a['dispersion_um_per_nm']-b['dispersion_um_per_nm'])/b['dispersion_um_per_nm'])
            a['step_direction_angle_deg']=float(np.degrees(np.arccos(np.clip(np.dot(a['direction_unit'],b['direction_unit']),-1,1))))
        report['local_dispersion_step_check']=dispersions
        anchor=old68['dispersion_and_preliminary_lsf']['fibers']
        report['v68_dispersion_anchor_comparison']=[{'fiber':q['fiber'],'v68_um_per_nm':q['dispersion_um_per_nm'],
          'v75_step005_um_per_nm':dispersions['0.005']['fibers'][q['fiber']-1]['dispersion_um_per_nm'],
          'relative_difference':float(abs(q['dispersion_um_per_nm']-dispersions['0.005']['fibers'][q['fiber']-1]['dispersion_um_per_nm'])/q['dispersion_um_per_nm'])} for q in anchor]
        pixel=[]; old_pix=[]
        for k in range(1,6):
            p,ix,iy,x,y=load_pixel(V72/f'pixel_integrated_fiber{k}_400nm_order56.npz')
            pxold,ixold,iyold,xold,yold=load_pixel(V68/f'pixel_integrated_fiber{k}_400nm_order56.npz')
            pminus=dispersions['0.005']['fibers'][k-1]['pminus_mm']; pplus=dispersions['0.005']['fibers'][k-1]['pplus_mm']
            d,mag,c,bins,prof,fw,fw_nm=profile_lsf(p,x,y,pminus,pplus,0.005)
            d2,mag2,*_=profile_lsf(p,x,y,dispersions['0.0025']['fibers'][k-1]['pminus_mm'],dispersions['0.0025']['fibers'][k-1]['pplus_mm'],0.0025)
            cc=centroid(p,x,y); diff=align_l1(p,ix,iy,pxold,ixold,iyold)
            oldsum=float(pxold.sum()); new_sum=float(p.sum())
            oldfw=float(anchor[k-1]['fwhm_nm'])
            pixel.append({'fiber':k,'path':f'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v72/pixel_integrated_fiber{k}_400nm_order56.npz',
              'shape_yx':list(p.shape),'raw_pixel_power_sum':new_sum,'centroid_um':cc,'local_dispersion_um_per_nm':mag,
              'fwhm_um':fw,'fwhm_nm':fw_nm,'fwhm_nm_using_halfstep_dispersion':None if fw is None else float(fw/mag2),
              'profile_bins':bins.tolist(),'profile_raw_power':prof.tolist(),'v68_91node_raw_power_sum':oldsum,
              'raw_power_relative_change':float((new_sum-oldsum)/oldsum),'pixel_map_relative_L1_change_vs_v68':diff,
              'v68_91node_fwhm_nm':oldfw,'fwhm_absolute_change_nm_vs_v68':None if fw_nm is None else abs(fw_nm-oldfw),
              'fwhm_relative_change_vs_v68':None if fw_nm is None else abs(fw_nm-oldfw)/oldfw,
              'resolution_limit_pass_at_this_anchor':bool(fw_nm is not None and fw_nm<=0.020)})
        report['pixel_integration']={'pixel_um':PIXEL_UM,'subpixel_um':SUBPIXEL_UM,'normalize':False,'fibers':pixel,
          'all_five_pixel_arrays_validated':True,'fwhm_scope':'400 nm/order56 local projected LSF only; extraction and step/window convergence remain pending'}
        report['numeric_gate_summary']={'all_five_anchor_fwhm_le_0_020nm':all(x['resolution_limit_pass_at_this_anchor'] for x in pixel),
          'power_change_limit_1pct':all(abs(x['raw_power_relative_change'])<=0.01 for x in pixel),
          'fwhm_change_limit_abs_0_0005nm_and_relative_3pct':all(x['fwhm_absolute_change_nm_vs_v68'] is not None and x['fwhm_absolute_change_nm_vs_v68']<=0.0005 and x['fwhm_relative_change_vs_v68']<=0.03 for x in pixel),
          'strict_source_integral_convergence_proven':False,'reason':'37/91/181 equal-area source-node sets are nonnested; image-map L1 differences are retained as sensitivity, not convergence proof.'}
        report['status']='905/905 Huygens inputs verified; dispersion-only checks, pixel-LSF reconstruction, and manifest completed'
    except Exception:
        report['errors'].append(traceback.format_exc()); report['status']='postprocess failed; preserve partial v75 output'
    finally:
        if app is not None:
            try: app.CloseApplication(); report['dispersion_application_closed']=True
            except Exception: report['dispersion_application_close_error']=traceback.format_exc()
        report['finished_utc']=datetime.now(timezone.utc).isoformat()
        report['source_sha256']={p.name:sha(p) for p in (CODE/'audit_and_rebuild.py',CODE/'REPRODUCTION.md') if p.is_file()}
        dump(OUT/'reconstructed_report.json',report); dump(OUT/'continuation.json',report)
        files=[]
        for p in sorted(q for q in OUT.rglob('*') if q.is_file() and q.name!='delivery_manifest.json'):
            files.append({'path':p.relative_to(ROOT).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha(p)})
        dump(OUT/'delivery_manifest.json',{'task_id':TASK,'report_id':REPORT,'version':'v75','files':files,
          'input_files':report.get('input_files',[]),'task_validation_scope':'400 nm/order56 anchor only; not fullband qualification'})
    return 0 if report['status'].startswith('905/905') and not report['errors'] else 1

if __name__=='__main__': raise SystemExit(main())
