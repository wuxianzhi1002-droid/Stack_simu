from trace import *
rows=[]; chief=[]; mc=[]
poses=read(O/'poses.json')
for w in [289,400,597]:
 s,x=launch(w,.015,2048,True)
 for tag in ['signal','cube_exit','RF','CompRF']:
  if tag=='cube_exit':
   b=s.copy()
   plate(b,C-12.7*Z,Z,50.8)
   b.set_pos_dir(b.pos-25.4*Z,-b.dir@np.diag([-1.,-1.,1.]))
   flip(b)
  else:b=arm(s,tag=='CompRF',True,ghost='RF' if tag!='signal' else '')
  relay(b,1,True)
  h=screen(b,1,True)
  for m in [1,16,24]:
   v,ok=detect(b,m,True)
   j=matrix(v,ok&(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1),{1:.1,16:1.75/16,24:2.5/24}[m])
   if tag=='signal':baseline=locals().get('baseline',{});baseline[m]=j.sum()
   for ar in [.005,((idx(w)-1)/(idx(w)+1))**2]:
    rows.append([w,tag,m,j.sum()/5,ar,j.sum()/baseline[m]*(1 if tag=='signal' else ar)])
 for cube in [0,1]:
  s,x=launch(w,0,1,cube,True)
  c=arm(s,False,cube)
  if cube:
   src,xy=launch(w,.015,512,True)
   b0=arm(src,False,True)
  for key,e in poses.items():
   e=np.array(e)
   for main in ([0,1] if cube and key.startswith('MC') else [0]):
    b=(b0 if main else c).copy()
    if main:e=e*np.array([.1,.1,.1,.05,.05,.05])
    relay(b,1,cube,e)
    h=screen(b,1,cube)
    for m in [1,16,24]:
     v,ok=detect(b,m,cube,e)
     if main:
      j=matrix(v,ok&(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1),{1:.1,16:1.75/16,24:2.5/24}[m])
      mc.append([w,m,key,np.diag(j).min(),(j-np.diag(np.diag(j))).max()])
     else:
      for i,r in enumerate(v-Q):chief.append([w,cube,m,key,i,*r,ok[i]])
pd.DataFrame(rows,columns='nm path M capture R relative'.split()).to_csv(O/'cube_ghost.csv',index=False)
pd.DataFrame(chief,columns='nm cube M case roi dx_mm dy_mm alive'.split()).to_csv(O/'chief.csv',index=False)
pd.DataFrame(mc,columns='nm M case joint xt'.split()).to_csv(O/'cube_fine.csv',index=False)
