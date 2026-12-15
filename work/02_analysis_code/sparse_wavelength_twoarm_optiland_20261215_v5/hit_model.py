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
