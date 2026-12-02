"""P0 independent v8: finite native prism and full core reflective relay."""
from __future__ import annotations
import argparse,json,sys,traceback
from datetime import datetime,timezone
import numpy as np
from native_common import *

def prism(Z,s,c):
    m=material_block(c['catalog'],c['material']); result={'material':m,'cases':[]}
    for w in c['wavelength_um']:
        s.New(False); s.SystemData.MaterialCatalogs.AddCatalog(c['catalog'])
        s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w
        s.LDE.GetSurfaceAt(0).Thickness=100
        insert(Z,s,1,thick=80,mat=c['material'],semi=80,comment='Finite prism entrance')
        cb(Z,s,2,tx=c['prism_apex_deg'])
        insert(Z,s,3,thick=100,semi=80,comment='Finite prism exit; 30deg wedge')
        s.UpdateStatus()
        n=index(m,w); alpha=np.arcsin(n*np.sin(np.deg2rad(c['prism_apex_deg']/2)))
        direction=np.array([0.,-np.sin(alpha),np.cos(alpha)])
        origin=np.array([0.,100*np.tan(alpha),0.])
        a=batch(Z,s,[origin],[direction],1); b=batch(Z,s,[origin],[direction],3); e=batch(Z,s,[origin],[direction],4)
        n1=frame(s,1)[0][:,2]; n2=frame(s,3)[0][:,2]
        expected=refract(refract(direction,n1,1,n),n2,n,1)
        actual=e[0,3:6]-b[0,3:6]; length=float(np.linalg.norm(actual)); actual/=length
        err=float(np.arctan2(np.linalg.norm(np.cross(actual,expected)),actual@expected))
        result['cases'].append({'wavelength_um':w,'index_catalog':n,'input_direction':direction.tolist(),
            'expected_output':expected.tolist(),'native_output_from_endpoints':actual.tolist(),'angle_error_rad':err,
            'raw_entrance':a.tolist(),'raw_exit':b.tolist(),'raw_detector':e.tolist(),
            'positive_exit_segment_mm':length,'pass':bool(err<=1e-7 and np.all(e[:,1:3]==0)),
            'surfaces':table(s)})
    path=MODELS/'p0_native_finite_prism.zmx'; s.SaveAs(str(path)); result['model']=str(path); result['model_sha256']=sha(path)
    return result

