"""Native OpticStudio direct-ray validation of the v12 B1 relay geometry.

The model is loaded read-only. This is geometrical ray evidence only; it does
not include PSF/POP, real coating throughput, fiber coupling, or assembly CAD.
"""
from __future__ import annotations
import csv, hashlib, json, math, subprocess, sys, traceback
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
MODEL=ROOT/"work/01_simulation_models/b1_shared_image_zemax_20261028_p1_v12/b1_shared_image_nominal_two_oap_v10.zmx"
OUT=ROOT/"work/04_results_and_datasets/b1_shared_image_zemax_20261028_p1_v13"
INSTALL=Path(r"D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00")
PYTHON=Path(r"D:\Users\wuxianzhi\anaconda3\envs\POP_V2\python.exe")
WAVES=(200.,400.,600.)
MIRRORS=(3,6)
TOL=2e-7

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def connect():
    from pythonnet import load
    load('netfx');import clr
    clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'));import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)):raise RuntimeError('ZOSAPI initializer false')
    clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll'));clr.AddReference(str(INSTALL/'ZOSAPI.dll'));import ZOSAPI
    con=ZOSAPI.ZOSAPI_Connection();app=con.CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI:raise RuntimeError('API license invalid')
    return ZOSAPI,con,app

def frame(s,i):
    raw=s.LDE.GetGlobalMatrix(i,*([0.]*12))
    if not raw[0]:raise RuntimeError(f'GetGlobalMatrix false at {i}')
    v=np.asarray([float(x) for x in raw[1:]],float)
    return v[:9].reshape(3,3),v[9:12]

def make_fields():
    fields=[]
    centers={'C':(0.,0.),'Xm':(-.25,0.),'Xp':(.25,0.),'Ym':(0.,-.25),'Yp':(0.,.25)}
    for name,(x,y) in centers.items():fields.append({'name':name,'kind':'roi_center','x_mm':x,'y_mm':y})
    for name,(x,y) in centers.items():
        for k in range(16):
            t=2*np.pi*k/16
            fields.append({'name':f'{name}_b{k:02d}','kind':'roi_boundary','x_mm':x+.1*np.cos(t),'y_mm':y+.1*np.sin(t)})
    for iy,y in enumerate(np.linspace(-.35,.35,5)):
        for ix,x in enumerate(np.linspace(-.35,.35,5)):
            fields.append({'name':f'grid_{ix}_{iy}','kind':'aux_grid','x_mm':float(x),'y_mm':float(y)})
    return fields

def make_pupils(na=.0125):
    out=[{'id':0,'l':0.,'m':0.}]
    for k in range(8):
        t=2*np.pi*k/8
        out.append({'id':k+1,'l':na*np.cos(t),'m':na*np.sin(t)})
    for r in out:r['n']=math.sqrt(1-r['l']**2-r['m']**2)
    return out

def trace_to(Z,s,end,fields,pupils):
    rays=[(f,p) for f in fields for p in pupils]
    tool=s.Tools.OpenBatchRayTrace()
    if tool is None:raise RuntimeError('OpenBatchRayTrace returned None')
    try:
        data=tool.CreateDirectUnpol(len(rays),Z.Tools.RayTrace.RaysType.Real,0,end)
        for f,p in rays:
            data.AddRay(1,float(f['x_mm']),float(f['y_mm']),0.,float(p['l']),float(p['m']),float(p['n']))
        tool.RunAndWaitForCompletion()
        if not data.StartReadingResults():raise RuntimeError(f'StartReadingResults false, endpoint={end}')
        result=[]
        for _ in rays:
            vals=data.ReadNextResult(0,0,0,*([0.]*10))
            result.append([bool(vals[0]),int(vals[1]),int(vals[2]),int(vals[3]),*[float(v) for v in vals[4:]]])
        return rays,result
    finally:tool.Close()

def ray_global(system,end,raw):
    R,o=frame(system,end)
    a=np.asarray(raw,float)
    pos=a[:,4:7]@R.T+o
    d=a[:,7:10]@R.T
    # OpticStudio sequential coordinates reverse the reported LMN after each
    # reflective surface; convert it to physical propagation direction.
    n_mirrors=sum(1 for m in MIRRORS if m<end)
    physical=d*((-1.)**n_mirrors)
    normal=a[:,10:13]@R.T
    return pos,physical,normal,a[:,13]

