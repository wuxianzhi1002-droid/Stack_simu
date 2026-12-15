from trace import *
def interface(b,o,n,n1,n2):
 frame=op.build_orthonormal_frame(n)
 optic=op.Optic(name='refractive')
 optic.surfaces.add(index=0,z=-12,material=op.IdealMaterial(n=n1))
 optic.surfaces.add(index=1,z=0,material=op.IdealMaterial(n=n2))
 p=(b.pos-o)@frame
 d=b.dir@frame
 a=op.RealRays(x=p[:,0],y=p[:,1],z=p[:,2],L=d[:,0],M=d[:,1],N=d[:,2],intensity=np.ones(len(p)),wavelength=np.full(len(p),b.wavelength_um))
 a.opd=np.zeros(len(p))
 optic.surfaces[1].trace(a)
 b.set_pos_dir(o+np.c_[a.x,a.y,a.z]@frame.T,np.c_[a.L,a.M,a.N]@frame.T)
 b.opd+=a.opd
 b.alive&=(a.i>0)&(a.opd>=0)
def path(src,t,wedge,rear):
 b=src.copy()
 p=C+19*Z
 plate(b,p,N)
 n=idx(b.wavelength_um*1000)
 u=Rotation.from_euler('y',t,degrees=True).apply(Z)
 v=Rotation.from_euler('y',t+wedge,degrees=True).apply(Z)
 f=-9*Z
 r=f+3*u
 interface(b,f,u,1,n)
 if rear:
  old=b.opd.copy()
  op.trace_flat_mirror(b,r,v)
  b.opd[:]=old+n*(b.opd-old)
 else:
  interface(b,r,v,n,1)
  op.trace_flat_mirror(b,0*Z,Z)
  interface(b,r,-v,1,n)
 interface(b,f,-u,n,1)
 plate(b,p+3*N,-N)
 flip(b)
 plate(b,C,N)
 relay(b)
 return b
rows=[]
for w in W:
 src,x=launch(w,.015,1024)
 base=arm(src)
 relay(base)
 xy=screen(base)
 for t,d in [(0,0),(0,.5),(1,0)]:
  for rear in [0,1]:
   b=path(src,t,d,rear)
   h=screen(b)
   opd=(b.opd-base.opd-((h-xy)@E.T*(b.dir+base.dir)/2).sum(1))*1e6
   for m in [1,16,24]:
    v,ok=detect(b,m)
    j=matrix(v,ok&(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1),{1:.1,16:1.75/16,24:2.5/24}[m])
    rows.append([w,t,d,rear,m,opd.mean(),opd.std(),np.trace(j)/5,j.sum()/5,b.alive.mean()])
pd.DataFrame(rows,columns='nm tilt wedge rear M opd_nm std_nm joint capture alive'.split()).to_csv(O/'wedge.csv',index=False)
