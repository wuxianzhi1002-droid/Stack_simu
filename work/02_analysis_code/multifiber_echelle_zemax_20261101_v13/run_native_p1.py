"""Build one fixed native folded OAP/echelle/prism/camera prescription.

The initial run is a small representative native batch; dense continuation will
use the same frozen model, not independently moving objects for each order.
"""
from __future__ import annotations
import argparse,hashlib,json,sys,traceback,math,importlib.util
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from scipy.spatial.transform import Rotation
CODE=Path(__file__).resolve().parent; ROOT=CODE.parents[2]; OUT=ROOT/'work/04_results_and_datasets'/CODE.name; MODELS=ROOT/'work/01_simulation_models'/CODE.name
V10=CODE.with_name('multifiber_echelle_zemax_20261101_v10')/'run_relay_p0.py'
sp=importlib.util.spec_from_file_location('relay_v10',V10); relay=importlib.util.module_from_spec(sp); sp.loader.exec_module(relay); nc=relay.nc
TASK=nc.TASK; REPORT=nc.REPORT
dump=relay.dump
def identity(c,p):
    for k,v in [('task_id',TASK),('report_id',REPORT),('phase','P1'),('output_version',CODE.name)]:
        if c.get(k)!=v:raise ValueError(f'{k} mismatch')
    if p.resolve()!=(CODE/'config_p1.json').resolve():raise ValueError('config path mismatch')
    if (OUT/'continuation.json').exists():
        old=json.loads((OUT/'continuation.json').read_text())
        if old['task_id']!=TASK or old['report_id']!=REPORT or old['output_version']!=CODE.name:raise ValueError('continuation identity mismatch')
    return {'task_id':TASK,'report_id':REPORT,'phase':'P1','output_version':CODE.name}
def axes(n,xhint=np.array([1.,0.,0.])):
    z=n/np.linalg.norm(n); x=xhint-z*(xhint@z); x/=np.linalg.norm(x);y=np.cross(z,x)
    return np.column_stack((x,y,z))
class Builder:
    def __init__(self,Z,s,Rs):
        self.Z=Z;self.s=s;self.Rs=Rs;self.i=1;self.records=[];self.named={}
        s.New(False);s.LDE.GetSurfaceAt(0).Thickness=0
    def surface(self,name,P,R,typ='Standard',mat='',radius=0,conic=0,semi=100,aper=None):
        Z,s=self.Z,self.s;P=self.Rs.T@np.asarray(P);R=self.Rs.T@np.asarray(R)
        Rp,pp=nc.frame(s,self.i-1); t=Rp.T@(P-pp)
        nc.cb(Z,s,self.i,dx=t[0],dy=t[1],thick=t[2]);self.i+=1
        q=nc.cb(Z,s,self.i);bi=self.i;self.i+=1
        Rrel=Rp.T@R; best=None
        for order in ['XYZ','xyz']:
            angles=Rotation.from_matrix(Rrel).as_euler(order,degrees=True)
            for k,v in enumerate(angles,3):q.GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{k}')).DoubleValue=float(v)
            s.UpdateStatus();Ra,pa=nc.frame(s,bi);err=float(np.linalg.norm(Ra-R))
            if err<1e-9:best=order;break
        if best is None:raise RuntimeError(f'cannot realize fixed pose {name}:err={err}')
        q=nc.insert(Z,s,self.i,typ,mat=mat,radius=radius,conic=conic,semi=semi,comment=name)
        idx=self.i;self.i+=1;s.UpdateStatus();Ra,pa=nc.frame(s,idx)
        if np.linalg.norm(Ra-R)>1e-9 or np.linalg.norm(pa-P)>1e-7:raise RuntimeError(f'pose mismatch {name}')
        if aper:
            typa=Z.Editors.LDE.SurfaceApertureTypes.CircularAperture if aper['type']=='circle' else Z.Editors.LDE.SurfaceApertureTypes.RectangularAperture
            a=q.ApertureData.CreateApertureTypeSettings(typa)
            z=a._S_CircularAperture if aper['type']=='circle' else a._S_RectangularAperture
            if aper['type']=='circle':z.MinimumRadius=0;z.MaximumRadius=aper['radius']
            else:z.XHalfWidth=aper['half'][0];z.YHalfWidth=aper['half'][1]
            z.ApertureXDecenter=aper.get('dx',0);z.ApertureYDecenter=aper.get('dy',0)
            q.ApertureData.ChangeApertureTypeSettings(a)
        self.named[name]=idx;self.records.append({'name':name,'surface':idx,'target_origin_source_mm':P.tolist(),'target_rotation_source':R.tolist(),'CB_euler_order':best,'pose_error_mm':float(np.linalg.norm(pa-P)),'rotation_error':float(np.linalg.norm(Ra-R)),'aperture':aper})
        return idx

