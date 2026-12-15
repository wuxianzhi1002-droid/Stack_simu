from review import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
plt.rcParams.update({'font.size':11,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18})
colors=['#235985','#bc4b35','#08816f','#8560A3']
def page(title):
 f,ax=plt.subplots(2,2,figsize=(14,9),layout='constrained')
 f.suptitle(title,fontsize=17,weight='bold')
 return f,ax.flatten()
def save(name):
 plt.savefig(O/(name+'.png'),dpi=280)
 plt.close()
cl=read(O/'exact.json')
r=read(O/'refocused.json')[1]
f=plt.figure(figsize=(16,10),layout='constrained')
f.suptitle('Opt250   /   Contact cube and revised 24x receiver   /   Geometric screening',fontsize=17,weight='bold')
for i in range(3):
 ax=f.add_subplot(2,2,i+1,projection='3d' if not i else None)
 dims=[[0,1,2],[0,1],[0,2]][i]
 for j,path in enumerate(r['paths']):
  pts=np.array([r['centers'][k] for k in path])
  ax.plot(*pts[:,dims].T,'o-',color=colors[j],lw=2,ms=4,label=['Illumination + A','Reference B','Return + 24x'][j])
 for k,v in r['shapes'].items():
  a=np.array(v)
  if i:ax.fill(*a[72*(i-1):72*i,dims].T,color='#cf4036' if k in ['CompRF','Ref','CompBS','R2','PZT'] else '#4b6276',alpha=.3)
  else:ax.scatter(*a[::8].T,s=2,alpha=.16,color=colors[0])
 ax.set_xlabel('X (mm)')
 ax.set_ylabel('YZ'[i==2]+' (mm)')
 if i:
  ax.set_aspect('equal')
  ax.set_xlim(-180,145)
  ax.set_ylim((-160,260) if i==1 else (-172,20))
  ax.set_title(['','XY   /   Receiver and reference arm','XZ   /   Mechanical envelopes'][i])
  if i==2:ax.axhline(-15,ls='--',color='red')
 else:
  ax.set_zlabel('Z (mm)')
  ax.view_init(25,32)
  for axis in [ax.xaxis,ax.yaxis,ax.zaxis]:axis.set_major_locator(plt.MaxNLocator(4))
  ax.legend(loc='upper left',bbox_to_anchor=(.87,1),fontsize=9)
ax=f.add_subplot(224)
vals=np.array([[sum(x[0]<=0 for x in c) for c in row['checks']] for row in cl+[r]])
for i,vv in enumerate(vals.T):ax.bar(np.arange(7)+.19*(i-1.5),vv,.18,color=colors[i],label=['Beam pairs','Bodies','Blank vs beam','Mount vs beam'][i])
ax.set_xticks(range(7),['P / 1','P / 16','P / 24','C / 1','C / 16','C / 24','New 24'])
ax.legend(ncol=2,fontsize=9);ax.set_ylim(0,13)
ax.set_title('Pairs without positive separation')
ax.text(6,.25,'0',ha='center')
save('fig1_v5_twoarm_3d_layout_and_clearances')
f,axes=page('Opt250   /   Nominal relay performance at NA 0.0125')
for i,tag in enumerate(['Plate','Cube']):
 a=h.query('NA==.0125 and cube==@i and M==0')
 for j,(key,title) in enumerate([('rmsA_um','Point RMS (µm) / A and B coincide'),('Ax','Center image X (µm)'),('WFE_nm','Differential OPD RMS (nm)')]):
  b=a.query('point==1 and roi==0')
  axes[j].plot(b.nm,b[key]*(1000 if j==1 else 1),'o-',color=colors[i],label=tag)
  axes[j].set_title(title)
 for k,coat in enumerate(['Metal','Diel']):
  b=flux.query('cube==@i and NA==.0125 and M==1 and roi==0 and coat==@coat')
  axes[3].plot(b.nm,b.ratio_sample,'o-',color=colors[i*2+k],label=tag+' '+coat)
axes[3].set_title('B1 center power / frozen FTS port 1')
for a in axes:a.set_xlabel('Wavelength (nm)');a.legend(fontsize=9,loc="upper left",bbox_to_anchor=(1,1))
save('fig2_v5_twoarm_optical_performance_opt250')
f,(a,b,c,d)=page('Opt250   /   Alignment sensitivity and thermal dispersion')
u=single.groupby('var').bias_um.max().nlargest(10).sort_values()
u.index=[['OAP4','OAP5','R1','R2'][int(k[0])]+' '+['X','Y','Z','Rx','Ry','Rz'][int(k[2])] for k in u.index]
a.barh(u.index,u,color=colors[0]);a.set_title('Peak object-space offset (µm) / optic_axis')
for i,m in enumerate([1,16,24]):
 x=np.sort(mc[mc.M==m].groupby('case').joint.min())
 b.plot(x,np.arange(1,101)/100,label=f'{m}x',color=colors[i])
b.set(xlabel='Worst self-capture',ylabel='Empirical CDF',title='100 uniform pose draws')
b.legend()
for i,tg in enumerate(['sample','common','diff01']):
 y=disp.set_index('case').loc[tg]
 for ax,s in [(c,'D'),(d,'r')]:
  ax.plot(K,[y[s+f'{w:g}'] for w in K],'o-',color=colors[i],label=tg)
  ax.set_xlabel('Wavelength (nm)')
  ax.legend(fontsize=9,loc='upper left',bbox_to_anchor=(1,1))
c.set_title('Thermal OPD (nm)');d.set_title('After piston removal (nm)')
save('fig3_v5_assembly_tolerances_and_thermal')
f,(a,b,c,d)=page('Opt250   /   Incoherent finite pupil and ghost branches')
for i,m in enumerate([1,16,24]):
 z=diff.query('M==@m and n==1024').copy()
 z['corner']=z.case!='nom'
 for ax,k,fun in [(a,'joint','min'),(b,'xt','max')]:
  ax.bar(np.arange(4)+.25*(i-1),z.groupby(['nm','corner'])[k].agg(fun),.24,color=colors[i],label=f'{m}x')
  ax.set_xticks(range(4),['289','289 P95','600','600 P95']);ax.legend(fontsize=8)
 sub=ghost.query('M==@m and path=="PD_A" and R==.005')
 c.plot(sub.groupby('angle').relative.max(),'-o',color=colors[i],label=f'{m}x')
a.set_title('Minimum self-capture');b.set_title('Maximum neighbor fraction');b.set_yscale('log')
c.set(xlabel='Surface tilt (deg)',title='PD / A / PD / relative power, AR 0.5%')
c.legend()
for i,w in enumerate([289,400,597]):
 z=ghost.query('nm==@w and R==.005 and path=="CompRF_front"')
 d.plot(z.groupby('angle').capture.max(),'-o',label=str(w)+' nm',color=colors[i])
d.legend();d.set(xlabel='Plate tilt (deg)',title='Comp RF front / BS1 / receiver / capture')
save('fig4_v5_diffraction_crosstalk_and_ghosts')
