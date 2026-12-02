"""Exact nominal chief-ray intersections/refraction and bulk-Al Jones proxy.

Used as source input preparation, not a replacement for full POP diffraction.
Extended-source diffraction uses an explicitly named shift-invariant proxy.
"""
import numpy as np
def silica(w):
    u=(np.asarray(w)/1000.)**2
    return np.sqrt(1+sum(b*u/(u-c) for b,c in ((.683740494,.004603528690),(.420323613,.01339688560),(.585027480,64.49327320))))
def unit(x):return x/np.linalg.norm(x)
def intersect(p,d,surface):
    R=np.asarray(surface['R']);o=np.asarray(surface['origin_mm']);normal=R[:,2]
    t=np.dot(o-p,normal)/np.dot(d,normal)
    if t < -1e-7:raise ValueError('Backward physical segment')
    return p+t*d
def bases(d,n):
    s=np.cross(d,n)
    if np.linalg.norm(s)<1e-12:s=np.cross(d,np.array([1.,0.,0.]) if abs(d[0])<.9 else np.array([0.,1.,0.]))
    s=unit(s);return s,np.cross(s,d)
def refract(d,E,normal,n1,n2):
    normal=normal*np.sign(np.dot(d,normal));ci=float(np.dot(d,normal));tang=n1/n2*(d-ci*normal)
    ct=np.sqrt(1-np.dot(tang,tang));dt=tang+ct*normal
    s,pi=bases(d,normal);pt=np.cross(s,dt)
    ts=2*n1*ci/(n1*ci+n2*ct);tp=2*n1*ci/(n2*ci+n1*ct)
    return dt,ts*s[:,None]*(s@E)[None]+tp*pt[:,None]*(pi@E)[None]
def ray_state(w,source_xy_mm,planes):
    center=np.asarray(planes['3']['origin_mm'])
    src=center+np.array([source_xy_mm[0],source_xy_mm[1],-203.2])
    di=unit(center-src);normal=unit(np.asarray(planes['3']['normal']))
    if np.dot(di,normal)<0:normal=-normal
    ci=float(np.dot(di,normal))
    reflected=di-2*ci*normal
    ei=unit(np.array([1.,0.,0.])-di*di[0]);E=np.stack((ei,np.cross(di,ei)),axis=1).astype(complex)
    s,pi=bases(di,normal);po=np.cross(s,reflected);nm=.7+7j;ct=np.sqrt(1-(1-ci*ci)/(nm*nm))
    rs=(ci-nm*ct)/(ci+nm*ct);rp=(nm*ci-ct)/(nm*ci+ct)
    E=rs*s[:,None]*(s@E)[None]+rp*po[:,None]*(pi@E)[None]
    d=reflected;p=center.copy();p=intersect(p,d,planes['5']);stop_local=np.asarray(planes['5']['R']).T@(p-np.asarray(planes['5']['origin_mm']))
    n=float(silica(w))
    for number,n1,n2 in ((8,1.,n),(10,n,1.),(13,1.,n)):
        plane=planes[str(number)];p=intersect(p,d,plane);d,E=refract(d,E,np.asarray(plane['R'])[:,2],n1,n2)
    p=intersect(p,d,planes['15']);R=np.asarray(planes['15']['R']);o=np.asarray(planes['15']['origin_mm'])
    return {'center_mm':R.T@(p-o),'direction':R.T@d,'jones':(R.T@E)[:2],
            'stop_center_mm':stop_local,'carrier':n*(R.T@d)[:2]}
def modes(order,fwhm_um):
    t,w=np.polynomial.hermite.hermgauss(order);sigma=np.asarray(fwhm_um)*1e-3/(2*np.sqrt(2*np.log(2)))
    return [{'id':f'{i}_{j}','xy_mm':(np.sqrt(2)*sigma*np.array([a,b])).tolist(),'weight':float(w[i]*w[j]/np.pi)}
            for i,a in enumerate(t) for j,b in enumerate(t)]
def source_table(w,planes,orders,fwhm):
    base=ray_state(w,[0.,0.],planes);inverse=np.linalg.inv(base['jones']);tables={}
    for order in orders:
        table=[]
        for point in modes(order,fwhm):
            r=ray_state(w,point['xy_mm'],planes);mix=inverse@r['jones']
            table.append({**point,'shift_m':((r['center_mm']-base['center_mm'])[:2]*1e-3).tolist(),
                          'carrier':r['carrier'].tolist(),'mix_real':mix.real.tolist(),'mix_imag':mix.imag.tolist()})
        tables[str(order)]=table
    return base,tables
