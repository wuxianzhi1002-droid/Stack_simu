from illum import *
from fold import *
geo=read(O/'candidate.json')
rows=[]; end=[]
rawplate=op.trace_flat_plate
rawmirror=op.trace_flat_mirror
rawoap=op.trace_oap45
def record(k,hits):
 if not len(hits):return
 mx=np.linalg.norm(hits-rec['centers'][k],axis=1).max()
 rows.append([w,cube,m,ref,k,len(hits),mx,rec['radii'][k],max(0,mx-rec['radii'][k])])
def glass(b,p,*args,**kw):
 r=rawplate(b,p,*args,**kw)
 for key in ['front_hits','rear_hits']:
  v=r[key]
  if p[2]>-22:
   if ref:record('CompRF',(v-C)@H+C)
   else:record('RF',v)
  elif ref and not cube and p[2]>-40:record('CompBS',(v-C)@H+C)
  else:record('BS',v)
 return r
def mirror(b,*a,**kw):
 r=rawmirror(b,*a,**kw)
 v=b.pos[b.alive]
 if ref:record('Ref',(v-C)@H+C)
 else:record('RF',v)
 return r
def oap(b,p,*a,**kw):
 r=rawoap(b,p,*a,**kw)
 k=min(['OAP4','OAP5','R1','R2'],key=lambda k:np.linalg.norm(p-rec['centers'][k]))
 record(k,b.pos[b.alive])
 return r
from fold import *
def summarize(w,na,n,cube,point):
 op.trace_flat_plate=rawplate
 src,x=launch(w,na,n,cube,point)
 op.trace_flat_plate=glass
 op.trace_flat_mirror=mirror
 op.trace_oap45=oap
 bs=[]
 for r in [0,1]:
  globals()['ref']=r
  bs.append(arm(src,r,cube))
 for b in bs:relay(b,1,cube)
 a,c=[screen(b,1,cube) for b in bs]
 diff=(bs[1].opd-bs[0].opd)*1e6
 def group(v):return v.reshape(5,n,*v.shape[1:])
 norm=lambda t:np.linalg.norm(t,axis=-1)
 def rms(t):return np.sqrt((group(norm(t))**2).mean(1))*1000
 mean=lambda t:group(t).mean(1)
 rows=[]
 for m in [0,16,24]:
  globals()['m']=m
  globals()['rec']=geo[int(m==24)]
  (u,i),(v,j)=[detect(b,m,cube) for b in bs] if m else [(a,bs[0].alive),(c,bs[1].alive)]
  for x0,ok0 in [(u,i),(v,j)]:
   record('PD' if m else 'Mask',(x0[ok0]@(G if m else E).T)*(m or 1)+layout(True,m)[5 if m else 2])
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
 cube=1
 m=24
 rec=geo[1]
 out=[]
 for n in [20000]:
  for na in [.015,.0125]:
   for w in (W if n==20000 else [250,400,600]):
    for pt in [0]:
     out.extend(summarize(w,na,n,cube,pt))
    print(n,na,w,flush=True)
 table=pd.DataFrame(out,columns='nm NA n cube point M roi Ax Ay Bx By rmsA_um rmsB_um reg_um OPD_nm WFE_nm joint midpoint J0 J1 J2 J3 J4 P0 P1 P2 P3 P4 alive'.split())
 dst=O/'candidate.csv'
 if dst.exists():np.testing.assert_allclose(pd.read_csv(dst).values,table.values,atol=1e-11)
 table.to_csv(dst,index=False)

pd.DataFrame(rows,columns='nm cube M ref node rays radius bound excess'.split()).to_csv(O/'candidate_hits.csv',index=False)
