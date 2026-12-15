from base import *
def csv(name):return pd.read_csv(O/(name+'.csv'))
n=pd.concat([csv('nominal0'),csv('nominal1')])
h=n.query('n==20000')
assert len(h)==2240
diff=csv('diffraction')
t=csv('tolerance')
mc=t[t.case.str.startswith('MC')]
single=t[~t.case.str.startswith('MC')&(t.case!='nom')].copy()
single['var']=single.case.str.rsplit('_',n=1).str[0]
flux=csv('flux')
ill=csv('illum')
v=csv('visibility')
ghost=csv('ghost')
disp=csv('dispersion')
cl=read(O/'clearance.json')
if __name__=='__main__':
 for d in [n,diff,flux,t,ill,v,ghost,disp]:
  assert np.isfinite(d.select_dtypes('number')).all().all()
 print('convergence')
 for d,keys,cols in [(n,'nm NA cube point M roi','joint rmsA_um'),(diff,'nm M case roi','joint xt')]:
  print(d.groupby(keys.split())[cols.split()].agg(lambda s:np.ptp(s)).max())
 print('closure',n[['reg_um','OPD_nm','WFE_nm']].abs().max())
 print(h.query('point==1 and M==0').groupby(['cube','NA']).agg({'rmsA_um':'max'}))
 print(h.query('point==0').groupby(['cube','M']).joint.min())
 print('illum',ill.groupby(['nm','NA','roi'])[['d95','uniform','tilt_mrad','uW']].agg(lambda s:np.ptp(s)).max())
 print('visibility',v.groupby('tilt_urad').agg({'V':'min','shear_um':'max'}))
 print(flux.query('NA==.0125 and nm==400 and roi==0').groupby(['cube','M','coat'])[['A_sample_pW','B_pW','ratio_sample','ratio_unit']].mean())
 print('MC',mc.groupby(['M','case']).joint.min().groupby('M').describe())
 print('diff',diff.query('n==1024').groupby(['nm','M','case']).agg({'joint':'min','xt':'max'}))
 print('ghost',ghost.query('R==.005').groupby(['path','angle']).agg({'relative':'max','modulation':'max'}))
 print('disp',disp[disp.case.isin(['RF_um10','BS_um10','RF_deg1','BS_deg0.05','diff01'])].iloc[:,:9])
 print('zeros',[[x[2:] for x in a if x[0]==0] for a in cl[2]['checks']])
 print(cl[2]['zglass'],cl[2]['zmount'])
 print(csv('coverage').groupby(['cube','node']).excess.max())
 print(csv('wedge').query('M==1').groupby(['tilt','wedge','rear']).agg({'opd_nm':['min','max'],'capture':'max','alive':'min'}))
