"""Native API helpers; connect/frame signatures adapted from preserved v6."""
from __future__ import annotations
import csv, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
CODE = Path(__file__).resolve().parent
VERSION = CODE.name
OUT = ROOT / 'work/04_results_and_datasets' / VERSION
MODELS = ROOT / 'work/01_simulation_models' / VERSION
TASK = 'TASK_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
REPORT = 'REPORT_MULTIFIBER_ECHELLE_ZEMAX_20261101_01'
INSTALL = Path(r'D:\Program Files\Ansys Zemax OpticStudio 2024 R1.00')
CATALOGS = Path(r'D:\Users\wuxianzhi\Documents\Zemax\Glasscat')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def identity(config, config_path):
    expected = {'task_id': TASK, 'report_id': REPORT, 'output_version': VERSION, 'phase': 'P0'}
    for k, v in expected.items():
        if config.get(k) != v: raise ValueError(f'{k} mismatch: {config.get(k)!r} != {v!r}')
    if Path(config_path).resolve() != (CODE/'config_p0.json').resolve(): raise ValueError('config path mismatch')
    if OUT.exists() and (OUT/'continuation.json').exists():
        c=json.loads((OUT/'continuation.json').read_text(encoding='utf-8'))
        for k,v in expected.items():
            if c.get(k)!=v: raise ValueError(f'continuation {k} mismatch')
    return expected
def processes():
    p=subprocess.run(['tasklist.exe','/FO','CSV','/NH'], capture_output=True,text=True,check=True)
    return [{'name':r[0],'pid':r[1]} for r in csv.reader(p.stdout.splitlines()) if r and any(k in r[0].lower() for k in ('opticstudio','zemax','zosapi'))]
def connect():
    from pythonnet import load
    load('netfx')
    import clr
    clr.AddReference(str(INSTALL/'ZOSAPI_NetHelper.dll'))
    import ZOSAPI_NetHelper
    if not ZOSAPI_NetHelper.ZOSAPI_Initializer.Initialize(str(INSTALL)): raise RuntimeError('initializer failed')
    clr.AddReference(str(INSTALL/'ZOSAPI_Interfaces.dll')); clr.AddReference(str(INSTALL/'ZOSAPI.dll'))
    import ZOSAPI
    app=ZOSAPI.ZOSAPI_Connection().CreateNewApplication()
    if app is None or not app.IsValidLicenseForAPI: raise RuntimeError('API license unavailable')
    return ZOSAPI, app
def frame(s,i):
    r=s.LDE.GetGlobalMatrix(i,*([0.0]*12))
    if not r[0]: raise RuntimeError(f'global matrix failure {i}')
    a=np.asarray([float(v) for v in r[1:]])
    return a[:9].reshape(3,3),a[9:]
def batch(Z,s,origins,directions,end):
    origins=np.asarray(origins); directions=np.asarray(directions)
    t=s.Tools.OpenBatchRayTrace()
    try:
        d=t.CreateDirectUnpol(len(origins),Z.Tools.RayTrace.RaysType.Real,0,end)
        for o,v in zip(origins,directions): d.AddRay(1,*[float(x) for x in (*o,*v)])
        t.RunAndWaitForCompletion()
        if not d.StartReadingResults(): raise RuntimeError('read results failed')
        R,p=frame(s,end); rows=[]
        for _ in origins:
            vals=d.ReadNextResult(0,0,0,*([0.0]*10))
            a=np.asarray([float(v) for v in vals[4:14]])
            rows.append([int(vals[0]),int(vals[2]),int(vals[3]),*(R@a[:3]+p),*a[3:6]])
        return np.asarray(rows)
    finally: t.Close()
def insert(Z,s,index,typ='Standard',thick=0,mat='',radius=0,conic=0,semi=100,comment=''):
    s.LDE.InsertNewSurfaceAt(index); q=s.LDE.GetSurfaceAt(index)
    q.ChangeType(q.GetSurfaceTypeSettings(getattr(Z.Editors.LDE.SurfaceType,typ)))
    q.Thickness=thick; q.Material=mat; q.Radius=radius; q.Conic=conic; q.SemiDiameter=semi; q.Comment=comment
    return q
def cb(Z,s,index,dx=0,dy=0,tx=0,ty=0,tz=0,thick=0):
    q=insert(Z,s,index,'CoordinateBreak',thick=thick)
    for k,v in enumerate([dx,dy,tx,ty,tz],1):
        q.GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{k}')).DoubleValue=float(v)
    return q
def material_block(catalog,name):
    p=CATALOGS/(catalog+'.AGF'); text=p.read_text(encoding='utf-8-sig'); blocks=text.split('NM ')
    block=next('NM '+b for b in blocks[1:] if b.split()[0]==name)
    lines=block.splitlines(); vals={line.split()[0]:line.split()[1:] for line in lines if line.strip()}
    return {'catalog_path':str(p),'catalog_sha256':sha(p),'name':name,'formula':int(vals['NM'][1]),
            'coefficients':[float(x) for x in vals['CD']], 'valid_wavelength_um':[float(x) for x in vals['LD']],
            'native_catalog_block':block}
def index(m,w):
    if not m['valid_wavelength_um'][0]<=w<=m['valid_wavelength_um'][1]: raise ValueError('no extrapolation allowed')
    if m['formula']!=2: raise ValueError('only actual Sellmeier1 catalog formula used')
    c=m['coefficients']; x=w*w
    return math.sqrt(1+sum(c[i]*x/(x-c[i+1]) for i in (0,2,4)))
def refract(d,n,ni,nt):
    d=np.asarray(d); n=np.asarray(n)
    if d@n<0: n=-n
    tangent=(ni/nt)*(d-(d@n)*n); v=1-tangent@tangent
    if v<0: raise ValueError('TIR')
    return tangent+math.sqrt(v)*n
def disk(n):
    # Equal-area annuli plus golden-angle azimuth; every finite disk is covered.
    k=np.arange(n); r=np.sqrt((k+0.5)/n); a=k*(math.pi*(3-math.sqrt(5)))
    return np.column_stack((r*np.cos(a),r*np.sin(a)))
def table(s):
    rows=[]
    for i in range(s.LDE.NumberOfSurfaces):
        q=s.LDE.GetSurfaceAt(i); R,p=frame(s,i)
        rows.append({'surface':i,'type':str(q.Type),'comment':str(q.Comment),'radius_mm':float(q.Radius),
                     'conic':float(q.Conic),'thickness_mm':float(q.Thickness),'material':str(q.Material),
                     'semi_mm':float(q.SemiDiameter),'rotation':R.tolist(),'origin_mm':p.tolist()})
    return rows
