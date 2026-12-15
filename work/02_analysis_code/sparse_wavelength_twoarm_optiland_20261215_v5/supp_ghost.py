from supp_optics import *
cube=int(sys.argv[1])
sysopt=cube_sys if cube else plate_sys
nray=512
rows=[];ledger=[]
def record(b,tag,m,r,j=-1,deg=0):
 ref=baseline[m,r]
 if b.b.alive.any():
  b.detector(m)
 geom=b.b.alive.mean()
 for i,evt in enumerate(b.events):ledger.append([w,m,tag,r,j,deg,i,*evt])
 charge=b.energy()
 relative=charge/ref
 for i,k in enumerate(modes):
  rows.append([w,m,tag,r,j,deg,k,geom,charge[i],ref[i],relative[i],b.maxerr])
def delivery(c):
 c.train(1)
 c.mask()
 return c
def make(r,path='',tilt=0,wedge=0):
 c=Beam(src.copy(),cube,True)
 c.port(r,backghost=path=='BSback',compghost=path[4:] if path.startswith('CBS_') else '')
 if path.startswith('CBS_'):
  # Surface sends the beam toward +Z. Require crossing the BS-output half-space
  # before reaching Z=0 and intersection of the physical OAP4 aperture.
  k=c.b.dir
  to4=(sysopt.layout(False)[0][0]-20-c.b.x)/np.maximum(k[:,0],1e-15)
  c.b.alive&=(k[:,0]>0)&(to4>0)&(c.b.z+to4*k[:,2]<0)
  if c.b.alive.any():delivery(c)
  return c
 internal=path=='BSback' and cube
 if not internal:c.terminal(r,path,tilt,wedge)
 c.combine(r,internal)
 return delivery(c)
for w in [289,400,597]:
 src,x=sysopt.launch(w,.015,nray,cube)
 baseline={}
 for r in [0,1]:
  standard=make(r)
  for m in [1,16,24]:
   c=standard.copy()
   c.detector(m)
   baseline[m,r]=c.energy()
   assert np.min(baseline[m,r])>0
   record(standard.copy(),'signal',m,r)
  branches=[('front',0,0),('rear',0,0)]
  if cube or r:branches.append(('BSback',0,0))
  if r:
   branches.extend([('front',1,0),('rear',1,0),('front',0,.5),('rear',0,.5),('main_tilt',1,0),('main_wedge',0,.5)])
   if not cube:branches.extend([('CBS_front',0,0),('CBS_rear',0,0)])
  for key,angle,wedge in branches:
   b=make(r,key,angle,wedge)
   for m in [1,16,24]:
    record(b.copy(),key+('_wedge' if wedge else ''),m,r,deg=angle+wedge)
  for m in [1,16,24]:
   for degree in range(6):
    retro=standard.copy()
    retro.detector(m,np.deg2rad(degree))
    if m>1:retro.train(m,True)
    retro.mask()
    retro.train(1,True)
    for j in [0,1]:
     c=retro.copy()
     if c.b.alive.any():
      c.port(j,reverse=True)
      c.terminal(j)
      c.combine(j)
      delivery(c)
     record(c,'retro',m,r,j,degree)
  print(cube,w,r,flush=True)
pd.DataFrame(rows,columns='nm M path first second angle mode capture power signal relative orth_error'.split()).to_csv(O/f'supp_ghost_{cube}.csv',index=False)
pd.DataFrame(ledger,columns='nm M path first second angle seq interface kind survivors Metal Diel AR005 bare_with_clip'.split()).to_csv(O/f'supp_ledger_{cube}.csv',index=False)
