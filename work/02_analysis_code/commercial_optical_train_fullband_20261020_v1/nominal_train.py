"""New nominal catalog-part train. Lengths mm, angles degrees.

External geometry only; the EQ99X effective source plane and the OAP's
uncoated-MIRROR Al proxy are declared approximations, not factory calibration.
No previous user ZMX is loaded or modified.
"""
from pathlib import Path
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]; ANALYSIS=ROOT/'work/02_analysis_code'
sys.path.insert(0,str(ANALYSIS/'commercial_oap_validation_20261019_v1'))
from import_vendor import connect,sha
from collimator_freeform_v3 import build as oap_build

PARTS={
 'oap':{'part':'Edmund 25-469','efl_mm':203.2,'parent_radius_mm':203.2,'conic':-1.,'clear_diameter_mm':22.86,
        'url':'https://www.edmundoptics.com/p/254mm-dia-x-2032mm-fl-duv-enhanced-aluminum-90-off-axis-parabolic-mirror/45086/',
        'coating_model':'Official ZMX uncoated MIRROR default thick Al n=0.7-7i; NOT the commercial DUV multilayer Jones matrix'},
 'plates':{'part':'Edmund 34-242','diameter_mm':25.,'clear_diameter_mm':22.5,'thickness_mm':3.,'wedge_deg':.5,
        'material_model':'Zemax F_SILICA; nominal proxy for catalog Corning 7980 UV fused silica',
        'url':'https://www.edmundoptics.com/p/25mm-dia-uncoated-fused-silica-wedged-window/3629/'},
 'source':{'part':'EQ99X standard QZ configuration','fwhm_um':[100.,180.],
        'boundary':'Effective source plane at nominal OAP focus; internal bulb/window phase and measured coherence unavailable',
        'url':'https://www.energetiq.com/faq'}
}

def cb(Z,row,ty=0.,tx=0.,dx=0.,dy=0.):
    row.ChangeType(row.GetSurfaceTypeSettings(Z.Editors.LDE.SurfaceType.CoordinateBreak))
    for par,val in ((1,dx),(2,dy),(3,tx),(4,ty)):
        row.GetSurfaceCell(getattr(Z.Editors.LDE.SurfaceColumn,f'Par{par}')).DoubleValue=float(val)

def circular(Z,row,r):
    a=row.ApertureData
    p=a.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.CircularAperture)
    p._S_CircularAperture.MinimumRadius=0.;p._S_CircularAperture.MaximumRadius=float(r)
    a.ChangeApertureTypeSettings(p);row.SemiDiameter=float(r)

def build(Z,s,mount_y_deg=-1.,rf_decenter_mm=(0.,0.),resample=False,grid=512):
    oap_build(Z,s,203.2)
    # Reference normal is aligned with actual outgoing global +Y rays.
    s.LDE.GetSurfaceAt(3).GetSurfaceCell(Z.Editors.LDE.SurfaceColumn.Par3).DoubleValue=-45.
    s.LDE.InsertNewSurfaceAt(1)
    start=s.LDE.GetSurfaceAt(1);start.SemiDiameter=100.;start.IsStop=True;start.Comment='POP source reference; focus 203.2mm upstream'
    mirror=s.LDE.GetSurfaceAt(3);mirror.Comment='EO 25-469 nominal conic; default Al proxy, no I.0'
    a=mirror.ApertureData;p=a.CreateApertureTypeSettings(Z.Editors.LDE.SurfaceApertureTypes.EllipticalAperture)
    e=p._S_EllipticalAperture;R=11.43
    e.XHalfWidth=R;e.YHalfWidth=np.sqrt(2)*R;e.ApertureXDecenter=0.;e.ApertureYDecenter=-R*R/(2*np.sqrt(2)*203.2)
    a.ChangeApertureTypeSettings(p)
    for _ in range(11):s.LDE.InsertNewSurfaceAt(s.LDE.NumberOfSurfaces-1)
    # 5 is a real plane at 50mm from OAP; 6 is a 1mm physical circular stop.
    s.LDE.GetSurfaceAt(5).Comment='Sampling plane before physical 1mm stop'
    if resample:
        pd=s.LDE.GetSurfaceAt(5).PhysicalOpticsData
        pd.ResampleAfterRefraction=True;pd.AutoResample=False
        sample=getattr(Z.Analysis.SampleSizes,f'S_{grid}x{grid}')
        pd.XSampling=sample;pd.YSampling=sample;pd.XWidth=1.6;pd.YWidth=1.6
    stop=s.LDE.GetSurfaceAt(6);circular(Z,stop,.5);stop.Thickness=30.;stop.Comment='Physical D1mm stop'
    cb(Z,s.LDE.GetSurfaceAt(7),ty=45.)
    front=s.LDE.GetSurfaceAt(8);front.Material='F_SILICA';front.Thickness=3.;circular(Z,front,11.25);front.Comment='EO 34-242 pickoff front, uncoated'
    cb(Z,s.LDE.GetSurfaceAt(9),ty=.5)
    back=s.LDE.GetSurfaceAt(10);circular(Z,back,11.25);back.Comment='Pickoff rear, 0.5deg wedge; illumination transmitted'
    cb(Z,s.LDE.GetSurfaceAt(11),ty=-45.5);s.LDE.GetSurfaceAt(11).Thickness=100.
    cb(Z,s.LDE.GetSurfaceAt(12),ty=mount_y_deg,dx=rf_decenter_mm[0],dy=rf_decenter_mm[1])
    upper=s.LDE.GetSurfaceAt(13);upper.Material='F_SILICA';upper.Thickness=3.;circular(Z,upper,11.25);upper.Comment='EO 34-242 RF upper interface'
    cb(Z,s.LDE.GetSurfaceAt(14),ty=.5)
    end=s.LDE.GetSurfaceAt(15);end.Material='F_SILICA';circular(Z,end,11.25);end.Comment='Incident RF lower plane INSIDE glass; Python handles lower interface'
    s.LDE.GetSurfaceAt(16).Comment='Unused image after incident port'
    s.SystemData.Wavelengths.GetWavelength(1).Wavelength=.4
    s.UpdateStatus()

