from trace import *
from scipy.signal import fftconvolve
d=pd.read_csv(O/'tolerance.csv')
poses=read(O/'poses.json')
rows=[]
for w in [289,600]:
 src,x=launch(w,.015,8192)
 a=arm(src)
 for m in [1,16,24]:
  t=d[(d.nm==w)&(d.M==m)&d.case.str.startswith('MC')]
  risk=t.groupby('case').bias_um.max().sort_values()
  for key in ['nom',risk.index[94]]:
   e=np.array(poses[key])
   b=a.copy()
   relay(b,err=e)
   h=screen(b)
   through=(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1)
   v,ok=detect(b,m,err=e)
   # Incoherent disk PSF, object space. B1 angular propagation replaced by pupil defocus.
   if m==1:v=h
   for n in [512,1024]:
    dx=2/n
    grid=(np.arange(n)-n//2)*dx
    r2=grid[:,None]**2+grid**2
    f2=r2/(n*dx**2)**2
    wl=w*1e-6
    pupil=(f2<=(.015/wl)**2)*np.exp(-1j*np.pi*wl*f2*(.3 if m==1 else 0))
    psf=abs(np.fft.fftshift(np.fft.fft2(pupil)))**2
    psf/=psf.sum()
    rad={1:.1,16:1.75/16,24:2.5/24}[m]
    for i in range(5):
     hit=v[(np.arange(len(v))//8192==i)&through&ok]
     geom=np.histogram2d(*hit.T,bins=np.r_[grid,1+dx]-dx/2)[0]/8192
     power=fftconvolve(geom,psf,'full')[n//2:n+n//2,n//2:n+n//2]
     vals=[power[(grid[:,None]-u)**2+(grid-y)**2<=rad**2].sum() for u,y in Q]
     rows.append([w,m,key,n,i,vals[i],max(np.delete(vals,i)),*vals])
pd.DataFrame(rows,columns='nm M case n roi joint xt c0 c1 c2 c3 c4'.split()).to_csv(O/'diffraction.csv',index=False)
