from trace import *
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
  for z in range(5):
   rows.append([w,na,n,int(cube),int(point),m,z,*mean(u)[z],*mean(v)[z],rms(u-np.repeat(mean(u),n,0))[z],rms(v-np.repeat(mean(v),n,0))[z],norm(mean(u-v))[z]*1000,mean(diff)[z],group(diff).std(1)[z],mean(joint)[z,z],mean(mid)[z,z],*mean(joint)[z],*mean(mid)[z],mean(i&j)[z]])
 return rows
if __name__=='__main__':
 cube=int(sys.argv[1])
 out=[]
 for n in [20000,60000]:
  for na in [.015,.0125]:
   for w in (W if n==20000 else [250,400,600]):
    for pt in [0,1]:
     out.extend(summarize(w,na,n,cube,pt))
    print(n,na,w,flush=True)
    pd.DataFrame(out,columns='nm NA n cube point M roi Ax Ay Bx By rmsA_um rmsB_um reg_um OPD_nm WFE_nm joint midpoint J0 J1 J2 J3 J4 P0 P1 P2 P3 P4 alive'.split()).to_csv(O/f'nominal{cube}.csv',index=False)
