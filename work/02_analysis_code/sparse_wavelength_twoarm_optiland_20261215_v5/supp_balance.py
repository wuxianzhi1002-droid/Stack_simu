from supp_guard import verify
verify()
from base import *
records=[];temporal=[]
for cube in [0,1]:
 f=pd.read_csv(O/f'final_flux_{cube}.csv')
 e=pd.read_csv(O/f'final_interfaces_{cube}.csv')
 for (w,na,m,arm),events in e.groupby(['nm','NA','M','arm']):
  for name,split,ar in [('Metal',.38,.99),('Diel',.47,.995)]:
   mirror=ko.duv_al_reflectance(w)
   p=1
   mx=0.
   for r in events.sort_values('seq').itertuples():
    p*={'M':mirror,'AR':ar,'T':split,'R':split,'sample':1.,'win':ar}[r.type]
    mx=max(mx,abs(p-getattr(r,name.lower())))
   a=f[(f.nm==w)&(f.NA==na)&(f.M==m)&(f.coat==name)]
   power=a.incident_pW*p*a.joint/a.launched
   ref=a.B_pW if arm else a.A_unit_pW
   err=np.max(abs(power/ref-1))
   assert err<1e-9 and mx<1e-12
   records.append([cube,w,na,m,arm,name,len(events),p,mx,err])
 g=pd.read_csv(O/f'supp_ghost_{cube}.csv')
 for r in g[(g.path=='front')&(g.angle==0)].itertuples():
  w=r.nm
  ng=idx(w)-w*(idx(w+.01)-idx(w-.01))/.02
  gap=0 if r.first==0 else 17.5 if cube else 6
  opd=2e6*(3*ng+gap)
  gamma=np.exp(-(np.pi*.05*opd/w**2)**2/(4*np.log(2)))
  temporal.append([cube,w,r.M,r.first,r.mode,r.relative,opd,gamma,2*np.sqrt(r.relative)*gamma])
p=pd.DataFrame(records,columns='cube nm NA M arm mode events transmission max_step_error max_relative_power_error'.split())
p.to_csv(O/'supp_balance.csv',index=False)
q=pd.DataFrame(temporal,columns='cube nm M first mode power_ratio group_nm coherence modulation'.split())
q.to_csv(O/'supp_temporal.csv',index=False)
print(p.max_relative_power_error.max(),p.max_step_error.max(),q.groupby(['cube','first','mode']).modulation.max())
for r in read(O/'supp_mechanical.json'):
 print(r['cube'],r['M'],max(v for k,v in r['zglass'].items() if k!='RF'),max(r['zmount'].values()),max(z[1]-z[0] for a in r['checks'] for z in a))
