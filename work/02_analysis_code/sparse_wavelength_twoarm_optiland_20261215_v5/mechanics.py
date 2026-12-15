from illum import *
from geometry_solids import Cylinder,Box,Capsule,clearance
from itertools import combinations
inc='EQ99X OAP1 FS OAP2 AS M_illum OAP3'.split()
ih=read(O/'illum_hits.json')
allcases=[]
def audit(m,cube):
 p,q,h,a,c,l=layout(cube,m)
 centers={k:gg['p_'+k.lower()] for k in inc}
 centers.update(BS=C,RF=-1.5*Z,CompRF=C-45.5*X,Ref=C-53*X,OAP4=p,OAP5=q,Mask=h)
 if not cube:centers['CompBS']=C-19*X-1.5*N
 if m==1:centers['PD']=h-.3*Y
 else:centers.update(R1=a,R2=c,PD=l)
 mounts={};glass={};beams={}
 for k,o in centers.items():
  ax={'BS':N,'Ref':-X,'CompBS':-N,'CompRF':-X,'OAP1':gg['d_in1'],'OAP2':gg['d_in2'],'AS':gg['d_out2'],'FS':gg['d_out1'],'M_illum':gg['n_m_illum'],'Mask':-Y,'PD':-Y if m==1 else -Z}.get(k,Z)
  if k=='BS' and cube:
   glass[k]=Box(o,np.eye(3),np.full(3,12.7))
   mounts[k]=Box(o,np.eye(3),np.full(3,20.))
   continue
  big=k=='OAP2'
  if k in ['Mask','PD','R1','R2']:r=9
  else:r=25.4 if big else 12.7
  if k in ['OAP1','OAP2','OAP3','OAP4','OAP5','R1','R2']:
   # enclosing sphere surrogate for unknown blank orientation
   r=31 if big else 16 if k.startswith('OAP') else 10
   glass[k]=Capsule(o,o,r,r)
   mounts[k]=Capsule(o,o,r+7,r+7)
   continue
  glass[k]=Cylinder(o,ax,r,1.5,-1.5)
  if k=='RF':continue
  mounts[k]=Cylinder(o,ax,22,12.5,-12.5)
  if k=='Ref':mounts[k]=Cylinder(o,ax,22,25.01,-.01)
  if k=='PD':
   mounts[k]=Box(o+ax*(7.5 if m==1 else 12.5),np.eye(3),np.array([10,7.5,10] if m==1 else [18,18,12.5]))
   mounts['leads']=Box(o+ax*(30 if m==1 else 40),np.eye(3),np.array([10,15,10] if m==1 else [18,18,15]))
 mounts['PZT']=Box(C-93*X,np.eye(3),np.array([15.01,20,20]))
 mounts['cable']=Box(C-124*X,np.eye(3),np.array([15,15,15]))
 paths=[inc+['BS','RF'],['BS']+([] if cube else ['CompBS'])+['CompRF','Ref'],['BS','OAP4','OAP5','Mask']+([] if m==1 else ['R1','R2'])+['PD']]
 radii={k:max(ih.get(k,0)+.1,{'BS':15 if cube else 7,'OAP4':6,'OAP5':6,'CompBS':6,'R2':5,'PD':10 if m!=1 else .6}.get(k,2)) for k in centers}
 for path in paths:
  for i,j in zip(path,path[1:]):beams[(i,j)]=Capsule(centers[i],centers[j],radii[i],radii[j])
 def check(it):
  records=[]
  for i,j,u,v in it:
   try:lo,hi=clearance(u,v)
   except ArithmeticError:lo,hi=-1,-1
   records.append([lo,hi,i,j])
  return sorted(records,key=lambda a:a[0])
 solid={**mounts,'RF':glass['RF']}
 checks=[check((i,j,beams[i],beams[j]) for i,j in combinations(beams,2) if set(i).isdisjoint(j)),check((i,j,solid[i],solid[j]) for i,j in combinations(solid,2))]
 for s in [glass,mounts]:checks.append(check((i,j,u,v) for i,u in s.items() for j,v in beams.items() if i not in j))
 z=lambda s:{k:v.support(Z)[2] for k,v in s.items()}
 shapes={}
 for k,v in solid.items():
  shapes[k]=[v.support(np.cos(t)*u+np.sin(t)*vv) for u,vv in [(X,Y),(X,Z)] for t in np.arange(72)*np.pi/36]
 return dict(M=m,cube=cube,centers=centers,paths=paths,radii=radii,zglass=z(glass),zmount=z(mounts),checks=checks,shapes=shapes)
for cube in [0,1]:
 for m in [1,16,24]:
  rec=audit(m,cube)
  print(m,cube,[[len([v for v in a if v[0]<=0]),a[0]] for a in rec['checks']])
  allcases.append(rec)
dump('clearance.json',allcases)
