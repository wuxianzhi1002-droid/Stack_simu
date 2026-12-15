from trace import *
def scan():
 rng=np.random.default_rng(1215)
 yield 'nom',zero
 for i in range(4):
  for j in range(6):
   for step in ([50,100,200] if j<3 else [.02,.05,.1]):
    for sign in [-1,1]:
     e=zero.copy()
     e[i,j]=sign*step
     yield f'{i}_{j}_{sign*step}',e
 for i in range(100):
  yield f'MC{i}',rng.uniform(-1,1,(4,6))*[50,50,50,.02,.02,.02]
def test():
 trials=list(scan())
 dump('poses.json',dict(trials))
 out=[]
 for w in [289,400,597,600]:
  src,x=launch(w,.015,256)
  # matched arms coincide before common train
  b0=arm(src)
  for key,e in trials:
   b=b0.copy()
   relay(b,err=e)
   h=screen(b)
   for m in [1,16,24]:
    v,ok=detect(b,m,err=e)
    rad={1:.1,16:1.75/16,24:2.5/24}[m]
    j=matrix(v,ok&(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1),rad)
    for z in range(5):
     bias=(v-x).reshape(5,-1,2)[z].mean(0)
     out.append([w,key,m,z,j[z,z],max(np.delete(j[z],z)),*bias,np.linalg.norm(bias)*1000])
  pd.DataFrame(out,columns='nm case M roi joint xt dx dy bias_um'.split()).to_csv(O/'tolerance.csv',index=False)
  print(w)
def visibility():
 rows=[]
 for w in W:
  src,x=launch(w,.015,2048)
  a=arm(src)
  relay(a)
  u=screen(a)
  for axis in [0,1]:
   for tilt,dz in ([(0,s) for s in [0,w/8,w/4,3*w/8,5000,-5000]] if not axis else [])+[(t,0) for t in [2,5,10,50,100,200]]:
    b=arm(src,True,dz=dz*1e-6,tilt=tilt*1e-6,axis=axis)
    relay(b)
    v=screen(b)
    # project eikonal to common transverse coordinate
    d=(v-u)@E.T
    phase=(b.opd-a.opd-(d*(a.dir+b.dir)/2).sum(1))*1e6
    sh=np.linalg.norm(d,axis=1)
    # overlap of two uniform angular disks
    t=np.clip(np.pi*.03*sh*1e6/w,0,None)
    from scipy.special import j1
    overlap=np.divide(2*j1(t),t,out=np.ones_like(t),where=t!=0)
    ok1=np.linalg.norm(u-np.repeat(Q,2048,axis=0),axis=1)<.1
    ok2=np.linalg.norm(v-np.repeat(Q,2048,axis=0),axis=1)<.1
    avg=lambda y:y.reshape(5,-1).mean(1)
    vc=2*abs(avg(overlap*np.exp(2j*np.pi*phase/w)*ok1*ok2))/(avg(ok1)+avg(ok2))
    beta=np.linalg.lstsq(np.c_[np.ones(5),Q],avg(phase)/2,rcond=None)[0]
    for z in range(5):rows.append([w,axis,tilt,dz,z,avg(sh)[z]*1000,avg(phase)[z],vc[z],*beta[1:]])
 pd.DataFrame(rows,columns='nm axis tilt_urad dz_nm roi shear_um opd_nm V betaX_urad betaY_urad'.split()).to_csv(O/'visibility.csv',index=False)
visibility()
test()
