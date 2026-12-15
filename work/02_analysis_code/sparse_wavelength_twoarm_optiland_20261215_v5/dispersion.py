from base import *
bundle=cb.load_frozen_bundle()
p=np.r_[bundle['theta_opt'],0.]
model=cb.ComplexCavityModel8P(K,bundle['geometry'])
f=lambda t:model.evaluate_complex(t,linewidth_fwhm_nm=.05)
vec=lambda y:np.r_[y.real.ravel(),y.imag.ravel()]
def jac(h):
 return np.stack([vec(f(p+d)-f(p-d))/(2*h) for d in h*np.diag(1/cb.UNIT_TO_REPORT_8P)],1)
j=jac(.00001)
dump('jacobian.json',dict(K=K,p=p,J=j,rank=np.linalg.matrix_rank(j),relative_diff=np.linalg.norm(j-jac(.000005))/np.linalg.norm(j)))
n=idx(K)
def factor(a):
 a=np.deg2rad(a)
 return np.sqrt(n*n-np.sin(a)**2)-np.cos(a)
out=[]
def add(name,d):
 r=d-d.mean()
 est=np.linalg.lstsq(j,vec(f(p)*(-2j*np.pi*r/K)),rcond=None)[0]
 out.append([name,d.mean(),d.mean()/2,max(abs(r)),np.std(r),est[0],max(abs(est[3:7])),est[7],max(abs(2*np.pi*r/K)),*d,*r])
for tag,a in [('RF',0),('BS',45)]:
 for s in [-1,1]:
  for t in [10,50,100]:add(f'{tag}_um{s*t}',2e3*s*t*factor(a))
  for t in [.05,.2,.5,1]:add(f'{tag}_deg{s*t}',6e6*(factor(a+s*t)-factor(a)))
x=(1000/K)**2
dn=9.390590+.235290*x-.001318560*x*x+.000302887*x**3
for tag,d in [('sample',-.5),('common',0),('diff01',-.1),('diff05',-.5)]:
 add(tag,6*d*(dn+.52*(n-1)))
pd.DataFrame(out,columns='case mean_nm dz_nm max_nm std_nm L_nm film_nm extra_dz_nm phase_rad'.split()+[f'{s}{w:g}' for s in 'Dr' for w in K]).to_csv(O/'dispersion.csv',index=False)
print(out[-4][:9])
