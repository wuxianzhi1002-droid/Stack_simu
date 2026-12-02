from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()

def interp(x0,y0,x1,y1,h):
 return float(x0+(h-y0)*(x1-x0)/(y1-y0))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--profile-npz',type=Path,required=True);ap.add_argument('--input-record',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);z=ap.parse_args()
 a=np.load(z.profile_npz);x=np.asarray(a['bin_centers_um'],float);y=np.asarray(a['profile'],float)
 if len(x)!=len(y) or len(x)<3 or not np.all(np.diff(x)>0):raise ValueError('invalid profile grid')
 p=int(np.argmax(y));peak=float(y[p]);h=peak/2;mask=y>=h;runs=[];i=0
 while i<len(y):
  if not mask[i]:i+=1;continue
  j=i
  while j+1<len(y) and mask[j+1]:j+=1
  left=None if i==0 else interp(x[i-1],y[i-1],x[i],y[i],h)
  right=None if j==len(y)-1 else interp(x[j],y[j],x[j+1],y[j+1],h)
  runs.append({'start_index':i,'end_index':j,'left_um':left,'right_um':right,'width_um':None if left is None or right is None else right-left,'contains_global_peak':i<=p<=j})
  i=j+1
 local=[i for i in range(1,len(y)-1) if y[i]>=y[i-1] and y[i]>y[i+1]]
 peaks=[i for i in local if y[i]>=h]
 valleys=[]
 for aidx,bidx in zip(peaks,peaks[1:]):
  k=aidx+int(np.argmin(y[aidx:bidx+1]));valleys.append({'left_peak_um':float(x[aidx]),'right_peak_um':float(x[bidx]),'valley_um':float(x[k]),'valley_value':float(y[k]),'valley_over_global_peak':float(y[k]/peak)})
 run=next((q for q in runs if q['contains_global_peak']),None)
 outer_left=runs[0]['left_um'] if runs else None;outer_right=runs[-1]['right_um'] if runs else None
 out={'schema':'v57-extracted-profile-multipeak-audit-v1','status':'CANDIDATE_METRIC_ONLY','input_record':str(z.input_record),'input_record_sha256':sha(z.input_record),'profile_npz':str(z.profile_npz),'profile_npz_sha256':sha(z.profile_npz),'profile_bins':len(x),'global_peak':{'index':p,'x_um':float(x[p]),'value':peak},'half_max':h,'above_half_intervals':runs,'n_above_half_intervals':len(runs),'all_local_peaks_above_half':[{'index':i,'x_um':float(x[i]),'value':float(y[i])} for i in peaks],'valleys_between_adjacent_above_half_peaks':valleys,'conventional_global_peak_connected_fwhm_um':None if run is None else run['width_um'],'conservative_all_above_half_envelope_width_um':None if not runs or outer_left is None or outer_right is None else float(outer_right-outer_left),'candidate_rule':'For multimodal response, use outermost half-maximum crossings enclosing every above-half component; retain conventional global-peak connected width and all intervals as diagnostics. This is a conservative engineering candidate, not a taskbook-specified rule.','limitations':['profile comes from one truncated 201x201 calibration ROI','candidate W90 was estimated from the same response','no independent calibration holdout or cross-ROI convergence']}
 z.output.parent.mkdir(parents=True,exist_ok=True);z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');out['output_sha256']=sha(z.output);z.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(z.output),'sha256':sha(z.output),'intervals':len(runs),'above_half_peaks':len(peaks),'connected_fwhm_um':out['conventional_global_peak_connected_fwhm_um'],'envelope_um':out['conservative_all_above_half_envelope_width_um']},separators=(',',':')))
if __name__=='__main__':main()