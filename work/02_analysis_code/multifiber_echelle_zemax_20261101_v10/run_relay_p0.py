"""Native finite offaxis relay with exact rotated extended source/NA samples."""
from pathlib import Path
import sys,importlib.util,json,argparse,traceback,math
from datetime import datetime,timezone
import numpy as np
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]
V9=CODE.with_name('multifiber_echelle_zemax_20261101_v9')
sp=importlib.util.spec_from_file_location('frozen_v9',V9/'run_p0_native.py'); v9=importlib.util.module_from_spec(sp); sp.loader.exec_module(v9)
nc=v9.nc
nc.CODE=CODE; nc.VERSION=CODE.name; nc.OUT=ROOT/'work/04_results_and_datasets'/CODE.name; nc.MODELS=ROOT/'work/01_simulation_models'/CODE.name
OUT=nc.OUT; MODELS=nc.MODELS
def clean(x):
    if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    if isinstance(x,float) and not math.isfinite(x): return None
    return x
def dump(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(clean(x),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def aperture(Z,q,x,r):
    a=q.ApertureData.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.CircularAperture)
    a._S_CircularAperture.MaximumRadius=r; a._S_CircularAperture.MinimumRadius=0
    a._S_CircularAperture.ApertureXDecenter=x; a._S_CircularAperture.ApertureYDecenter=0
    q.ApertureData.ChangeApertureTypeSettings(a)
def build(Z,s,c):
    s.New(False); s.LDE.GetSurfaceAt(0).Thickness=500
    q=nc.insert(Z,s,1,thick=-250,mat='MIRROR',radius=-1000,conic=-1,semi=70,comment='R1 finite circular OAP segment center x50 radius8')
    aperture(Z,q,50,c['mirror_clear_radius_mm'])
    nc.cb(Z,s,2,dx=55)
    q=nc.insert(Z,s,3,thick=50,mat='MIRROR',radius=100,conic=-1,semi=15,comment='R2 finite OAP segment local x-5 radius8')
    aperture(Z,q,-5,c['mirror_clear_radius_mm']); s.UpdateStatus()
def source(c,nn,na,boundary=False):
    theta=math.atan2(50,498.75); co,si=math.cos(theta),math.sin(theta)
    R=np.array([[co,0,si],[0,1,0],[-si,0,co]])
    if boundary:
        a=np.arange(72)*2*np.pi/72
        src=np.vstack(([0,0],np.column_stack((np.cos(a),np.sin(a)))*c['core_radius_mm']))
        ang=np.vstack(([0,0],np.column_stack((np.cos(a[::6]),np.sin(a[::6])))*na))
    else: src=nc.disk(nn)*c['core_radius_mm']; ang=nc.disk(c['angular_nodes'])*na
    local_o=np.column_stack((np.repeat(src[:,0],len(ang)),np.repeat(src[:,1],len(ang)),np.zeros(len(src)*len(ang))))
    aa=np.tile(ang,(len(src),1)); local_d=np.column_stack((aa,np.sqrt(1-np.sum(aa*aa,axis=1))))
    return local_o@R.T,local_d@R.T,local_o,local_d,R
def obscured_by_secondary(o,d,p1,r):
    # Exact intersection of incoming segment with finite R2 paraboloid, before R1.
    x=o[:,0]-55; y=o[:,1]; z=o[:,2]-250
    A=(d[:,0]**2+d[:,1]**2)/200
    B=(x*d[:,0]+y*d[:,1])/100-d[:,2]
    C=(x*x+y*y)/200-z; disc=B*B-4*A*C
    blocked=np.zeros(len(o),dtype=bool)
    for sign in (-1,1):
        t=(-B+sign*np.sqrt(np.maximum(0,disc)))/(2*np.maximum(A,1e-30))
        p=o+t[:,None]*d
        before=np.einsum('ij,ij->i',p1-o,d)
        blocked|=(disc>=0)&(t>0)&(t<before)&(np.sum((p[:,:2]-[50,0])**2,axis=1)<=r*r)
    return blocked
def main():
    p=argparse.ArgumentParser(); p.add_argument('--config',type=Path,default=CODE/'config_p0.json'); p.add_argument('--identity-check-only',action='store_true'); a=p.parse_args()
    try: c=json.loads(a.config.read_text()); ident=nc.identity(c,a.config)
    except Exception as ex: print(json.dumps({'identity_pass':False,'error':str(ex)})); return 2
    if a.identity_check_only: print(json.dumps({'identity_pass':True,**ident})); return 0
    if (OUT/'relay_report.json').exists(): raise FileExistsError('preserve run')
    r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':{x.name:nc.sha(x) for x in CODE.iterdir() if x.is_file()},
       'frozen_dependencies':{str(x.relative_to(ROOT)):nc.sha(x) for x in [V9/'run_p0_native.py',v9.V8/'native_common.py',v9.V8/'run_p0_native.py']},
       'cases':[],'boundaries':[],'errors':[]}; app=None
    try:
        r['prelaunch_processes']=nc.processes()
        if r['prelaunch_processes']: raise RuntimeError('existing OpticStudio')
        OUT.mkdir(parents=True,exist_ok=True); MODELS.mkdir(parents=True,exist_ok=True)
        Z,app=nc.connect(); r['owned_processes']=nc.processes(); s=app.PrimarySystem; build(Z,s,c)
        arrays={}
        for na in [c['nominal_na']]+c['stress_na']:
            for nn in c['source_nodes'] if na==c['nominal_na'] else [91]:
                for j,y in enumerate(c['fiber_center_y_mm'],1):
                    o,d,lo,ld,R=source(c,nn,na); o+=np.array([0,y,0]); p1=nc.batch(Z,s,o,d,1); p2=nc.batch(Z,s,o,d,3); im=nc.batch(Z,s,o,d,4)
                    blocked=obscured_by_secondary(o,d,p1[:,3:6],c['mirror_clear_radius_mm'])
                    acc=(im[:,0]==1)&(im[:,1]==0)&(im[:,2]==0)&(~blocked)
                    aout=np.column_stack((o,d,p1,p2,im,acc)); arrays[f'na{na}_n{nn}_j{j}']=aout
                    row={'j':j,'na':na,'nodes':nn,'rays':len(o),'accepted_fraction':float(acc.mean()),'occluded_fraction':float(blocked.mean()),
                         'native_error_fraction':float(np.mean(im[:,1]!=0)),'native_vignette_fraction':float(np.mean(im[:,2]!=0)),
                         'centroid_xy_mm':np.mean(im[acc,3:5],axis=0).tolist() if acc.any() else None,
                         'extent_xy_mm':np.ptp(im[acc,3:5],axis=0).tolist() if acc.any() else None,
                         'source_local_radius_max_mm':float(np.linalg.norm(lo[:,:2],axis=1).max()),
                         'actual_sampled_na_max':float(np.linalg.norm(ld[:,:2],axis=1).max()),'local_to_global_rotation':R.tolist(),
                         'source_area_weight':1/nn,'angular_projected_solid_angle_weight':1/c['angular_nodes'],
                         'weight_definition':'equal area in source disk and equal area in local direction-cosine disk; uniform radiance cos(theta)dOmega=du dv'}
                    r['cases'].append(row)
                dump(OUT/'relay_checkpoint.json',r)
        for j,y in enumerate(c['fiber_center_y_mm'],1):
            o,d,lo,ld,R=source(c,91,c['nominal_na'],True); o+=np.array([0,y,0]); im=nc.batch(Z,s,o,d,4)
            arrays[f'boundary_j{j}']=np.column_stack((lo,ld,im))
            chief=im[::13,3:6]; center=chief[0]; edge=chief[1:]
            r['boundaries'].append({'j':j,'core_boundary_points':72,'angular_boundary_points':12,'source_local_radius_max_mm':float(np.linalg.norm(lo[:,:2],axis=1).max()),
              'actual_na_max':float(np.linalg.norm(ld[:,:2],axis=1).max()),'center_mm':center.tolist(),'full_boundary_image_extent_xy_mm':np.ptp(edge[:,:2],axis=0).tolist(),
              'point_magnification_radial_minmax':(np.linalg.norm(edge-center,axis=1)/.2).tolist(),'all_native_success':bool(np.all(im[:,:3]==[1,0,0]))})
        path=MODELS/'p0_finite_OAP_relay_rotated_source.zmx'; s.SaveAs(str(path)); r['model_path']=str(path); r['model_sha256']=nc.sha(path)
        r['surface_table']=nc.table(s); np.savez_compressed(OUT/'relay_joint_rays.npz',**arrays)
        r['relay_nominal_geometry_acceptance_pass']=all(a['accepted_fraction']>=.95 for a in r['cases'] if a['na']==c['nominal_na'])
        r['limitations']=['Relay-only acceptance; no spectrometer collimator/detector acceptance yet.','No spectral PSF or FWHM qualification.','Mirror reflectivity ideal, wavelength independent.','Finite sample integration is not a continuous exhaustive ray proof.']
        dump(OUT/'source_and_na.json',{'source':'full circular 400um plane orthogonal to common fiber local z','config':c,'local_to_global_rotation':R.tolist(),'source_weights':'uniform radiance; see per-case explicit weights','arrays_columns':'o_xyz,d_lmn,p1(success,error,vignette,global_xyz,api_lmn),p2(...),image(...),accepted'})
        dump(OUT/'continuation.json',{**ident,'status':'P0 relay geometry diagnostics complete','next':'P1 native common geometry grating/prisms/camera, spectral PSF not qualified','model_path':str(path),'source_sha256':r['source_sha256']})
    except Exception: r['errors'].append(traceback.format_exc())
    finally:
        if app is not None: app.CloseApplication(); r['owned_application_closed']=True
        r['finished_utc']=datetime.now(timezone.utc).isoformat(); dump(OUT/'relay_report.json',r)
    print(json.dumps({k:r.get(k) for k in ['task_id','relay_nominal_geometry_acceptance_pass','errors','finished_utc']})); return 0 if not r['errors'] else 1
if __name__=='__main__': raise SystemExit(main())
