import geometry_model as ca
from geometry_model import *
shift=-Z*(101.6+28.4*(1-1/idx(400.)))-pivot
ca.gg={k:v+shift if k.startswith('p_') and k!='p_cav' else v for k,v in gg.items()}
cases=[ca.audit(m,1) for m in [16,24]]
dump('refocused.json',cases)
from hit_model import glass,mirror,oap,record
import hit_model as fc
fc.geo=cases
fc.cube=1
fc.rec=cases[1]
def observe(name,v):
 if name in inc:record(name,v)
def tap(b,p,*args,**kw):
 global src
 if np.array_equal(p,C):
  src=b.copy()
  return fc.rawplate(b,C-12.7*Z,Z,25.4,idx(b.wavelength_um*1000),12.7)
 return fc.rawplate(b,p,*args,**kw)
def shifted(*a,**kw):
 b=launchrot(*a,**kw)
 b.set_pos_dir(b.pos+shift,b.dir)
 return b
ko.trace_flat_plate=tap
ko.launch_eq99x_rays=shifted
op.trace_flat_plate=glass
op.trace_flat_mirror=mirror
op.trace_oap45=oap
out=[]
for w in W:
 fc.w=w
 for na in [.0125,.015]:
  fc.m=0
  fc.ref=0
  info=ko.trace_kohler_case(ca.gg,spec,{w:idx(w)},w,na,100000,observe=observe)
  for ref in [0,1]:
   fc.ref=ref
   b=arm(src,ref,True)
   relay(b,1,True)
   h=screen(b,1,True)
   record('Mask',b.pos[b.alive])
   b.alive&=(np.linalg.norm(h[:,None]-Q,axis=2)<.1).any(1)
   for m in [16,24]:
    fc.m=m
    fc.rec=cases[int(m==24)]
    c=b.copy()
    relay(c,m,True)
    v=screen(c,m,True)
    record('PD',c.pos[c.alive])
    for i,q in enumerate(Q):
     ok=c.alive&(np.linalg.norm(v-q,axis=1)<(1.75 if m==16 else 2.5)/m)
     out.append([w,na,m,ref,i,ok.sum(),c.weight[ok].sum()*1e6,info['roi_uniformity_min_over_max']])
pd.DataFrame(fc.rows,columns='nm cube M ref node rays radius bound excess'.split()).to_csv(O/'source_hits.csv',index=False)
pd.DataFrame(out,columns='nm NA M ref roi rays lossless_uW uniform'.split()).to_csv(O/'source_check.csv',index=False)
