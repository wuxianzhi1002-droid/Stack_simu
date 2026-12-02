"""Load untouched public vendor ZMX into our own instance and trace real rays.

This checks import and nominal geometric focus, not real coating/POP/source
qualification. Original vendor files and all previous simulations are read-only.
"""
from pathlib import Path
import argparse, datetime, hashlib, json, shutil, sys, traceback
import numpy as np

PREVIOUS=Path(__file__).resolve().parent.parent/'zemax_pop_validation_20261019_v1'
sys.path.insert(0,str(PREVIOUS))
from connect_probe import connect


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ray_grid(Z,system,surface):
    trace=system.Tools.OpenBatchRayTrace()
    try:
        data=trace.CreateNormUnpol(100,Z.Tools.RayTrace.RaysType.Real,surface)
        enum=__import__('System').Enum.Parse(Z.Tools.RayTrace.OPDMode,'None')
        points=[]
        for x in np.linspace(-0.9,0.9,9):
            for y in np.linspace(-0.9,0.9,9):
                if x*x+y*y<=0.9**2+1e-15:
                    data.AddRay(1,0.,0.,float(x),float(y),enum)
                    points.append([float(x),float(y)])
        trace.RunAndWaitForCompletion();data.StartReadingResults()
        rays=[]
        for i in points:
            values=data.ReadNextResult(0,0,0,*([0.]*11))
            rays.append([bool(values[0])]+[float(v) for v in values[1:]])
        rays=np.asarray(rays,dtype=float)
        valid=(rays[:,0]==1)&(rays[:,2]==0)&(rays[:,3]==0)
        positions=rays[valid,4:7]
        return dict(pupil=np.asarray(points),rays=rays,valid=valid,
                    max_focus_radius_mm=float(np.max(np.linalg.norm(positions[:,:2],axis=1))) if len(positions) else None,
                    valid_count=int(valid.sum()),ray_count=len(points))
    finally:trace.Close()


def main(models,output):
    output=output.resolve();output.mkdir(parents=True,exist_ok=False)
    vendor=json.loads((models/'model_manifest.json').read_text(encoding='utf-8'))
    report=dict(time=datetime.datetime.now().astimezone().isoformat(),products=[],
                source_hashes={Path(__file__).name:sha(__file__),'connect_probe.py':sha(PREVIOUS/'connect_probe.py')},
                scope='Official catalog geometry import and focus control only; no existing project ZMX used',
                full_optical_path_qualified=False)
    app=None
    def save():(output/'import_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    try:
        print('CONNECTING_OWN_STANDALONE_INSTANCE',flush=True)
        Z,connection,app=connect()
        report['version']=str(app.OpticStudioVersion)
        report['license_valid']=bool(app.IsValidLicenseForAPI)
        if not report['license_valid']:raise RuntimeError('API license invalid')
        system=app.PrimarySystem
        for product in vendor['products']:
            if 'DUV' not in product['name']:continue
            source=Path(next(a['local'] for a in product['downloads'] if a['label']=='Zemax:zmx'))
            folder=output/product['name'];folder.mkdir()
            local=folder/'vendor_unchanged.zmx';shutil.copy2(source,local)
            row=dict(name=product['name'],source=str(source),source_sha256=sha(source),loaded_copy=str(local),cases=[])
            report['products'].append(row)
            if not system.LoadFile(str(local),False):raise RuntimeError('Vendor LoadFile returned false')
            row['mode']=str(system.Mode);row['surface_count']=int(system.LDE.NumberOfSurfaces)
            row['surfaces']=[]
            for index in range(system.LDE.NumberOfSurfaces):
                surf=system.LDE.GetSurfaceAt(index)
                row['surfaces'].append(dict(index=index,type=str(surf.Type),radius_mm=float(surf.Radius),conic=float(surf.Conic),thickness_mm=str(surf.Thickness),coating=str(surf.Coating),material=str(surf.Material)))
            row['lde_reverse_methods']=[str(m) for m in system.LDE.GetType().GetMethods() if 'Reverse' in str(m.Name)]
            for wave in (200.,400.,600.):
                system.SystemData.Wavelengths.GetWavelength(1).Wavelength=wave/1000
                system.UpdateStatus()
                item=ray_grid(Z,system,system.LDE.NumberOfSurfaces-1)
                np.savez_compressed(folder/f'focus_{int(wave)}nm.npz',**{k:v for k,v in item.items() if isinstance(v,np.ndarray)})
                row['cases'].append(dict(wavelength_nm=wave,**{k:v for k,v in item.items() if not isinstance(v,np.ndarray)}))
                save()
                print(product['name'],wave,'valid',item['valid_count'],'max_radius_mm',item['max_focus_radius_mm'],flush=True)
            system.SaveAs(str(folder/'nominal_focus_control.zmx'))
            if sha(source)!=row['source_sha256']:raise RuntimeError('Original vendor source changed')
            row['import_and_focus_control_pass']=all(c['valid_count']==c['ray_count'] and c['max_focus_radius_mm']<1e-7 for c in row['cases'])
            save()
        report['executed']=True
    except Exception:
        report['executed']=False;report['traceback']=traceback.format_exc();print(report['traceback'],flush=True)
    finally:
        if app is not None:
            app.CloseApplication();report['own_application_closed']=True
        save()
    return 0 if report.get('executed') and all(p['import_and_focus_control_pass'] for p in report['products']) else 1


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--models',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();sys.exit(main(a.models,a.output))
