from supp_guard import verify
verify()
from fold import *
sobol=qmc.Sobol
def sample(k,seed):
 return sobol(k,seed=1215+int(sys.argv[1]))
qmc.Sobol=sample
def summarize(w,na,n,cube,point):
 src,x=launch(w,na,n,cube,point)
 bs=[arm(src,r,cube) for r in [0,1]]
 for b in bs:relay(b,1,cube)
 a,c=[screen(b,1,cube) for b in bs]
 diff=(bs[1].opd-bs[0].opd)*1e6
 def group(v):return v.reshape(5,n,*v.shape[1:])
 norm=lambda t:np.linalg.norm(t,axis=-1)
 def rms(t):return np.sqrt((group(norm(t))**2).mean(1))*1000
 mean=lambda t:group(t).mean(1)
 rows=[]
 for m in [0,1,16,24]:
  (u,i),(v,j)=[detect(b,m,cube) for b in bs] if m else [(a,bs[0].alive),(c,bs[1].alive)]
  r={0:.1,1:.1,16:1.75/16,24:2.5/24}[m]
  h=lambda y:norm(y[:,None]-Q)<.1
  k=lambda y:norm(y[:,None]-Q)<r
  joint=(k(u)&k(v)&(i&j)[:,None]&h(a)&h(c))
  mid=k((u+v)/2)&(i&j)[:,None]&h((a+c)/2)
  au,av=mean(u),mean(v)
  ru,rv=rms(u-np.repeat(au,n,0)),rms(v-np.repeat(av,n,0))
  reg=norm(mean(u-v))*1000
  md,sd=mean(diff),group(diff).std(1)
  jj,mm,alive=mean(joint),mean(mid),mean(i&j)
  for z in range(5):
   rows.append([w,na,n,int(cube),int(point),m,z,*au[z],*av[z],ru[z],rv[z],reg[z],md[z],sd[z],jj[z,z],mm[z,z],*jj[z],*mm[z],alive[z]])
 return rows
if __name__=='__main__':
 cube=True
 out=[]
 for n in [int(sys.argv[1])]:
  for na in [.015,.0125]:
   for w in W:
    for pt in [1]:
     out.extend(summarize(w,na,n,cube,pt))
    print(n,na,w,flush=True)
 table=pd.DataFrame(out,columns='nm NA n cube point M roi Ax Ay Bx By rmsA_um rmsB_um reg_um OPD_nm WFE_nm joint midpoint J0 J1 J2 J3 J4 P0 P1 P2 P3 P4 alive'.split())
 dst=O/f'cube_points_{n}.csv'
 if dst.exists():np.testing.assert_allclose(pd.read_csv(dst).values,table.values,atol=1e-11)
 table.to_csv(dst,index=False)