def affine_map(fields,img):
    fit=[i for i,f in enumerate(fields) if f['kind'] in ('roi_center','aux_grid')]
    val=[i for i,f in enumerate(fields) if f['kind']=='roi_boundary']
    A=np.asarray([[1.,fields[i]['x_mm'],fields[i]['y_mm']] for i in fit])
    Y=np.asarray([img[i] for i in fit])
    coef=np.linalg.lstsq(A,Y,rcond=None)[0]
    Av=np.asarray([[1.,fields[i]['x_mm'],fields[i]['y_mm']] for i in val])
    pred=Av@coef;res=pred-np.asarray([img[i] for i in val])
    J=coef[1:,:].T
    singular=np.linalg.svd(J,compute_uv=False)
    return {'fit_fields':[fields[i]['name'] for i in fit],
        'validation_fields':[fields[i]['name'] for i in val],
        'affine_image_xy_mm_from_object_xy_mm':coef.T.tolist(),
        'jacobian_image_mm_per_object_mm':J.tolist(),
        'singular_values_magnification':singular.tolist(),
        'determinant':float(np.linalg.det(J)),
        'boundary_residual_rms_um':float(np.sqrt(np.mean(np.sum(res**2,axis=1)))*1000),
        'boundary_residual_max_um':float(np.max(np.linalg.norm(res,axis=1))*1000),
        'boundary_residual_xy_um':(res*1000).tolist()}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if any(OUT.iterdir()):raise RuntimeError('v13 result folder not empty; preserve and increment')
    report={'task_id':'TASK_B1_SHARED_IMAGE_ZEMAX_20261028_01','phase':'P1','version':'v13',
      'scope':'Native sequential direct geometric ray trace; no PSF/POP, full spectrum, inversion, coating throughput, or fiber internal model',
      'model_path':str(MODEL),'model_sha256_before':sha(MODEL),'wavelengths_nm':list(WAVES),
      'object_NA':.0125,'fiber_design_assumption':{'core_um':400,'bare_cladding_um':440,'magnification_target':2.0},
      'preexisting_processes':[],'cases':[],'errors':[]}
    app=None
    try:
        ps=subprocess.run(['tasklist.exe','/FO','CSV','/NH'],capture_output=True,text=True,check=True).stdout.splitlines()
        report['preexisting_processes']=[p for p in ps if any(k in p.lower() for k in ('opticstudio','zemax','zosapi'))]
        if report['preexisting_processes']:raise RuntimeError('Preexisting OpticStudio process; refusing to start')
        Z,con,app=connect();s=app.PrimarySystem
        if not s.LoadFile(str(MODEL),False):raise RuntimeError('LoadFile failed')
        report.update({'opticstudio_version':str(app.OpticStudioVersion),'license_status':str(app.LicenseStatus),
                       'license_valid':bool(app.IsValidLicenseForAPI),'system_mode':str(s.Mode),
                       'surface_count':int(s.LDE.NumberOfSurfaces)})
        fields=make_fields();pupils=make_pupils();report['field_count']=len(fields);report['pupil_ray_count_per_field']=len(pupils)
        report['object_field_definition_mm']=[{k:v for k,v in f.items()} for f in fields]
        report['pupil_directions']=pupils
        all_csv=OUT/'native_direct_ray_segments.csv'
        with all_csv.open('w',newline='',encoding='utf-8') as fp:
            w=csv.writer(fp);w.writerow(['wavelength_nm','endpoint_surface','field','field_kind','field_x_mm','field_y_mm','pupil_id','status','ray_number','error','vignette','x_global_mm','y_global_mm','z_global_mm','l_physical','m_physical','n_physical','nx_global','ny_global','nz_global','opl_mm','intensity'])
            for wave in WAVES:
                s.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000.;s.UpdateStatus()
                endpoint_data={}
                for end in range(1,9):
                    rr,vals=trace_to(Z,s,end,fields,pupils)
                    raw=np.asarray(vals,dtype=float);pos,d,n,opl=ray_global(s,end,raw)
                    endpoint_data[end]={'raw':raw,'pos':pos,'dir':d,'normal':n,'opl':opl,'rays':rr}
                    for i,((f,p),v) in enumerate(zip(rr,vals)):
                        w.writerow([wave,end,f['name'],f['kind'],f['x_mm'],f['y_mm'],p['id'],int(v[0]),v[1],v[2],v[3],*pos[i],*d[i],*n[i],opl[i],v[13]])
                # Reflection-law checks from actual adjacent surface endpoints.
                refl=[]
                for mirror,pre,post in ((3,2,4),(6,5,7)):
                    di=endpoint_data[pre]['dir'];do=endpoint_data[post]['dir'];nn=endpoint_data[mirror]['normal']
                    nn=nn/np.linalg.norm(nn,axis=1)[:,None]
                    predicted=di-2*np.sum(di*nn,axis=1)[:,None]*nn
                    err=np.linalg.norm(predicted-do,axis=1)
                    refl.append({'mirror_surface':mirror,'incoming_endpoint':pre,'outgoing_endpoint':post,
                       'max_direction_closure':float(err.max()),'rms_direction_closure':float(np.sqrt(np.mean(err**2))),
                       'pass':bool(err.max()<1e-8)})
                # Segment distance and OPL monotonicity, per same direct ray.
                segments=[]
                for a,b in zip(range(1,8),range(2,9)):
                    pa=endpoint_data[a]['pos'];pb=endpoint_data[b]['pos'];db=endpoint_data[b]['dir']
                    delta=pb-pa;length=np.linalg.norm(delta,axis=1)
                    signed=np.sum(delta*db,axis=1)
                    cross=np.linalg.norm(delta-signed[:,None]*db,axis=1)
                    dopl=endpoint_data[b]['opl']-endpoint_data[a]['opl']
                    ok=(length>0)&(signed>0)&(dopl>0)&(cross<TOL)
                    segments.append({'from_surface':a,'to_surface':b,'min_forward_projection_mm':float(signed.min()),
                      'max_cross_track_mm':float(cross.max()),'min_delta_opl_mm':float(dopl.min()),'pass':bool(ok.all())})
                # Chief-pupil rays are every ninth row; map common image plane.
                end=endpoint_data[8];idx=np.arange(len(fields))*len(pupils)
                Rimg,oimg=frame(s,8);imglocal=(end['pos'][idx]-oimg)@Rimg
                mapping=affine_map(fields,imglocal[:,:2])
                centers={f['name']:imglocal[i,:2].tolist() for i,f in enumerate(fields) if f['kind']=='roi_center'}
                ordered=[np.asarray(centers[nm]) for nm in ('C','Xm','Xp','Ym','Yp')]
                dists=[]
                for i in range(5):
                    for j in range(i+1,5):dists.append({'roi_a':('C','Xm','Xp','Ym','Yp')[i],'roi_b':('C','Xm','Xp','Ym','Yp')[j],
                        'center_distance_um':float(np.linalg.norm(ordered[i]-ordered[j])*1000),
                        'bare_cladding_net_clearance_um':float(np.linalg.norm(ordered[i]-ordered[j])*1000-440.)})
                valid=[]
                for endi,data in endpoint_data.items():
                    a=data['raw'];valid.append({'surface':endi,'valid':int(np.sum((a[:,0]==1)&(a[:,2]==0)&(a[:,3]==0))),'total':len(a)})
                center_jac=np.asarray(mapping['jacobian_image_mm_per_object_mm'])
                roi_image_axes_um=(np.linalg.svd(center_jac,compute_uv=False)*200*1000).tolist()
                case={'wavelength_nm':wave,'fixed_image_surface':8,'fixed_image_global_origin_mm':oimg.tolist(),
                    'fixed_image_global_rotation':Rimg.tolist(),'mapping':mapping,'roi_center_image_xy_mm':centers,
                    'roi_200um_projected_axis_lengths_um':roi_image_axes_um,'center_spacing_clearance':dists,
                    'validity_by_surface':valid,'reflection_checks':refl,'segments':segments,
                    'native_rays_all_valid':all(x['valid']==x['total'] for x in valid),
                    'reflection_pass':all(x['pass'] for x in refl),'segments_pass':all(x['pass'] for x in segments)}
                case['geometry_pass']=case['native_rays_all_valid'] and case['reflection_pass'] and case['segments_pass']
                report['cases'].append(case)
                (OUT/'native_trace_summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
                print(json.dumps({'wave':wave,'geometry_pass':case['geometry_pass'],'mapping_J':mapping['jacobian_image_mm_per_object_mm'],
                  'magnifications':mapping['singular_values_magnification'],'fit_boundary_max_um':mapping['boundary_residual_max_um'],
                  'validity':valid,'reflection':refl,'segments':segments},ensure_ascii=False),flush=True)
        report['model_sha256_after']=sha(MODEL);report['model_unchanged']=report['model_sha256_after']==report['model_sha256_before']
        report['source_integrity_pass']=report['model_unchanged']
        report['all_three_wavelength_geometry_pass']=all(c['geometry_pass'] for c in report['cases'])
    except Exception:
        report['errors'].append(traceback.format_exc());print(report['errors'][-1],flush=True)
    finally:
        if app is not None:
            try:app.CloseApplication();report['owned_instance_closed']=True
            except Exception:report['owned_instance_close_error']=traceback.format_exc()
        (OUT/'native_trace_summary.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return 0 if report.get('all_three_wavelength_geometry_pass') and report.get('source_integrity_pass') else 1

if __name__=='__main__':raise SystemExit(main())
