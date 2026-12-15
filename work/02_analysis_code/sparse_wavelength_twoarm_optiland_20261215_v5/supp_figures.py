from supp_guard import verify
verify()
from base import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def csv(s):return pd.read_csv(O/(s+'.csv'))
def both(name):return pd.concat([csv(name+'_'+str(j)).assign(cube=j) for j in [0,1]])
a,b=[csv('cube_points_'+str(n)) for n in [20000,60000]]
flux=both('final_flux')
rot=both('final_rotation')
hits=both('final_bounds')
diff=csv('supp_diff')
ghost=both('supp_ghost')
returns=csv('supp_return')
mechanics=read(O/'supp_mechanical.json')
for frame in [a,b,flux,rot,hits,diff,ghost,returns]:
 assert np.isfinite(frame.select_dtypes('number')).all().all()
assert (a.n==20000).all() and (b.n==60000).all() and len(b)==len(a)==560
assert flux.shape[0]==1680 and flux.orth_error.max()<1e-9
assert (flux.joint<=flux.launched).all()
assert (hits.excess==0).all()
for m in mechanics:
 for c in m['checks']+[m['cancheck']]:
  assert all(x[0]>=0 and x[1]-x[0]<=2e-6 for x in c)
pd.DataFrame([[m['cube'],m['M'],i,j+1,*x] for m in mechanics for i,c in enumerate(m['checks']+[m['cancheck']]) for j,x in enumerate(c[:10])],columns='cube M category rank lower upper first second'.split()).to_csv(O/'supp_top10.csv',index=False)
print('convergence',abs(a.rmsA_um-b.rmsA_um).max(),np.max(np.hypot(a.Ax-b.Ax,a.Ay-b.Ay))*1000)
print(flux.query('nm==400 and NA==.0125 and roi==0')[['cube','M','coat','A_unit_pW','A_sample_pW','B_pW','ratio_unit','ratio_sample']].to_string(index=False))
print(flux.groupby('cube').agg({'overlap':'min','orth_error':'max','joint':'min'}))
print(returns.query('angle==0').groupby(['cube','path','M','mode']).relative.max().unstack())
print(hits.groupby('cube').hits.sum())
print('max grid change',diff.groupby(['nm','M','case','roi'])[['joint','xt']].agg(np.ptp).max())
colors=['#086978','#b54030','#514393']
plt.rcParams.update({'font.size':10,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2})
def page(title):
 f,axes=plt.subplots(2,2,figsize=(14,8),layout='constrained')
 f.suptitle(title,weight='bold',fontsize=17)
 return axes.flatten()
def finish(name):
 for ax in plt.gcf().axes:
  ax.legend(loc='upper left',bbox_to_anchor=(1,1),fontsize=9,frameon=False)
 plt.savefig(O/(name+'.png'),dpi=280)
 plt.close()
p,q,r,s=page('Opt250  /  Revised cube relay and physical interface checks')
for j,m in enumerate([1,16,24]):
 z=b.query('M==@m and NA==.015')
 p.plot(z.groupby('nm').rmsA_um.max(),'-o',label=str(m)+'x',color=colors[j])
p.set(title='Point RMS, worse field (object-side um)',xlabel='Wavelength (nm)')
for i,tag in enumerate(['Plate','Cube']):
 u=rot.query('cube==@i and NA==.015')
 q.semilogy(u.nm,u.max_um,'-o',color=colors[i],label=tag)
 for k,coat in enumerate(['Diel','Metal']):
  y=flux.query('M==24 and NA==.0125 and cube==@i and coat==@coat')
  r.plot(y.groupby('nm').ratio_sample.mean(),['-o','--s'][k],color=colors[i],label=tag+' '+coat)
 blk=hits[hits.cube==i].copy()
 blk['fill']=blk.radius/blk['bound']
 z=blk.groupby('node').fill.max().reindex(['BS','RF','CompRF','Ref','OAP4','OAP5','Mask','R1','R2','PD'])
 s.bar(np.arange(len(z))+(i-.5)*.36,z.values,width=.36,color=colors[i],label=tag)
 s.set_xticks(range(len(z)),z.index,rotation=25)
q.set(title='Paired source rotation error (um)',xlabel='Wavelength (nm)')
r.set(title='24x DC / v3, mean of five ratios',xlabel='Wavelength (nm)')
s.set(title='Peak hit radius / capsule end radius',ylim=(0,1.05))
finish('fig5_v5_revised_cube_ray_polarization')
p,q,r,s=page('Opt250  /  Paired-arm diffraction and explicit detector returns')
for i,m in enumerate([1,16,24]):
 z=diff.query('n==1024 and M==@m').copy()
 z['order']=z.case.str.split('_').str[0].map({'nom':0,'fine':1,'wide':2})
 for ax,k,fn in [(p,'joint','min'),(q,'xt','max')]:
  y=z.groupby(['nm','order'])[k].agg(fn)
  ax.bar(np.arange(6)+(i-1)*.26,y,.25,color=colors[i],label=str(m)+'x')
  ax.set_xticks(range(6),['289\nNom','289\nFine','289\nWide','600\nNom','600\nFine','600\nWide'])
  ax.set_yscale('log')
 for ax,which in [(r,'AR005'),(s,'Bare')]:
  t=ghost.query('cube==1 and M==@m and path=="retro" and mode==@which')
  if m==1:t=returns.query('cube==1 and path=="chip" and mode==@which')
  ax.plot(t.groupby('angle').relative.max(),'-o',color=colors[i],label=str(m)+'x')
  ax.set_yscale('symlog',linthresh=1e-6)
  ax.set_xlabel('Tilt (deg)')
p.set_title('Minimum self-capture (fraction)')
q.set_title('Maximum adjacent fraction')
r.set_title('Cube return / direct arm, 0.5% AR')
s.set_title('Cube return / direct arm, uncoated scenario')
finish('fig6_v5_p95_diffraction_and_returns')