def build(Z,s,c,seed):
    theta=math.atan2(50,498.75);co,si=math.cos(theta),math.sin(theta);Rs=np.array([[co,0,si],[0,1,0],[-si,0,co]])
    b=Builder(Z,s,Rs);I=np.eye(3)
    b.surface('R1_relay_OAP',[0,0,500],I,mat='MIRROR',radius=-1000,conic=-1,semi=70,aper={'type':'circle','radius':8,'dx':50})
    b.surface('R2_relay_OAP',[55,0,250],I,mat='MIRROR',radius=100,conic=-1,semi=15,aper={'type':'circle','radius':8,'dx':-5})
    b.surface('C_spectrometer_OAP',[55,0,800],I,mat='MIRROR',radius=-1000,conic=-1,semi=100,aper={'type':'circle','radius':48,'dx':50})
    alpha=np.deg2rad(63.435);Rg=np.array([[0,-np.cos(alpha),np.sin(alpha)],[1,0,0],[0,np.sin(alpha),np.cos(alpha)]])
    P=np.array([105.,0.,500.]);g=b.surface('Echelle_79lpm',P,Rg,'DiffractionGrating',mat='MIRROR',semi=140,aper={'type':'rect','half':[55,110]})
    q=s.LDE.GetSurfaceAt(g);q.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par1).DoubleValue=.079;q.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=57
    tang=-np.sin(alpha)+57*.4*.079;d=Rg@np.array([0,tang,np.sqrt(1-tang*tang)])
    m=nc.material_block('HERAEUS','SUPRASIL_1_2A');s.SystemData.MaterialCatalogs.AddCatalog('HERAEUS');n=nc.index(m,.4)
    bodies=[]
    for k,(n1,n2) in enumerate(seed['fixed_prism_normals'],1):
        n1=np.array(n1);n2=np.array(n2);entry=P+200*d
        inside=nc.refract(d,n1,1,n);exit=entry+c['prism_chief_internal_path_mm']*inside
        out=nc.refract(inside,n2,n,1)
        # Wedge apex is the line of intersection of the two real face planes.
        edge_axis=np.cross(n1,n2);edge_axis/=np.linalg.norm(edge_axis)
        A=np.vstack((n1,n2,edge_axis));apex=np.linalg.solve(A,np.array([n1@entry,n2@exit,edge_axis@entry]))
        u1=(entry-apex)/np.linalg.norm(entry-apex);u2=(exit-apex)/np.linalg.norm(exit-apex)
        L=c['prism_face_length_mm'];E=c['prism_edge_length_mm']
        vertices=[apex+v+e*edge_axis for v in [np.zeros(3),L*u1,L*u2] for e in [-E/2,E/2]]
        for label,p,norm,mat,u in [('entry',entry,n1,'SUPRASIL_1_2A',u1),('exit',exit,n2,'',u2)]:
            R=axes(norm,edge_axis);local=R.T@(apex+L/2*u-p)
            b.surface(f'P{k}_{label}',p,R,mat=mat,semi=300,aper={'type':'rect','half':[E/2,L/2],'dx':float(local[0]),'dy':float(local[1])})
        bodies.append({'prism':k,'vertices_mm_physical_frame':[v.tolist() for v in vertices],'entry_chief_mm':entry.tolist(),'exit_chief_mm':exit.tolist(),'normals':[n1.tolist(),n2.tolist()],'chief_inside_length_mm':float(np.linalg.norm(exit-entry)),'material':m['name']})
        P=exit;d=out
    ref=np.array(seed['camera_reference_direction']);ex=np.array(seed['camera_dispersion_axis']);ey=np.array(seed['camera_cross_axis']);Rc=np.column_stack((ex,ey,ref))
    chief=P+240*d;off=c['camera_offaxis_mm'];f=c['camera_focal_mm'];sag=-off*off/(4*f);parent=chief-off*ex-sag*ref
    b.surface('Camera_OAP',parent,Rc,mat='MIRROR',radius=-2*f,conic=-1,semi=200,aper={'type':'circle','radius':85,'dx':off})
    focus=parent-f*ref
    b.surface('Fixed_8192_detector',focus,Rc,semi=53,aper={'type':'rect','half':[c['detector_half_width_mm']]*2})
    s.UpdateStatus()
    return b,{'source_local_to_physical_rotation':Rs.tolist(),'prism_bodies':bodies,'material':m,'camera_focus_physical_mm':focus.tolist(),'camera_rotation_physical':Rc.tolist()}
