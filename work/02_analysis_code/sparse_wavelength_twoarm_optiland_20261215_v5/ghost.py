from trace import *
def mask(b):
 xy=screen(b)
 b.alive&=(np.linalg.norm(xy[:,None]-Q,axis=2)<.1).any(1)
def count(b,m):
 b=b.copy()
 relay(b)
 mask(b)
 x,ok=detect(b,m)
 return np.mean(ok&(np.linalg.norm(x[:,None]-Q,axis=2)<{1:.1,16:1.75/16,24:2.5/24}[m]).any(1))
def retro(b,m,a):
 b=b.copy()
 relay(b)
 mask(b)
 if m!=1:relay(b,m)
 p,q,h,r,t,l=layout(m=m)
 d,f,o=(-Y,E,h-.3*Y) if m==1 else (-Z,G,l+1*Z)
 op.trace_flat_mirror(b,o,d*np.cos(a)+f[:,0]*np.sin(a),18)
 if m!=1:relay(b,m,rev=True)
 xy=(b.pos-o)@f
 if m==1:b.alive&=(np.linalg.norm(xy[:,None]-Q,axis=2)<.1).any(1)
 op.trace_plane_aperture(b,h,Y)
 b.alive&=(np.linalg.norm(((b.pos-h)@E)[:,None]-Q,axis=2)<.1).any(1)
 relay(b,rev=True)
 plate(b,C+3*N,-N)
 flip(b)
 # after BS reflection, propagate to A or unfolded matched B
 b.set_pos_dir(b.pos-2*b.dir,b.dir)
 b.opd-=2
 return b
rows=[]
for w in [289,400,597]:
 src,x=launch(w,.015,1024)
 sig=arm(src)
 n=idx(w)
 ng=n-w*(idx(w+.01)-idx(w-.01))/.02
 for m in [1,16,24]:
  base=count(sig,m)
  def log(tag,a,b,opd=0):
   capture=count(b,m)
   for ar in [.005,((n-1)/(n+1))**2]:
    ratio=capture/base*ar
    if tag.startswith('PD'):ratio*=.47**2*ko.duv_al_reflectance(w)**(4+4*(m!=1))*(1-ar)**(8 if tag=='PD_A' else 10)
    gamma=np.exp(-(np.pi*.05*opd/w**2)**2/(4*np.log(2)))
    rows.append([w,m,tag,a,ar,base,capture,ratio,gamma,2*np.sqrt(ratio)*gamma])
  log('RF',0,arm(src,ghost='RF'),6e6*ng)
  for a in [0,.5,1]:
   log('CompRF_front',a,arm(src,True,ghost='RF',angle=np.deg2rad(a)),6e6*(ng+2))
  # unfolded back-face internal reflection followed by transmission through active face
  b=src.copy()
  plate(b,C,N,6)
  b.set_pos_dir(b.pos-6*N,b.dir)
  b=arm(b,True)
  log('BSback',0,b)
  log('CompBS',0,arm(src,True,ghost='CBS'))
  for a in range(6):
   b=retro(sig,m,np.deg2rad(a))
   for ref in [0,1]:log(['PD_A','PD_B'][ref],a,arm(b,ref))
pd.DataFrame(rows,columns='nm M path angle R signal capture relative gamma modulation'.split()).to_csv(O/'ghost.csv',index=False)
