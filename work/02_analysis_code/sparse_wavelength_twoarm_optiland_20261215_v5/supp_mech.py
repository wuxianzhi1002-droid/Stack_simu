from supp_guard import verify
verify()
from illum import *
import trace,fold
from fold import *
from geometry_solids import OAP,Cylinder,Box,Capsule,clearance
from itertools import combinations
inc='EQ99X OAP1 FS OAP2 AS M_illum OAP3'.split()
ih=read(O/'illum_hits.json')
allcases=[]
def audit(m,cube):
 s=fold if cube else trace
 p,q,h,a,c,l=s.layout(cube,m)
 J=s.J
 end=-Y if cube else -Z
 shift=-Z*(101.6+28.4*(1-1/idx(400.)))-pivot if cube else np.zeros(3)
 centers={k:gg['p_'+k.lower()]+shift for k in inc}
 centers.update(BS=C,RF=-1.5*Z,CompRF=C-(34 if cube else 45.5)*X,Ref=C-53*X,OAP4=p,OAP5=q,Mask=h)
 if not cube:centers['CompBS']=C-19*X-1.5*N
 if m==1:centers['PD']=h-.3*Y
 else:centers.update(R1=a,R2=c,PD=l)
 faces={};mounts={};glass={};beams={}
 for k,o in centers.items():
  ax={'BS':N,'Ref':-X,'CompBS':-N,'CompRF':-X,'OAP1':gg['d_in1'],'OAP2':gg['d_in2'],'AS':gg['d_out2'],'FS':gg['d_out1'],'M_illum':gg['n_m_illum'],'Mask':-Y,'PD':-Y if m==1 else end}.get(k,Z)
  if k=='BS' and cube:
   glass[k]=Box(o,np.eye(3),np.full(3,12.7))
   mounts[k]=Box(o,np.eye(3),np.full(3,20.))
   continue
  big=k=='OAP2'
  if k in ['Mask','PD','R1','R2']:r=9
  else:r=25.4 if big else 12.7
  specs={'OAP1':(gg['d_in1'],gg['d_out1'],25.4,0),'OAP2':(gg['d_in2'],gg['d_out2'],406.4,1),'OAP3':(gg['d_in3'],gg['d_out3'],101.6,0),'OAP4':(X,U,152.4,0),'OAP5':(U,-Y,152.4,1),'R1':(-Y,J,25.4,0),'R2':(J,end,m*25.4,1)}
  if k in specs:
   incoming,outgoing,f,mode=specs[k]
   gd=op.oap45_geometry(o,incoming,outgoing,f,['focus_to_collimated','collimated_to_focus'][mode])
   ax=(incoming-outgoing)/np.linalg.norm(incoming-outgoing)
   args=(o,gd['B'],gd['f_p'],gd['x_patch'],r,ax)
   glass[k]=OAP(*args,12 if big else 8)
   faces[k]=OAP(*args)
   mounts[k]=Cylinder(o,ax,38 if big else 22,29 if big else 24,-1)
   continue
  if k=='EQ99X':
   glass[k]=Cylinder(o,-gg['d_in1'],2,3)
   mounts[k]=Cylinder(o,-gg['d_in1'],18,60)
   continue
  if k in ['FS','AS','Mask']:
   glass[k]=Cylinder(o,ax,5,2)
   mounts[k]=Cylinder(o,ax,15,5,-5)
   continue
  if k=='M_illum':
   glass[k]=Cylinder(o,-ax,12.7,6)
   mounts[k]=Cylinder(o,-ax,22,24,-1)
   continue
  if k=='BS':o=o+1.5*N
  if k=='RF':r=15
  glass[k]=Cylinder(o,ax,r,1.5,-1.5)
  if k=='RF':continue
  mounts[k]=Cylinder(o,ax,22,12.5,-12.5)
  if k=='Ref':
   mounts[k]=Cylinder(o,ax,22,25.01,-.01)
   glass[k]=Cylinder(o,ax,12.7,6.01,-.01)
  if k=='PD':
   frame=Rotation.from_euler('x',3 if m==1 else 0,degrees=True).as_matrix()
   mounts[k]=Box(o+frame@ax*(7.5 if m==1 else 12.5),frame,np.array([10,7.5,10] if m==1 else ([18,12.5,18] if cube else [18,18,12.5])))
   mounts['leads']=Box(o+ax*(30 if m==1 else (41 if cube else 40)),np.eye(3),np.array([10,15,10] if m==1 else ([18,15,18] if cube else [18,18,15])))
 mounts['PZT']=Box(C-(94 if cube else 93)*X,np.eye(3),np.array([15.01,20,20]))
 mounts['cable']=Box(C-(126 if cube else 124)*X,np.eye(3),np.array([15,15,15]))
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
 extra=check((i,j,u,v) for i,u in glass.items() for j,v in mounts.items() if i!=j)
 extra+=check((i,j,glass[i],glass[j]) for i,j in combinations(glass,2))
 checks[1]=sorted(checks[1]+extra,key=lambda x:x[0])
 if m!=1:
  cans=[Cylinder(l+m*(fold if cube else trace).G@v,end,2.7,6) for v in Q]
  cancheck=check((str(i),str(j),cans[i],cans[j]) for i,j in combinations(range(5),2))
 else:cancheck=[]
 z=lambda s:{k:v.support(Z)[2] for k,v in s.items()}
 shapes={}
 for k,v in solid.items():
  shapes[k]=[v.support(np.cos(t)*u+np.sin(t)*vv) for u,vv in [(X,Y),(X,Z)] for t in np.arange(72)*np.pi/36]
 return dict(cancheck=cancheck,M=m,cube=cube,centers=centers,paths=paths,radii=radii,zglass=z({**glass,**faces}),zmount=z(mounts),checks=checks,shapes=shapes)

for cube in [0,1]:
 for m in [1,16,24]:
  a=audit(m,cube)
  print(cube,m,[v[0] for v in a['checks']])
  allcases.append(a)
dump('supp_mechanical.json',allcases)
