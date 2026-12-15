from supp_guard import verify
verify()
from fold import *
from scipy.signal import fftconvolve
poses=read(O/'poses.json')
raw=[];results=[];selected={}
rad={1:.1,16:1.75/16,24:2.5/24}
def through(v):return (np.linalg.norm(v[:,None]-Q,axis=2)<.1).any(1)
def paths(src,e):
 b=src.copy()
 relay(b,1,True,e)
 h=screen(b,1,True)
 for m in rad:
  v,ok=detect(b,m,True,e)
  yield m,h,v,ok&through(h)
def kernel(w,m,n):
 dx=2/n
 axis=(np.arange(n)-n//2)*dx
 f=np.fft.fftfreq(n,dx)
 f2=f[:,None]**2+f**2
 lam=w*1e-6
 angular=np.sqrt(1/lam**2-f2)
 # B1 free-space angular spectrum; B2 finite circular pupil at conjugate.
 pupil=(f2<=(.015/lam)**2)*np.exp(2j*np.pi*(angular-1/lam)*(.30 if m==1 else 0))
 psf=abs(np.fft.fftshift(np.fft.fft2(pupil)))**2
 return axis,psf/psf.sum()
def integrate(w,m,key,h,v,ok,n):
 axis,k=kernel(w,m,n)
 dx=2/n
 edge=np.r_[axis,1+dx]-.5*dx
 masks=[(axis[:,None]-q[0])**2+(axis-q[1])**2<=rad[m]**2 for q in Q]
 for z in range(5):
  pts=(h if m==1 else v)[(np.arange(len(ok))//8192==z)&ok]
  hist=np.histogram2d(*pts.T,bins=edge)[0]/8192
  grid=fftconvolve(hist,k,mode='full')[n//2:n+n//2,n//2:n+n//2]
  vals=[max(0.,grid[mask].sum()) for mask in masks]
  results.append([w,m,key,n,z,vals[z],max(np.delete(vals,z)),*vals])
for w in [289,600]:
 s,x=launch(w,.015,512,True)
 a=arm(s,False,True)
 src,x2=launch(w,.015,8192,True)
 aa=arm(src,False,True)
 bb=arm(src,True,True)
 for scale in ['wide','fine']:
  rank={m:[] for m in rad}
  for key,pose in poses.items():
   if not key.startswith('MC'):continue
   e=np.array(pose)*(1 if scale=='wide' else np.array([.1]*3+[.05]*3))
   for m,h,v,ok in paths(a,e):
    bias=np.linalg.norm((v-x).reshape(5,-1,2).mean(1),axis=1).max()
    j=matrix(v,ok,rad[m])
    raw.append([w,m,scale,key,bias,np.diag(j).min(),(j-np.diag(np.diag(j))).max()])
    rank[m].append((bias,key,e))
  for m in rad:
   bias,key,e=sorted(rank[m],key=lambda v:v[0])[94]
   selected[f'{w}_{m}_{scale}']=dict(key=key,pose=e,bias=bias)
   for label,err in [(scale+'_'+key,e)]+([('nom',zero)] if scale=='fine' else []):
    _,h,v,ok=next(t for t in paths(aa,err) if t[0]==m)
    _,u,q,j=next(t for t in paths(bb,err) if t[0]==m)
    np.testing.assert_allclose(v,q,atol=1e-10)
    assert np.array_equal(ok,j)
    for n in [512,1024]:integrate(w,m,label,h,v,ok&j,n)
  print(w,scale,flush=True)
dump('supp_p95.json',selected)
pd.DataFrame(raw,columns='nm M scale case bias_mm joint xt'.split()).to_csv(O/'supp_mc.csv',index=False)
pd.DataFrame(results,columns='nm M case n roi joint xt c0 c1 c2 c3 c4'.split()).to_csv(O/'supp_diff.csv',index=False)