def geometry_hash(s,b):
    # Includes every physical surface property and fixed native pose; order is intentionally excluded.
    rows=[]
    for row in b.records:
        q=s.LDE.GetSurfaceAt(row['surface']);R,p=nc.frame(s,row['surface'])
        rows.append({'name':row['name'],'type':str(q.Type),'material':str(q.Material),'radius':float(q.Radius) if math.isfinite(float(q.Radius)) else None,'conic':float(q.Conic),'R':R.round(12).tolist(),'P':p.round(9).tolist(),'aperture':row['aperture']})
    return hashlib.sha256(json.dumps(rows,sort_keys=True,allow_nan=False).encode()).hexdigest(),rows
def batch(Z,s,orig,dire,end):return nc.batch(Z,s,orig,dire,end)
def main():
    p=argparse.ArgumentParser();p.add_argument('--config',type=Path,default=CODE/'config_p1.json');p.add_argument('--identity-check-only',action='store_true');a=p.parse_args()
    try:c=json.loads(a.config.read_text());ident=identity(c,a.config)
    except Exception as ex:print(json.dumps({'identity_pass':False,'error':str(ex)}));return 2
    if a.identity_check_only:print(json.dumps({'identity_pass':True,**ident}));return 0
    if (OUT/'native_p1_seed_report.json').exists():raise FileExistsError('preserve run; use independent version')
    r={**ident,'started_utc':datetime.now(timezone.utc).isoformat(),'source_sha256':{x.name:nc.sha(x) for x in CODE.iterdir() if x.is_file()},'errors':[],'cases':[]};app=None
    try:
        r['prelaunch_processes']=nc.processes()
        if r['prelaunch_processes']:raise RuntimeError('existing native application; no launch')
        seedpath=ROOT/c['seed_result'];seed=json.loads(seedpath.read_text());r['seed_sha256']=nc.sha(seedpath)
        if seed['task_id']!=TASK or seed['report_id']!=REPORT:raise ValueError('seed identity mismatch')
        MODELS.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
        Z,app=nc.connect();r['owned_processes']=nc.processes();s=app.PrimarySystem;b,body=build(Z,s,c,seed)
        r['geometry']=body;r['poses']=b.records;r['named_surfaces']=b.named
        gh,rows=geometry_hash(s,b);r['fixed_geometry_sha256']=gh;dump(OUT/'surface_table.json',rows)
        dump(OUT/'finite_bodies.json',body);raw={};grating=s.LDE.GetSurfaceAt(b.named['Echelle_79lpm'])
        for w in c['representative_wavelength_um']:
            s.SystemData.Wavelengths.GetWavelength(1).Wavelength=w
            center_order=int(round(2*np.sin(np.deg2rad(63.435))/(w*.079)))
            for order in range(center_order-2,center_order+3):
                grating.GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par2).DoubleValue=order;s.UpdateStatus()
                origins=np.array([[0,y,0] for y in c['fiber_center_y_mm']]);directions=np.tile([0.,0.,1.],(5,1))
                case={'wavelength_um':w,'order':order,'rays':{},'fixed_geometry_sha256':geometry_hash(s,b)[0]}
                for name in ['R1_relay_OAP','R2_relay_OAP','C_spectrometer_OAP','Echelle_79lpm','P1_entry','P1_exit','P2_entry','P2_exit','P3_entry','P3_exit','Camera_OAP','Fixed_8192_detector']:
                    data=batch(Z,s,origins,directions,b.named[name]);case['rays'][name]=data.tolist()
                r['cases'].append(case)
            dump(OUT/'native_p1_checkpoint.json',r)
        path=MODELS/'native_fixed_echelle_three_finite_prisms_single_OAP_camera.zmx';s.SaveAs(str(path));r['model_path']=str(path);r['model_sha256']=nc.sha(path)
        r['all_geometry_hashes_equal']=all(q['fixed_geometry_sha256']==gh for q in r['cases']);r['qualification']='Representative native chief rays only; no complete geometry or PSF qualification yet.'
        dump(OUT/'continuation.json',{**ident,'status':'representative native seed finished','next':'inspect physical geometry/forward ray segments and optimize failures; then dense fullband','model_path':str(path),'model_sha256':r['model_sha256'],'fixed_geometry_sha256':gh})
    except Exception:r['errors'].append(traceback.format_exc())
    finally:
        if app is not None:app.CloseApplication();r['owned_application_closed']=True
        r['finished_utc']=datetime.now(timezone.utc).isoformat();dump(OUT/'native_p1_seed_report.json',r)
    print(json.dumps({k:r.get(k) for k in ['task_id','all_geometry_hashes_equal','errors','finished_utc']},ensure_ascii=False));return 0 if not r['errors'] else 1
if __name__=='__main__':raise SystemExit(main())
