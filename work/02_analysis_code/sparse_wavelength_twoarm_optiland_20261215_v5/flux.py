from trace import *
from polarized_paths import basis
data=np.load(B/(F[:-1]+'3')/'spectral_transfer_v3.npz')
wave=data['wavelength_nm']
incident=data['kohler_lossless_uW_per_nm']
old=data['port_arm_dc_uW_per_nm']
np.testing.assert_allclose(data['roi_centers_mm'],Q)
bundle=cb.load_frozen_bundle()
mod=cb.ComplexCavityModel8P(W,bundle['geometry'])
sample=mod.evaluate_dc(bundle['theta_opt'])
def transport(m,ref):
 # Unpolarized chief modes. Isotropic coatings. Opposite reflection sign at coated glass.
 f=basis(Y,Z).T
 def fold(f,k,l):
  s=np.cross(k,l)
  if np.linalg.norm(s)<1e-8:s=Y
  s=s/np.linalg.norm(s)
  return basis(s,l).T@np.diag([-1.,1.])@basis(s,k)@f
 if ref:
  f=fold(f,Z,-X)
  f=fold(f,-X,X)
 else:
  f=fold(f,Z,-Z)
  f=-fold(f,-Z,X)
 for k,l in [(X,U),(U,-Y)]+([(-Y,J),(J,-Z)] if m>1 else []):f=fold(f,k,l)
 assert np.max(abs(f.T@f-np.eye(2)))<1e-12
 return f
out=[]
for cube in [0,1]:
 d=pd.read_csv(O/f'nominal{cube}.csv')
 for r in d.query('n==20000 and point==0 and M>0').itertuples():
  m=r.M
  na=np.argmin(abs(data['na_sample']-r.NA))
  w=r.nm
  power=lambda a:np.interp(w,wave,a)*.05*np.sqrt(np.pi/(4*np.log(2)))*1e6
  inp=power(incident[na,r.roi])
  mirror=ko.duv_al_reflectance(w)
  for si,(tag,split,ar) in enumerate([('Metal',.38,.99),('Diel',.47,.995)]):
   past=power(old[na,r.roi,si,0].sum(0))
   fields=[]
   for ref in [0,1]:
    passive=(4 if cube else [3,5][ref])+4+(2 if m>1 else 0)
    flux=split**2*ar**passive*mirror**(6+2*(m>1))
    fields.append(transport(m,ref)*np.sqrt(flux))
   fa,fb=fields
   eta=lambda f:(f*f).sum()/2
   assert eta(fa)+eta(fb)<=1
   pa=inp*r.joint*eta(fa)
   pb=inp*r.joint*eta(fb)*mirror
   sa=pa*sample[r.roi,np.argmin(abs(W-w))]
   out.append([cube,w,r.NA,r.roi,m,tag,inp,past,pa,pb,sa,(pa+pb)/past,(sa+pb)/past,abs((fa*fb).sum())/2/np.sqrt(eta(fa)*eta(fb))])
pd.DataFrame(out,columns='cube nm NA roi M coat source_pW v3_pW A_unit_pW B_pW A_sample_pW ratio_unit ratio_sample pol'.split()).to_csv(O/'flux.csv',index=False)
