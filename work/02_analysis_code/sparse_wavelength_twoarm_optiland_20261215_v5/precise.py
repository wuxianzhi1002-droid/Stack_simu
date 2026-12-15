from illum import *
from geometry_solids import OAP,Cylinder,Box,Capsule,clearance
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
 faces={};mounts={};glass={};beams={}
 for k,o in centers.items():
  ax={'BS':N,'Ref':-X,'CompBS':-N,'CompRF':-X,'OAP1':gg['d_in1'],'OAP2':gg['d_in2'],'AS':gg['d_out2'],'FS':gg['d_out1'],'M_illum':gg['n_m_illum'],'Mask':-Y,'PD':-Y if m==1 else -Z}.get(k,Z)
  if k=='BS' and cube:
   glass[k]=Box(o,np.eye(3),np.full(3,12.7))
   mounts[k]=Box(o,np.eye(3),np.full(3,20.))
   continue
  big=k=='OAP2'
  if k in ['Mask','PD','R1','R2']:r=9
  else:r=25.4 if big else 12.7
  specs={'OAP1':(gg['d_in1'],gg['d_out1'],25.4,0),'OAP2':(gg['d_in2'],gg['d_out2'],406.4,1),'OAP3':(gg['d_in3'],gg['d_out3'],101.6,0),'OAP4':(X,U,152.4,0),'OAP5':(U,-Y,152.4,1),'R1':(-Y,J,25.4,0),'R2':(J,-Z,m*25.4,1)}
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
   mounts[k]=Box(o+frame@ax*(7.5 if m==1 else 12.5),frame,np.array([10,7.5,10] if m==1 else [18,18,12.5]))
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
 return dict(M=m,cube=cube,centers=centers,paths=paths,radii=radii,zglass=z({**glass,**faces}),zmount=z(mounts),checks=checks,shapes=shapes)
for cube in [0,1]:
 for m in [1,16,24]:
  rec=audit(m,cube)
  print(m,cube,[[len([v for v in a if v[0]<=0]),a[0]] for a in rec['checks']])
  allcases.append(rec)
dump('exact.json',allcases)
azimuth=[]
for theta in [-90,0,45,60,75,90,105,120,135,180]:
 rot=Rotation.from_euler('z',theta,degrees=True).as_matrix()
 gg={k:((v-pivot)@rot.T+pivot if k.startswith('p_') else rot@v) if k.startswith(('d_','n_','p_')) and k!='p_cav' else v for k,v in g.items()}
 rec=audit(1,0)
 for i,pairs in enumerate(rec['checks']):
  azimuth.append([theta,i,sum(t[0]<=0 for t in pairs),min(t[0] for t in pairs if t[0]>0)])
pd.DataFrame(azimuth,columns='deg class_id failed smallest_positive'.split()).to_csv(O/'azimuth.csv',index=False)