def relay(Z,s,c):
    q=c['relay']; s.New(False); s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4
    # Two true paraboloids, parent axes parallel. Aperture uses separate decentered stop planes.
    s.LDE.GetSurfaceAt(0).Thickness=500
    insert(Z,s,1,thick=-250,mat='MIRROR',radius=-1000,conic=-1,semi=70,comment='R1 parent paraboloid; footprint x50')
    cb(Z,s,2,dx=q['mirror2_parent_x_mm'])
    insert(Z,s,3,thick=50,mat='MIRROR',radius=100,conic=-1,semi=15,comment='R2 parent paraboloid; offaxis footprint x=-5')
    s.UpdateStatus(); allruns=[]; npz={}
    for nn in q['source_nodes']:
        src=disk(nn)*q['core_radius_mm']; ang=disk(q['angular_nodes'])*q['nominal_na']
        for j,y in enumerate(q['fiber_center_y_mm'],1):
            origins=np.column_stack((np.repeat(src[:,0],len(ang)),np.repeat(src[:,1]+y,len(ang)),np.zeros(nn*len(ang))))
            # Global chief points at x50 on R1, preserving parallel fiber local axes by one common rotation.
            ax=np.tile(ang,(nn,1)); dx=ax[:,0]+.1
            directions=np.column_stack((dx,ax[:,1],np.sqrt(1-dx*dx-ax[:,1]*ax[:,1])))
            r1=batch(Z,s,origins,directions,1); r2=batch(Z,s,origins,directions,3); image=batch(Z,s,origins,directions,4)
            p1=r1[:,3:6]; p2=r2[:,3:6]
            accept=(np.linalg.norm(p1[:,:2]-[50,0],axis=1)<=q['mirror1_clear_radius_mm'])&(np.linalg.norm(p2[:,:2]-[50,0],axis=1)<=q['mirror2_clear_radius_mm'])&(image[:,1]==0)
            # Physical early-obstruction test: input segment at R2 parent plane must miss finite R2 aperture.
            t=(250-origins[:,2])/directions[:,2]; at=origins[:,:2]+t[:,None]*directions[:,:2]
            blocked=np.linalg.norm(at-[50,0],axis=1)<=q['mirror2_clear_radius_mm']; accept &= ~blocked
            centroid=np.mean(image[accept,3:5],axis=0) if accept.any() else [float('nan')]*2
            allruns.append({'source_nodes':nn,'j':j,'rays':len(origins),'accepted_fraction':float(np.mean(accept)),
                            'image_centroid_xy_global_mm':np.asarray(centroid).tolist(),
                            'image_extent_xy_mm':np.ptp(image[accept,3:5],axis=0).tolist() if accept.any() else None,
                            'input_blocked_by_R2_fraction':float(np.mean(blocked)),
                            'native_error_codes':np.unique(image[:,1],return_counts=True)[0].tolist()})
            npz[f'n{nn}_j{j}']=np.column_stack((origins,directions,r1,r2,image,accept))
    path=MODELS/'p0_native_two_paraboloid_relay.zmx'; s.SaveAs(str(path))
    np.savez_compressed(OUT/'p0_relay_rays.npz',**npz)
    return {'cases':allruns,'surfaces':table(s),'model':str(path),'model_sha256':sha(path),
            'qualification':'Native geometry seed diagnostic; 0.1x not assumed passed. No PSF or spectral qualification.'}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--config',type=Path,default=CODE/'config_p0.json'); p.add_argument('--identity-check-only',action='store_true'); a=p.parse_args()
    try: c=json.loads(a.config.read_text(encoding='utf-8')); ident=identity(c,a.config)
    except Exception as ex: print(json.dumps({'identity_pass':False,'error':str(ex)})); return 2
    if a.identity_check_only: print(json.dumps({'identity_pass':True,**ident})); return 0
    if (OUT/'p0_native_report.json').exists(): raise FileExistsError('preserve previous run; independent version required')
    r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'executable':sys.executable,
       'source_sha256':{x.name:sha(x) for x in CODE.iterdir() if x.is_file()},'errors':[]}; app=None
    try:
        r['prelaunch_processes']=processes()
        if r['prelaunch_processes']: raise RuntimeError('existing OpticStudio; no new launch')
        OUT.mkdir(parents=True,exist_ok=True); MODELS.mkdir(parents=True,exist_ok=True)
        prior=ROOT/'work/04_results_and_datasets/multifiber_echelle_zemax_20261101_v6/p0_native_grating_trace.json'
        old=json.loads(prior.read_text(encoding='utf-8')); oldcode=ROOT/'work/02_analysis_code/multifiber_echelle_zemax_20261101_v6'
        r['v6_audit']={'report_path':str(prior),'report_sha256':sha(prior),'all_source_sha256':{x.name:sha(x) for x in oldcode.iterdir() if x.is_file()},
          'entry_matches':sha(oldcode/'run_native_grating_p0.py')==old['entry_sha256'],'config_matches':sha(oldcode/'config_p0.json')==old['config_sha256'],
          'model_matches':sha(old['model_path'])==old['model_sha256'],'six_direction_tests_pass':old['all_case_direction_checks_pass']}
        r['rejected_materials']=[material_block('MISC','F_SILICA'),material_block('MISC','CAF2')]
        Z,app=connect(); r['owned_instance_processes']=processes(); r['opticstudio_version']=str(app.OpticStudioVersion)
        r['prism']=prism(Z,app.PrimarySystem,c); dump(OUT/'p0_prism_checkpoint.json',r['prism'])
        r['relay']=relay(Z,app.PrimarySystem,c)
    except Exception: r['errors'].append(traceback.format_exc())
    finally:
        if app is not None: app.CloseApplication(); r['owned_application_closed']=True
        r['finished_utc']=datetime.now(timezone.utc).isoformat(); dump(OUT/'p0_native_report.json',r)
    print(json.dumps({k:r.get(k) for k in ['task_id','report_id','errors','finished_utc']},ensure_ascii=False))
    return 0 if not r['errors'] else 1
if __name__=='__main__': raise SystemExit(main())
