"""Dependency-light SVG figures from recovery arrays, no external plotting package."""
import argparse,json,hashlib,html
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();O=a.output
if O.exists():raise FileExistsError(O)
r=json.loads((a.input/'report.json').read_text());z=np.load(a.input/'data.npz');op=z['opd_m'];assert len(op)==200001;freq=z['rfft_frequency_m_inv'];wl=np.divide(1e9,freq,out=np.full_like(freq,np.inf),where=freq>0);lo,hi=r['report_band_nm'];colors=['#1673ba','#ed8517','#0b8457','#c33d4b','#8051a6'];O.mkdir(parents=True)
def frame(title,subtitle):return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="940" viewBox="0 0 1200 940"><rect width="1200" height="940" fill="white"/><text x="600" y="27" text-anchor="middle" font-family="sans-serif" font-size="20">{html.escape(title)}</text><text x="600" y="49" text-anchor="middle" font-family="sans-serif" font-size="12">{html.escape(subtitle)}</text>']
def panel(lines,x,y,w,h,xmin,xmax,ymin,ymax,label,xlabel,xticks=True):
 lines.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#333"/><text x="{x}" y="{y-8}" font-family="sans-serif" font-size="14">{html.escape(label)}</text>')
 for k in range(5):
  xx=x+w*k/4;val=xmin+(xmax-xmin)*k/4;lines.append(f'<line x1="{xx:.2f}" y1="{y}" x2="{xx:.2f}" y2="{y+h}" stroke="#ddd"/><text x="{xx:.2f}" y="{y+h+15}" text-anchor="middle" font-family="sans-serif" font-size="10">{val:.4g}</text>')
 for k in range(5):
  yy=y+h-h*k/4;val=ymin+(ymax-ymin)*k/4;lines.append(f'<line x1="{x}" y1="{yy:.2f}" x2="{x+w}" y2="{yy:.2f}" stroke="#ddd"/><text x="{x-7}" y="{yy+3:.2f}" text-anchor="end" font-family="sans-serif" font-size="10">{val:.3g}</text>')
 lines.append(f'<text x="{x+w/2}" y="{y+h+31}" text-anchor="middle" font-family="sans-serif" font-size="11">{html.escape(xlabel)}</text>')
def curve(lines,xv,yv,x,y,w,h,xmin,xmax,ymin,ymax,col):
 good=np.isfinite(xv)&np.isfinite(yv)&(xv>=xmin)&(xv<=xmax);idx=np.flatnonzero(good);stride=max(1,len(idx)//4000);idx=idx[::stride];run=[];last=-2
 for i in idx:
  if i>last+stride and run:lines.append(f'<polyline fill="none" stroke="{col}" stroke-width="1" points="'+ ' '.join(run)+'"/>');run=[]
  xx=x+w*(xv[i]-xmin)/(xmax-xmin);yy=y+h-h*(yv[i]-ymin)/(ymax-ymin);run.append(f'{xx:.2f},{yy:.2f}');last=i
 if run:lines.append(f'<polyline fill="none" stroke="{col}" stroke-width="1" points="'+ ' '.join(run)+'"/>')
def legend(lines):
 for i,c in enumerate(colors):lines.append(f'<line x1="{420+i*76}" y1="73" x2="{436+i*76}" y2="73" stroke="{c}" stroke-width="2"/><text x="{440+i*76}" y="77" font-family="sans-serif" font-size="11">ROI {i}</text>')
lines=frame('Five-channel FTS recovery: engineering nominal','Each sample / PEC spectrum individually peak-normalized; PEC phase-projected ratio uses reference mask');legend(lines);sel=(wl>=lo)&(wl<=hi);order=np.argsort(wl[sel]);xv=wl[sel][order];mask=z['reference_mask'][:,sel][:,order];ratio=z['ratio_phase_calibrated_4x'][:,sel][:,order];finite=ratio[np.isfinite(ratio)];vmin=float(min(0.,np.min(finite))) if finite.size else 0.;vmax=float(max(1.,np.max(finite))) if finite.size else 1.
for j,(label,key) in enumerate([('Sample FFT / channel peak','sample_spectrum_4x'),('PEC FFT / channel peak','reference_spectrum_4x'),('PEC phase-projected ratio','ratio_phase_calibrated_4x')]):
 y=100+j*270;ymin,ymax=(0.,1.05) if j<2 else (vmin,vmax*1.05);panel(lines,90,y,1060,220,lo,hi,ymin,ymax,label,'wavelength (nm)')
 for i,c in enumerate(colors):
  v=z[key][i,sel][order];v=np.abs(v)/max(np.max(np.abs(v)),1e-300) if j<2 else np.where(mask[i],v,np.nan);curve(lines,xv,v,90,y,1060,220,lo,hi,ymin,ymax,c)
lines.append('</svg>');(O/'spectra.svg').write_text('\n'.join(lines),encoding='utf8')
lines=frame('Sample and PEC interferograms','Full scan shows sample extrema in 500 bins; ZPD uses all samples, 80 nm OPD step; each channel independently AC-normalized');legend(lines);bins=np.array_split(np.arange(len(op)),500);xv=np.array([op[b].mean()*1e3 for b in bins]);near=abs(op)<=2e-6
for j,kind in enumerate(('sample','reference')):
 y=110+j*390;panel(lines,85,y,500,300,-8,8,-1.05,1.05,kind+' full scan AC / own peak','OPD (mm)');panel(lines,650,y,500,300,-2,2,-1.05,1.05,kind+' near ZPD AC / own peak','OPD (µm)')
 for i,c in enumerate(colors):
  v=z[f'{kind}_ac_4x'][i];v=v/max(np.max(abs(v)),1e-300);low=np.array([v[b].min() for b in bins]);high=np.array([v[b].max() for b in bins]);curve(lines,xv,low,85,y,500,300,-8,8,-1.05,1.05,c);curve(lines,xv,high,85,y,500,300,-8,8,-1.05,1.05,c);curve(lines,op[near]*1e6,v[near],650,y,500,300,-2,2,-1.05,1.05,c)
lines.append('</svg>');(O/'interferograms.svg').write_text('\n'.join(lines),encoding='utf8');(O/'report.json').write_text(json.dumps({'scope':'SVG figures from saved array values; channel normalization is display only.','input_report_sha256':hashlib.sha256((a.input/'report.json').read_bytes()).hexdigest(),'input_data_sha256':hashlib.sha256((a.input/'data.npz').read_bytes()).hexdigest(),'boundary':r['boundary']},indent=2))
