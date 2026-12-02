"""Independent finite-bin pixel-profile integration via piecewise CDF, no producer PDF."""
import numpy as np

def boxsum_cdf(z,a,b):
 a,b=max(a,b),min(a,b)
 if b<1e-12:return np.clip((z+a/2)/a,0,1)
 s=(a+b)/2;d=(a-b)/2;out=np.empty_like(z);out[z<=-s]=0;out[z>=s]=1
 lo=(z>-s)&(z<-d);mid=(z>=-d)&(z<=d);hi=(z>d)&(z<s);out[lo]=(z[lo]+s)**2/(2*a*b);out[mid]=.5+z[mid]/a;out[hi]=1-(s-z[hi])**2/(2*a*b);return out

def bin_profile(offset,w,r,step):
 a,b=np.abs(r)*.015;extent=(a+b)/2;lo=np.floor((offset.min()-extent)/step)-4;hi=np.ceil((offset.max()+extent)/step)+4;edges=np.arange(lo,hi+1)*step;power=np.zeros(len(edges)-1)
 for i in range(0,len(offset),128):
  F=boxsum_cdf(edges[:,None]-offset[None,i:i+128],a,b);power+=np.diff(F,axis=0)@w[i:i+128]
 x=(edges[:-1]+edges[1:])/2;y=power/step;sel=y>=y.max()/2;ix=np.flatnonzero(sel);il,ih=ix[0],ix[-1];assert il>0 and ih+1<len(x);level=y.max()/2;l=x[il-1]+(level-y[il-1])*(x[il]-x[il-1])/(y[il]-y[il-1]);h=x[ih]+(level-y[ih])*(x[ih+1]-x[ih])/(y[ih+1]-y[ih]);return dict(FWHM_nm=float(h-l),halfheight_components=int(np.sum(sel&~np.r_[False,sel[:-1]])),area=float(power.sum()),min_bin_power=float(power.min()),x_nm=x,density_per_nm=y)