def matrix(s,i):
    v=s.LDE.GetGlobalMatrix(i,*([0.]*12))
    if not v[0]:raise RuntimeError('No global matrix')
    a=np.asarray(v[1:],float);return a[:9].reshape(3,3),a[9:]

def rays(Z,s,surface=15,pupil_radius_mm=0.,source_mm=(0.,0.)):
    E=203.2
    pts=np.asarray([(0.,0.)] if pupil_radius_mm==0 else [(r*np.cos(t),r*np.sin(t)) for r in (0.,pupil_radius_mm) for t in np.arange(16)*2*np.pi/16])
    x=pts[:,0];y=E+pts[:,1]
    target=np.stack([x,E/2-(x*x+y*y)/(2*E),y],axis=1)
    src=np.array([*source_mm,0.]);d=target-src;d/=np.linalg.norm(d,axis=1)[:,None]
    tool=s.Tools.OpenBatchRayTrace()
    try:
        data=tool.CreateDirectUnpol(len(d),Z.Tools.RayTrace.RaysType.Real,0,surface)
        for dr in d:data.AddRay(1,*src,*dr)
        tool.RunAndWaitForCompletion();data.StartReadingResults()
        a=np.asarray([[float(v) for v in data.ReadNextResult(0,0,0,*([0.]*10))] for _ in d])
    finally:tool.Close()
    return a

def index(wave_nm):
    u=(wave_nm/1000.)**2
    return np.sqrt(1+sum(b*u/(u-c*c) for b,c in ((.6961663,.0684043),(.4079426,.1162414),(.8974794,9.896161))))

def align(Z,s):
    """One frozen mechanical adjustment at 400nm; not per-wavelength steering."""
    def val(angle):
        build(Z,s,angle);ray=rays(Z,s)[0]
        if ray[2] or ray[3]:raise RuntimeError(f'Chief ray failed: {ray}')
        return index(400.)*ray[7]-np.sin(np.deg2rad(.1))
    x0,x1=-1.,0.;v0,v1=val(x0),val(x1)
    for _ in range(8):
        x2=x1-v1*(x1-x0)/(v1-v0);v2=val(x2)
        if abs(v2)<1e-12:break
        x0,v0,x1,v1=x1,v1,x2,v2
    if abs(v2)>=1e-10:raise RuntimeError('Mechanical alignment failed')
    r=rays(Z,s)[0];R,_=matrix(s,15);R0,_=matrix(s,12)
    shift=R0.T@(R@r[4:7]);decenter=shift[:2]
    build(Z,s,x2,decenter)
    return {'mount_y_deg':float(x2),'rf_decenter_mm':decenter.tolist(),'alignment_wavelength_nm':400.,
            'target_air_equivalent_theta_deg':.1,'chief_at_rf':rays(Z,s)[0].tolist()}
