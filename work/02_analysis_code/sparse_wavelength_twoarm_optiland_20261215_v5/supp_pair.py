from supp_optics import *
rows=[]
for cube in [0,1]:
 s=cube_sys if cube else plate_sys
 for w in W:
  for na in [.0125,.015]:
   src,x=s.launch(w,na,256,cube,True)
   for r in [0,1]:
    c=Beam(src.copy(),cube)
    c.port(r);c.terminal(r);c.combine(r)
    b=s.arm(src,r,cube)
    assert np.all(c.b.alive&b.alive)
    rows.append([cube,w,na,r,norm(c.b.pos-b.pos).max(),norm(c.b.dir-b.dir).max(),abs(c.b.opd-b.opd).max()])
   a=Beam(src.copy(),cube)
   a.port(0);a.terminal(0);a.combine(0)
   a.train(1);a.mask()
   c.train(1);c.mask()
   for beam in [a,c]:
    xy=beam.detector(1)
    rr=norm(beam.b.pos-s.layout(cube)[2]+.3*Y)
    assert max(rr)<.6
df=pd.DataFrame(rows,columns='cube nm NA arm position_mm direction path_mm'.split())
df.to_csv(O/'supp_pair.csv',index=False)
print(df.max())
