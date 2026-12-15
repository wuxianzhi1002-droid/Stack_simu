from supp_optics import *
out=[];steps=[]
def finish(c,path,m,r,j,angle):
 if c.b.alive.any():
  c.train(1);c.mask();c.detector(m)
 for i,e in enumerate(c.events):steps.append([cube,w,path,m,r,j,angle,i,*e])
 for code,value,signal in zip(modes,c.energy(),base[m]):
  out.append([cube,w,path,m,r,j,angle,code,c.b.alive.mean(),value,signal,value/signal])
for cube in [0,1]:
 s=cube_sys if cube else plate_sys
 for w in [289,400,597]:
  src,x=s.launch(w,.015,512,cube)
  n=idx(w)
  for r in [0,1]:
   obj=Beam(src.copy(),cube,True)
   obj.port(r);obj.terminal(r)
   signal=obj.copy()
   signal.combine(r);signal.train(1);signal.mask()
   base={}
   for m in [1,16,24]:
    det=signal.copy()
    det.detector(m)
    base[m]=det.energy()
    for angle in range(6):
     b=signal.copy()
     o=s.layout(cube,m)
     if m==1:
      b.detector(m,np.deg2rad(angle))
      # AR scenario R=0.005 rather than chip R=0.075
      b.factor[2]*=.005/.075
      event=list(b.events[-1]);event[5]=b.factor[2];b.events[-1]=tuple(event)
      path='chip'
     else:
      b.train(m)
      d=-Y if cube else -Z
      u=d*np.cos(np.deg2rad(angle))+s.G[:,0]*np.sin(np.deg2rad(angle))
      p=o[-1]-d
      b.plane('cover_air','PD',p,u,1,n,'AR',18)
      b.mirror_at('cover_rear','PD',p+.5*u,u,'ghost',n,1,18)
      b.plane('cover_glass','PD',p,-u,n,1,'AR',18)
      xy=(b.b.pos-p)@s.G/m
      b.b.alive&=(np.linalg.norm(xy[:,None]-Q,axis=2)<(1.75/16 if m==16 else 2.5/24)).any(1)
      b.train(m,True)
      path='cover_rear'
     b.mask();b.train(1,True)
     for j in [0,1]:
      c=b.copy()
      if c.b.alive.any():
       c.port(j,reverse=True);c.terminal(j);c.combine(j)
      finish(c,path,m,r,j,angle)
   # Internal reflection at BS output face after initial arm return.
   c=obj.copy()
   original=c.plane
   def patched(name,key,p,axis,n1,n2,*args):
    if name in ('cube_output','BS_out_AR'):
     c.mirror_at('BS_output_R','BS',p,axis,'ghost',n,1)
    else:original(name,key,p,axis,n1,n2,*args)
   c.plane=patched
   c.combine(r)
   del c.plane
   if cube:
    for j in [0,1]:
     b=c.copy()
     if j:b.plane('cube_internal_T','BS',C,-N,n,n,'T',18)
     else:b.mirror_at('cube_internal_R','BS',C,N,'R',n,n,18)
     t=-X if j else Z
     b.plane('cube_to_arm','BS',C+12.7*t,t,n,1)
     b.terminal(j);b.combine(j)
     for m in base:finish(b.copy(),'BS_out',m,r,j,0)
   else:
    c.mirror_at('coat_from_glass','BS',C,N,'R',n)
    c.plane('BS_out_AR','BS',C+3*N,N,n,1)
    for m in base:finish(c.copy(),'BS_out',m,r,-1,0)
  print(cube,w)
pd.DataFrame(out,columns='cube nm path M first second angle mode capture power signal relative'.split()).to_csv(O/'supp_return.csv',index=False)
pd.DataFrame(steps,columns='cube nm path M first second angle seq interface kind survivors Metal Diel AR005 bare_with_clip'.split()).to_csv(O/'supp_return_ledger.csv',index=False)
