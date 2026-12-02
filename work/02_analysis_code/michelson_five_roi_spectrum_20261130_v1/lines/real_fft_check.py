from pathlib import Path
import csv
import numpy as np

here=Path(__file__).resolve().parent
source=(here/'line_check.py').read_text(encoding='utf8').split('rows=[];cs={}')[0]
__file__=str(here/'line_check.py')
exec(compile(source,__file__,'exec'))
__file__=str(here/'real_fft_check.py')
N=200001;dx=.00008;xx=np.arange(-100000,100001)*dx;tt=xx/8
freq=np.fft.fftfreq(N,dx);positive=(freq>=1e6/600)&(freq<=1e6/200)
q=freq[positive];rows=[];curves=[]
for label,lam in [('blue_doublet',[200.,200.06]),('red_doublet',[599.94,600.]),('red_single',[600.])]:
 for j in range(5):
  analytic=np.zeros(N,complex)
  for w in lam:
   c=coeff(w,j);analytic+=np.polynomial.polynomial.polyval(tt,c)*np.exp(-2j*np.pi*(1e6/w)*xx)
  # The actual real interferogram has a constant background and both complex sidebands.
  real_signal=10+2*analytic.real
  real_fft=np.fft.ifft(np.fft.ifftshift(real_signal))*N
  pos_fft=np.fft.ifft(np.fft.ifftshift(analytic))*N
  observed=abs(real_fft[positive]);approx=abs(pos_fft[positive])
  vlo=min(1e6/np.array(lam))-.14;vhi=max(1e6/np.array(lam))+.14
  zone=(q>=vlo)&(q<=vhi);qs=q[zone];a=observed[zone];b=approx[zone]
  scale=max(b);difference=max(abs(a-b))/scale
  def metric(v):
   if len(lam)==1:return np.nan,np.nan,np.nan
   mid=np.mean(1e6/np.array(lam));peaks,_=find_peaks(v)
   if len(v)>1 and v[0]>v[1]:peaks=np.r_[0,peaks]
   if len(v)>1 and v[-1]>v[-2]:peaks=np.r_[peaks,len(v)-1]
   left=peaks[qs[peaks]<mid];right=peaks[qs[peaks]>mid]
   if not len(left) or not len(right):return np.nan,np.nan,np.nan
   l=left[np.argmax(v[left])];h=right[np.argmax(v[right])]
   if h-l<2:return np.nan,np.nan,np.nan
   return 1e6/qs[h],1e6/qs[l],min(v[l+1:h])/min(v[l],v[h])
  rs,rl,rv=metric(a);ps,pl,pv=metric(b)
  rows.append(dict(case=label,roi=j,core=g['physical_core_ids'][j],background=10,peak_normalized_max_magnitude_difference=difference,real_short_peak_nm=rs,real_long_peak_nm=rl,real_valley_ratio=rv,positive_short_peak_nm=ps,positive_long_peak_nm=pl,positive_valley_ratio=pv,valley_ratio_difference=rv-pv))
  for f,v,w in zip(qs,a,b):curves.append(dict(case=label,roi=j,frequency_per_mm=f,wavelength_nm=1e6/f,real_fft_magnitude=v/scale,positive_fft_magnitude=w/scale))
for name,data in [('real_fft_comparison.csv',rows),('real_fft_bins.csv',curves)]:
 with (O/name).open('w',encoding='utf8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=data[0]);writer.writeheader();writer.writerows(data)
print('max normalized magnitude difference',max(x['peak_normalized_max_magnitude_difference'] for x in rows))
for row in rows:print(row)
