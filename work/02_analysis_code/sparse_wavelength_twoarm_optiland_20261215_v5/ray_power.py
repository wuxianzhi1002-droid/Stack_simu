from supp_optics import *
cube=int(sys.argv[1])
data=np.load(B/(F[:-1]+'3')/'spectral_transfer_v3.npz')
wave=data['wavelength_nm']
old=data['port_arm_dc_uW_per_nm']
bundle=cb.load_frozen_bundle()
sample=cb.ComplexCavityModel8P(W,bundle['geometry']).evaluate_dc(bundle['theta_opt'])
shift=(-Z*(101.6+28.4*(1-1/idx(400.)))-pivot)*cube
cases=read(O/'refocused.json') if cube else read(O/'exact.json')[:3]
power=[];events=[];rotation=[];bounds=[]
def loghits(c,m,r,w,na):
 rec=cases[-1 if m==24 else 0] if cube else cases[[1,16,24].index(m)]
 for node,x in c.hits:
  if not len(x):continue
  if m==1 and cube and node=='PD':continue
  mx=norm(x-rec['centers'][node]).max()
  bound=rec['radii'][node]
  bounds.append([cube,w,na,m,r,node,len(x),mx,bound,max(mx-bound,0)])
 c.hits=[]
def light(turn,na):
 base=original(g,spec0,100000,400.,na_launch=.095,seed=20261204)
 if turn:base.set_pos_dir(move(base.pos)+shift,base.dir@rot.T)
 else:base.set_pos_dir(base.pos+shift,base.dir)
 k={k:v+shift if k.startswith('p_') and k!='p_cav' else v for k,v in (gg if turn else g).items()}
 c=Beam(base,cube)
 c.hit('EQ99X')
 for i in [1,2,3]:
  z=str(i)
  c.parabola('OAP'+z,(k['p_oap'+z],k['d_in'+z],k['d_out'+z],[25.4,406.4,101.6][i-1],[11.43,22.86,11.43][i-1],['focus_to_collimated','collimated_to_focus','focus_to_collimated'][i-1]))
  if i<=2:
   key='FS' if i==1 else 'AS'
   op.trace_plane_aperture(c.b,k['p_'+key.lower()],k['d_out'+z],2 if i==1 else na*101.6)
   c.hit(key)
  if i==2:c.mirror_at('M_illum','M_illum',k['p_m_illum'],k['n_m_illum'],radius=11.43)
 if turn:loghits(c,24,-1,400,na)
 c.prune()
 return c,base.alive
def chrom(source,w):
 c=source.copy()
 c.w=w;c.n=idx(w);c.b.wavelength_um=w/1000
 c.mirror=ko.duv_al_reflectance(w)
 c.factor[:]=c.mirror**4
 c.events=[(name,kind,count,*([c.mirror**(i+1)]*3),0.) for i,(name,kind,count,*_) in enumerate(c.events)]
 return c
def sampleplane(c):
 c.port(False)
 c.plane('RF_in','RF',-3*Z,Z,1,c.n)
 c.plane('RF_out','RF',np.zeros(3),Z,c.n,1)
 return c.b
def pair(a,b,na,w):
 assert np.all(a.alive==b.alive)
 q=a.alive
 target=move(a.pos-shift)+shift
 # Z-axis pivot at refractively compensated center for comparing sample rays
 target=a.pos@rot.T
 dr=norm(b.pos[q]-target[q])
 dk=norm(b.dir[q]-a.dir[q]@rot.T)
 stats=[]
 for v in [target,b.pos]:
  rad=np.linalg.norm(v[:,None,:2]-Q,axis=2)
  counts=((rad<=.1)&q[:,None]).sum(0)
  stats.extend([np.quantile(norm(v[q]-v[q].mean(0)),.95)*2,counts.min()/counts.max(),*counts])
 rotation.append([cube,w,na,q.sum(),dr.max()*1e3,np.sqrt(np.mean(dr**2))*1e3,dk.max(),*stats])
