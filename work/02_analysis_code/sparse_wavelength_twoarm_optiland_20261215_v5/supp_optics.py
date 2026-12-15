"""Physical coordinates, explicit dielectric ports and per-ray polarisation."""
from supp_guard import verify
verify()
from illum import *
import trace as plate_sys,fold as cube_sys
from copy import deepcopy
from functools import lru_cache
modes=['Metal','Diel','AR005','Bare']
bs=np.array([.38,.47,.47,.47])
passive=np.array([.99,.995,.995,1.])
spec0=op.load_eq99x_spectrum()
coats=[]
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def norm(a):return np.sqrt(dot(a,a))
def unit(a):return a/np.maximum(norm(a)[:,None],1e-30)
def basis(k,n):
 s=np.cross(k,n)
 bad=norm(s)<1e-11
 if np.any(bad):
  q=k[bad]
  s[bad]=np.cross(q,np.eye(3)[np.argmin(abs(q),axis=1)])
 s=unit(s)
 return np.stack((s,np.cross(s,k)),axis=1)
@lru_cache(None)
def dielectric(n1,n2):
 optic=op.Optic(name='Planar interface')
 optic.surfaces.add(index=0,z=-100,material=op.IdealMaterial(n=n1))
 optic.surfaces.add(index=1,z=0,material=op.IdealMaterial(n=n2))
 return optic
def snell(b,p,n,n1,n2):
 a=op.build_orthonormal_frame(n)
 pos=(b.pos-p)@a
 k=b.dir@a
 r=op.RealRays(x=pos[:,0],y=pos[:,1],z=pos[:,2],L=k[:,0],M=k[:,1],N=k[:,2],intensity=np.ones(len(k)),wavelength=np.full(len(k),b.wavelength_um))
 r.opd=np.zeros(len(k))
 dielectric(n1,n2).surfaces[1].trace(r)
 b.set_pos_dir(p+np.c_[r.x,r.y,r.z]@a.T,np.c_[r.L,r.M,r.N]@a.T)
 b.opd+=r.opd
 b.alive&=(r.i>0)&(r.opd>=-1e-7)&np.isfinite(r.opd)
