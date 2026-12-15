from base import *
from scipy.spatial.transform import Rotation
from scipy.stats import qmc
X,Y,Z=np.eye(3)
C=-53*Z
N=(X+Z)/np.sqrt(2)
H=np.eye(3)-2*np.outer(N,N)
Q=np.array(ko.ROI_CENTERS_MM)
def reflect(d,e):
 n=(d-e)/np.linalg.norm(d-e)
 return np.eye(3)-2*np.outer(n,n)
U=(Y-X)/np.sqrt(2)
J=(Y-Z)/np.sqrt(2)
def layout(cube=False,m=16):
 f=152.4
 p=C+(f-53+(28.4*(1-1/idx(400.)) if cube else 3.68))*X+(0 if cube else 2*g['x_shift_400_mm'])*Z
 q=p+330*U
 h=q-f*Y
 a=h-25.4*Y
 b=a+100*J
 return [p,q,h,a,b,b-m*25.4*Y]
def frame(d,c,e):return -reflect(c,e)@reflect(d,c)
E=frame(X,U,-Y)@H@np.stack([X,Y]).T
G=frame(-Y,J,-Y)@E
def rays(w,na,n,point=False):
 t=qmc.Sobol(4,seed=1215).random_base2(int(np.ceil(np.log2(n))))[:n]
 def disk(i):return np.tile(np.sqrt(t[:,i,None])*np.stack([np.cos(2*np.pi*t[:,i+1]),np.sin(2*np.pi*t[:,i+1])],1),(5,1))
 xy=np.repeat(Q,n,axis=0)+(.0 if point else .1)*disk(0)
 uv=na*disk(2)
 return op.RayBundle(*xy.T,np.full(n*5,-.000001),*uv.T,-np.sqrt(1-(uv**2).sum(1)),np.zeros(5*n),np.ones(5*n),np.ones(5*n,bool),w/1000),xy
def flip(b):
 b.set_pos_dir((b.pos-C)@H+C,b.dir@H)
def back(b):
 b.set_pos_dir(b.pos,-b.dir)
 b.opd*=0
def plate(b,p,n,t=3,wedge=0):
 return op.trace_flat_plate(b,p,n,t,idx(b.wavelength_um*1000),12.7,wedge)
def launch(w,na,n,cube=False,point=False):
 b,xy=rays(w,na,n,point)
 plate(b,0*X,-Z)
 if cube:plate(b,C+12.7*Z,-Z,25.4)
 else:plate(b,C+3*N,-N)
 op.trace_plane_aperture(b,-80*Z,-Z)
 back(b)
 return b,xy
def arm(src,ref=False,cube=False,dz=0,tilt=0,ghost='',angle=0,axis=0):
 b=src.copy()
 # Unfold around BS coating. Compensation substrate translates parallel to itself.
 p=C+19*Z if ref else C
 rf=Z*(-20.5 if ref else -3)
 u=Z*np.cos(angle)+X*np.sin(angle)
 if ghost=='BSback':
  op.trace_flat_mirror(b,C+3*N,N,12.7)
  return b
 if ghost=='CBS':
  op.trace_flat_mirror(b,p,N,12.7)
  flip(b)
  return b
 if cube:plate(b,C-12.7*Z,Z,25.4)
 else:plate(b,p,N)
 if ghost=='RF':op.trace_flat_mirror(b,rf,u,12.7)
 else:
  plate(b,rf,u)
  # analytically translate origin upstream to permit a coincident end plane
  b.set_pos_dir(b.pos-.1*b.dir,b.dir)
  b.opd-=.1
  op.trace_flat_mirror(b,Z*dz,Z+tilt*(X if axis==0 else Y),12.7)
  plate(b,rf+3*u,-u)
 if cube:plate(b,C+12.7*Z,-Z,25.4)
 else:
  plate(b,p+3*N,-N)
  # third crossing follows reflection (A) or transmission (B)
  b.set_pos_dir(b.pos-1*b.dir,b.dir)
  b.opd-=1
  flip(b)
  plate(b,C,N)
 if cube:flip(b)
 return b
def surface(b,i,p,d,e,f,err,rev=False):
 r=Rotation.from_rotvec(np.deg2rad(err[i,3:])).as_matrix()
 if rev:d,e=-e,-d
 op.trace_oap45(b,p+err[i,:3]/1000,r@d,r@e,f,[11.43,11.43,4,6][i],['focus_to_collimated','collimated_to_focus'][(i+rev)%2])
zero=np.zeros((4,6))
def relay(b,m=1,cube=False,err=zero,rev=False):
 p,q,h,a,c,l=layout(cube,m)
 seq=[(0,p,X,U,152.4),(1,q,U,-Y,152.4),(2,a,-Y,J,25.4),(3,c,J,-Y,25.4*m)]
 for s in (seq[:2] if m==1 else seq[2:])[::(-1 if rev else 1)]:surface(b,*s,err,rev)
def screen(b,m=1,cube=False,gap=0):
 p,q,h,a,c,l=layout(cube,m)
 o,d,e=(h-gap*Y,-Y,E) if m==1 else (l,-Y,G)
 op.trace_plane_aperture(b,o,d)
 return (b.pos-o)@e/m
def detect(b,m,cube=False,err=zero):
 b=b.copy()
 if m>1:relay(b,m,cube,err)
 xy=screen(b,m,cube,.30)
 return xy,b.alive
def matrix(x,ok,r=.1):
 return ((np.linalg.norm(x[:,None]-Q,axis=2)<=r)&ok[:,None]).reshape(5,-1,5).mean(1)
if __name__=='__main__':
 for cube in [False,True]:
  s,x=launch(400,.015,128,cube,True)
  for ref in [False,True]:
   b=arm(s,ref,cube)
   print(cube,ref,b.alive.mean(),b.pos.mean(0),b.opd.mean())
   relay(b,1,cube)
   print(screen(b,1,cube).reshape(5,-1,2).mean(1),b.alive.mean())
   for m in [16,24]:
    xy,ok=detect(b,m,cube)
    print(m,xy.reshape(5,-1,2).mean(1),ok.mean())