def track(c,r):
 c.port(r);c.terminal(r)
 xy=c.hits[-3][1]
 assert len(xy)==len(c.b.alive)
 if r:xy=(xy-C)@H+C
 assert abs(xy[:,2]).max()<1e-9
 ids=np.linalg.norm(xy[:,None,:2]-Q,axis=2)<.1
 c.combine(r)
 c.train(1)
 h=c.mask()
 return c,ids,(np.linalg.norm(h[:,None]-Q,axis=2)<.1)
def run():
 for na in [.0125,.015]:
  ini,m0=light(False,na)
  turn,m1=light(True,na)
  assert np.array_equal(m0,m1)
  assert np.max(abs(ini.b.weight-turn.b.weight))==0
  for iw,w in enumerate(W):
   print(na,w,flush=True)
   pair(sampleplane(chrom(ini,w)),sampleplane(chrom(turn,w)),na,w)
   src=chrom(turn,w)
   naid=np.argmin(abs(data['na_sample']-na))
   scale=np.interp(w,spec0['wavelength_nm'],spec0['radiance_w_mm2_sr_nm'])/spec0['L_inband_w_mm2_sr']*.05*np.sqrt(np.pi/(4*np.log(2)))
   inp=src.b.weight*scale*1e12
   arms=[track(src.copy(),r) for r in [0,1]]
   for r,(c,ids,h) in enumerate(arms):loghits(c,24,r,w,na)
   assert np.array_equal(arms[0][1],arms[1][1])
   for m in [1,16,24]:
    store=[]
    for r,(c,ids,h) in enumerate(arms):
     v=c.copy()
     u=v.detector(m)
     loghits(v,m,r,w,na)
     hits=(np.linalg.norm(u[:,None]-Q,axis=2)<{1:.1,16:1.75/16,24:2.5/24}[m])&v.b.alive[:,None]
     selfhit=hits&ids&h
     ef=np.sum(v.field**2,axis=(1,2))/2
     for j,t in enumerate(v.events):events.append([cube,w,na,m,r,j,*t[:-1]])
     assert v.maxerr<1e-9
     store.append((v,selfhit,ef,ids,hits))
    a,b=store
    gram=(a[0].field*b[0].field).sum((1,2))/2
    assert np.max(abs(gram[a[0].b.alive & b[0].b.alive]))<1+1e-9
    for i in range(5):
     for si,tag in enumerate(modes[:2]):
      pa,pb=[(inp*ef)[hit[:,i]].sum()*c.factor[si] for c,hit,ef,ids,hits in store]
      joint=a[1][:,i]&b[1][:,i]
      total_a,total_b=[(inp*ef)[hits[:,i]].sum()*c.factor[si] for c,hit,ef,ids,hits in store]
      amp=abs(np.mean(gram[joint])) if joint.any() else 0.
      past=np.interp(w,wave,old[naid,i,si,0].sum(0))*1e6*.05*np.sqrt(np.pi/(4*np.log(2)))
      sa=pa*sample[i,iw]
      power.append([cube,w,na,m,i,tag,a[3][:,i].sum(),joint.sum(),inp[a[3][:,i]].sum(),pa,pb,sa,total_a,total_b,past,(pa+pb)/past,(sa+pb)/past,amp,max(a[0].maxerr,b[0].maxerr)])
 for rows,keys,name in [(power,'cube nm NA M roi coat launched joint incident_pW A_unit_pW B_pW A_sample_pW A_all_unit_pW B_all_pW v3_pW ratio_unit ratio_sample overlap orth_error','flux'),(events,'cube nm NA M arm seq interface type alive metal diel ar005','interfaces'),(bounds,'cube nm NA M arm node hits radius bound excess','bounds'),(rotation,'cube nm NA paired max_um rms_um dir_error D95_before uniform_before n0 n1 n2 n3 n4 D95_after uniform_after t0 t1 t2 t3 t4','rotation')]:
  pd.DataFrame(rows,columns=keys.split()).to_csv(O/f'final_{name}_{cube}.csv',index=False)
if __name__=='__main__':run()