class Beam:
 def __init__(self,b,cube,ghost=False):
  self.b=b
  self.cube=cube
  self.sys=cube_sys if cube else plate_sys
  self.w=b.wavelength_um*1000
  self.n=idx(self.w)
  self.mirror=ko.duv_al_reflectance(self.w)
  self.field=basis(b.dir,Y)
  self.bare=self.field.copy() if ghost else None
  self.factor=np.ones(3)
  self.events=[]
  self.hits=[]
  self.maxerr=0
 def copy(self):return deepcopy(self,{id(self.sys):self.sys})
 def hit(self,key):
  if self.bare is None:self.hits.append((key,self.b.pos[self.b.alive]))
 def prune(self):
  b=self.b;i=b.alive
  self.field=self.field[i]
  if self.bare is not None:self.bare=self.bare[i]
  self.b=op.RayBundle(*b.pos[i].T,*b.dir[i].T,b.opd[i],b.weight[i],np.ones(i.sum(),bool),b.wavelength_um)
 def event(self,name,k,n,kind,n1=1.,n2=1.):
  b=self.b
  d=b.dir
  if n is None:n=unit(k-d)
  inc=basis(k,n)
  out=np.stack((inc[:,0],np.cross(inc[:,0],d)),axis=1)
  active=b.alive
  if kind in ('T','R'):p=bs[:3]
  elif kind=='M':p=np.full(3,self.mirror)
  elif kind in ('AR','win'):p=passive[:3]
  elif kind=='ghost':p=1-passive[:3]
  elif kind=='silicon':p=np.full(3,.075)
  else:p=np.ones(3)
  refl=kind in ('M','R','sample','ghost','silicon')
  signs=np.array([-1.,1.]) if refl else np.ones(2)
  if name=='coat_from_glass':signs*=-1
  def project(f,amp):
   return ((f@inc.transpose(0,2,1))*amp)@out
  self.field=project(self.field,signs)
  self.factor*=p
  if self.bare is not None:
   if kind in ('AR','win','ghost'):
    ci=np.abs(k@n)
    ct=np.sqrt(np.maximum(0,1-(n1/n2)**2*(1-ci**2)))
    rr=np.stack(((n1*ci-n2*ct)/(n1*ci+n2*ct),(n2*ci-n1*ct)/(n2*ci+n1*ct)),1)
    amp=rr if kind=='ghost' else np.sqrt(np.maximum(0,1-rr*rr))
    self.bare=project(self.bare,amp[:,None,:])
   else:self.bare=project(self.bare,signs*np.sqrt(.55 if kind=='silicon' else p[1]))
  if active.any():
   f=self.field[active]
   self.maxerr=max(self.maxerr,np.max(abs(f@f.transpose(0,2,1)-np.eye(2))),np.max(abs((f*d[active,None,:]).sum(2))))
  self.events.append((name,kind,int(active.sum()),*self.factor,self.energy()[-1]))
 def energy(self):
  a=self.b.alive
  r=np.sum(self.field[a]**2)/2/len(a)
  return np.r_[r*self.factor,np.sum(self.bare[a]**2)/2/len(a) if self.bare is not None else 0.]
 def plane(self,name,key,p,n,n1,n2,kind='AR',r=12.7):
  k=self.b.dir
  snell(self.b,p,n,n1,n2)
  self.b.alive&=norm(self.b.pos-p)<=r
  self.event(name,k,n,kind,n1,n2)
  self.hit(key)
 def mirror_at(self,name,key,p,n,kind='M',medium=1.,other=1.,radius=12.7):
  k=self.b.dir
  last=self.b.opd.copy()
  op.trace_flat_mirror(self.b,p,n,radius)
  self.b.opd[:]=last+(self.b.opd-last)*medium
  self.event(name,k,n,kind,medium,other)
  self.hit(key)
 def parabola(self,key,params):
  k=self.b.dir
  op.trace_oap45(self.b,*params)
  self.event(key,k,None,'M')
  self.hit(key)
 def port(self,ref,reverse=False,backghost=False,compghost=''):
  # Two possible inputs: illumination +Z or reverse output -X
  n=self.n
  t=-X if ref else Z
  if self.cube:
   d=-X if reverse else Z
   self.plane('cube_entry','BS',C-12.7*d,d,1,n)
   if ref!=reverse:self.mirror_at('cube_R','BS',C,N,'R',n,n,18)
   else:self.plane('cube_T','BS',C,N if not reverse else -N,n,n,'T',18)
   if backghost:
    self.mirror_at('cube_exit_R','BS',C+12.7*t,t,'ghost',n,1)
    return
   self.plane('cube_exit','BS',C+12.7*t,t,n,1)
   return
  if reverse:self.plane('BS_rev_entry','BS',C+3*N,-N,1,n)
  if backghost:
   self.plane('BS_T','BS',C,N,1,n,'T')
   self.mirror_at('BS_rear_R','BS',C+3*N,N,'ghost',n,1)
   self.plane('BS_T_rev','BS',C,-N,n,1,'T')
  elif ref!=reverse:self.mirror_at('coat_from_glass' if reverse else 'coat_air','BS',C,N,'R',n if reverse else 1)
  else:self.plane('BS_T','BS',C,-N if reverse else N,n if reverse else 1,1 if reverse else n,'T')
  if not ref:self.plane('BS_AR','BS',C+3*N,N,n,1)
  else:
   p=C-19*X
   if compghost=='front':
    self.mirror_at('CBS_front_R','CompBS',p,-N,'ghost',1,n)
    return
   self.plane('CBS_in','CompBS',p,-N,1,n)
   if compghost=='rear':
    self.mirror_at('CBS_rear_R','CompBS',p-3*N,-N,'ghost',n,1)
    self.plane('CBS_out','CompBS',p,N,n,1)
   else:self.plane('CBS_out','CompBS',p-3*N,-N,n,1)
 def terminal(self,ref,ghost='',tilt=0,wedge=0):
  t=-X if ref else Z
  end=C-53*X if ref else np.zeros(3)
  p=end-(20.5 if self.cube else 9)*t if ref else -3*Z
  n=self.n
  ax=Rotation.from_euler('y',tilt,degrees=True).apply(t)
  ax2=Rotation.from_euler('y',tilt+wedge,degrees=True).apply(t)
  key='CompRF' if ref else 'RF'
  if ghost=='front':
   self.mirror_at(key+'_front_R',key,p,ax,'ghost',1,n)
   return
  self.plane(key+'_in',key,p,ax,1,n)
  if ghost=='rear':self.mirror_at(key+'_rear_R',key,p+3*ax,ax2,'ghost',n,1)
  else:
   self.plane(key+'_out',key,p+3*ax,ax2,n,1)
   self.mirror_at('reference' if ref else 'sample','Ref' if ref else 'RF',end,t,'M' if ref else 'sample')
   self.plane(key+'_rev_in',key,p+3*ax,-ax2,1,n)
  self.plane(key+'_rev_out',key,p,-ax,n,1)
 def combine(self,ref,internal=False):
  n=self.n
  t=-X if ref else Z
  if self.cube:
   if not internal:self.plane('cube_return','BS',C+12.7*t,-t,1,n)
   if ref:self.plane('cube_T_out','BS',C,N,n,n,'T',18)
   else:self.mirror_at('coat_from_glass','BS',C,N,'R',n,n,18)
   self.plane('cube_output','BS',C+12.7*X,X,n,1)
  else:
   if ref:
    p=C-19*X
    self.plane('CBS_ret1','CompBS',p-3*N,N,1,n)
    self.plane('CBS_ret2','CompBS',p,N,n,1)
    self.plane('BS_out_T','BS',C,N,1,n,'T')
   else:
    self.plane('BS_ret','BS',C+3*N,-N,1,n)
    self.mirror_at('coat_from_glass','BS',C,N,'R',n)
   self.plane('BS_out_AR','BS',C+3*N,N,n,1)
 def train(self,m,reverse=False):
  s=self.sys
  p,q,h,a,c,l=s.layout(self.cube,m)
  seq=[(0,p,X,U,152.4),(1,q,U,-Y,152.4),(2,a,-Y,s.J,25.4),(3,c,s.J,-Y if self.cube else -Z,m*25.4)]
  for args in (seq[:2] if m==1 else seq[2:])[::(-1 if reverse else 1)]:
   name=['OAP4','OAP5','R1','R2'][args[0]]
   k=self.b.dir
   s.surface(self.b,*args,s.zero,reverse)
   self.event(name,k,None,'M')
   self.hit(name)
 def mask(self):
  h=self.sys.layout(self.cube)[2]
  op.trace_plane_aperture(self.b,h,Y)
  self.hit('Mask')
  xy=(self.b.pos-h)@E
  self.b.alive&=(np.linalg.norm(xy[:,None]-Q,axis=2)<.1).any(1)
  return xy
 def detector(self,m,retro=None):
  s=self.sys
  p,q,h,a,c,l=s.layout(self.cube,m)
  d,f,o=(-Y,E,h-.3*Y) if m==1 else (-Y if self.cube else -Z,s.G,l)
  if m>1:self.train(m)
  if retro is not None:
   n=d*np.cos(retro)+f[:,0]*np.sin(retro)
   self.mirror_at('PD_R','PD',o if m==1 else o-d,n,'silicon' if m==1 else 'ghost',1,self.n,18)
  else:
   if m>1:
    # Zero-thickness protection in throughput model; registered direction before/after window.
    self.plane('PD_win_in','PD',o-d,d,1,self.n,'win',18)
    self.plane('PD_win_out','PD',o-d,d,self.n,1,'win',18)
   op.trace_plane_aperture(self.b,o,d)
   self.hit('PD')
  xy=(self.b.pos-o)@f/m
  self.b.alive&=(np.linalg.norm(xy[:,None]-Q,axis=2)<{1:.1,16:1.75/16,24:2.5/24}[m]).any(1)
  return xy
if __name__=='__main__':
 for cube in [0,1]:
  a=plate_sys if not cube else cube_sys
  src,x=a.launch(400,.015,64,cube)
  for r in [0,1]:
   c=Beam(src.copy(),cube,True)
   c.port(r);c.terminal(r);c.combine(r)
   other=a.arm(src,r,cube)
   print(cube,r,c.b.alive.mean(),np.max(abs(other.pos-c.b.pos)),np.max(abs(other.dir-c.b.dir)),np.max(abs(other.opd-c.b.opd)),c.maxerr)
   c.train(1);c.mask();c.detector(24)
   print(c.energy(),c.maxerr)
