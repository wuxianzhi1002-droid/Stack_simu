from illum import *
geo=read(O/'clearance.json')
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
  if p[2]>-15:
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
def capture(b,*args,**kwargs):
 global source
 source=b.copy()
 return rawplate(b,*args,**kwargs)
ko.launch_eq99x_rays=launchrot
def tap(b,p,*args,**kw):
 global source
 if np.array_equal(p,C):source=b.copy()
 return rawplate(b,p,*args,**kw)
ko.trace_flat_plate=tap
for w in W:
 ko.trace_kohler_case(gg,spec,{w:idx(w)},w,.015,100000)
 for cube in [0,1]:
  op.trace_flat_plate=rawplate
  src,x=launch(w,.015,4096,cube)
  op.trace_flat_plate=glass
  op.trace_flat_mirror=mirror
  op.trace_oap45=oap
  for ref in [0,1]:
   m=24
   rec=geo[3*cube+2]
   for real in ([0,1] if not cube else [0]):
    b=arm(source if real else src,ref,cube)
    relay(b,1,cube)
    u=screen(b,1,cube)
    record('Mask',b.pos[b.alive])
    b.alive&=(np.linalg.norm(u[:,None]-Q,axis=2)<=.1).any(1)
    for m in [16,24,1]:
     rec=geo[3*cube+[1,16,24].index(m)]
     h=b.copy()
     if m!=1:relay(h,m,cube)
     v=screen(h,m,cube,.3)
     record('PD',h.pos[h.alive])
     if real:
      for i,t in enumerate(Q):
       ok=h.alive&(np.linalg.norm(v-t,axis=1)<{1:.1,16:1.75/16,24:2.5/24}[m])
       end.append([w,ref,m,i,ok.sum(),h.weight[ok].sum()*1e6])
    rec=geo[3*cube+2]
pd.DataFrame(rows,columns='nm cube M ref node rays radius bound excess'.split()).to_csv(O/'coverage.csv',index=False)
pd.DataFrame(end,columns='nm ref M roi rays lossless_uW'.split()).to_csv(O/'end_to_end.csv',index=False)
