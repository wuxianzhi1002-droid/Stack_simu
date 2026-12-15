from supp_guard import verify
verify()
from fold import *
from scipy.special import j1
out=[];fit=[]
n=512
for w in W:
 for na in [.0125,.015]:
  src,x=launch(w,na,n,True)
  a=arm(src,False,True)
  relay(a,1,True)
  u=screen(a,1,True)
  avg=lambda v:v.reshape(5,n).mean(1)
  keep=lambda v:np.linalg.norm(v-np.repeat(Q,n,axis=0),axis=1)<.1
  def field(axis,t,dz):
   b=arm(src,True,True,dz*1e-6,t*1e-6,axis=axis)
   relay(b,1,True)
   v=screen(b,1,True)
   drift=(v-u)@E.T
   ph=(b.opd-a.opd-(drift*(a.dir+b.dir)/2).sum(1))*1e6
   shear=np.linalg.norm(drift,axis=1)
   arg=2*np.pi*na*shear*1e6/w
   kernel=np.divide(2*j1(arg),arg,out=np.ones_like(arg),where=arg!=0)
   cross=avg(kernel*np.exp(2j*np.pi*ph/w)*keep(u)*keep(v))
   dc=avg(keep(u))+avg(keep(v))
   beta=np.linalg.lstsq(np.c_[np.ones(5),Q],avg(ph)/2,rcond=None)[0]
   for i in range(5):
    out.append([w,na,axis,t,dz,i,2*abs(cross[i])/dc[i],avg(shear)[i]*1000,avg(ph)[i],*beta[1:]])
   return dc+2*cross.real
  base=field(0,0,0)
  for dz in [-5000,5000]:field(0,0,dz)
  for axis in [0,1]:
   for t in [2,5,10,50,100,200]:field(axis,t,0)
   for peak in [0,2,5,10]:
    i0,i1,i2,i3=[base]+[field(axis,peak*j/3,w*j/8) for j in (1,2,3)]
    opd=np.angle((i0-i2)+1j*(i3-i1))*w/(2*np.pi)
    slope=np.linalg.lstsq(np.c_[np.ones(5),Q],opd/2,rcond=None)[0]
    fit.append([w,na,axis,peak,*slope,*opd])
pd.DataFrame(out,columns='nm NA axis tilt_urad dz_nm roi V shear_um opd_nm bx_urad by_urad'.split()).to_csv(O/'supp_step.csv',index=False)
pd.DataFrame(fit,columns='nm NA axis peak piston_nm bx_urad by_urad c0 c1 c2 c3 c4'.split()).to_csv(O/'supp_demod.csv',index=False)
