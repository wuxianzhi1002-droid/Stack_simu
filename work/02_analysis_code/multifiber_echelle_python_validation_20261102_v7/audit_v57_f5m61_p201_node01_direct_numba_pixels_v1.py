from __future__ import annotations
import hashlib, importlib.util, json
from pathlib import Path
import numpy as np
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
FAST=CODE/'accelerate_v57_tilted_rs_numba_v2.py'
HI=RES/'v57_numba_fullcore_p201_nr64_np128_v1_f5_365p5nm_m61/node_01.npz'; LO=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p201_s3/node_01.npz'
OUT=RES/'v57_f5m61_p201_node01_direct_numba_pixel_closure_v1'; OUT.mkdir(parents=True,exist_ok=True)
LAM=365.5; ORDER=61; FIBER=5; PATCH=201; NSUB=3; PIX=.009

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest().upper()
def loadmod(path):
 spec=importlib.util.spec_from_file_location('accel_for_sample_audit',path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def direct_pixel(row,col,px,py,det,Pq,N,amp,phasebase,k,sub,gw):
 # Independent NumPy/complex128 direct RS summation at the 3x3 subpixel points.
 qs=[]
 for a in range(NSUB):
  for b in range(NSUB):
   local=np.array([px[col]+sub[a],py[row]+sub[b],0.0]);qs.append(det['P']+local@det['R'].T)
 Q=np.asarray(qs,dtype=np.float64); dv=Q[:,None,:]-Pq[None,:,:]; rr=np.linalg.norm(dv,axis=2)
 ob=np.abs(np.einsum('qpi,pi->qp',dv/rr[:,:,None],N)); lam_um=LAM*1e-6
 field=np.sum((amp[None,:]*ob/(lam_um*rr))*np.exp(1j*k*(phasebase[None,:]+rr)),axis=1)
 vals=(field.real*field.real+field.imag*field.imag).reshape(NSUB,NSUB)
 return float(np.sum(vals*gw[:,None]*gw[None,:]))

def main():
 with np.load(HI) as a: high=a['pixel_map'].copy(); ix=a['pixel_x_index'].copy();iy=a['pixel_y_index'].copy()
 with np.load(LO) as b: low=b['pixel_map'].copy()
 candidates=[]
 def add(tag,r,c):
  pair=(int(r),int(c))
  if pair not in [(x[1],x[2]) for x in candidates]:candidates.append((tag,*pair))
 add('nr64_peak',*np.unravel_index(np.argmax(high),high.shape));add('nr32_peak',*np.unravel_index(np.argmax(low),low.shape));add('roi_center',100,100)
 edge=np.zeros_like(high,dtype=bool);edge[[0,-1],:]=True;edge[:,[0,-1]]=True
 add('nr64_edge_peak',*np.unravel_index(np.argmax(np.where(edge,high,-np.inf)),high.shape));add('nr32_edge_peak',*np.unravel_index(np.argmax(np.where(edge,low,-np.inf)),low.shape))
 for tag,M,q in [('nr64_q95',high,.95),('nr64_q50',high,.50),('nr32_q95',low,.95)]:
  val=np.quantile(M,q);add(tag,*np.unravel_index(np.argmin(np.abs(M-val)),M.shape))
 m=loadmod(FAST);m.LAM=LAM;m.ORDER=ORDER;m.FIBER=FIBER;m.PATCH=PATCH;m.NSUB=NSUB
 sub,gw=np.polynomial.legendre.leggauss(NSUB);sub=sub*.0045;gw=gw/2
 rows=[]
 for nr,nphi,stored in [(64,128,high),(32,64,low)]:
  m.NR=nr;m.NPHI=nphi
  w,src,row,origin,fc,det,center,dhat,ix2,iy2,Pq,N,amp,phasebase,k,pup=m.setup_node(1)
  if not (np.array_equal(ix,ix2) and np.array_equal(iy,iy2)):raise RuntimeError('pixel index mismatch between grid setups')
  px=-36.864+(ix+.5)*PIX;py=-36.864+(iy+.5)*PIX
  for tag,r,c in candidates:
   direct=direct_pixel(r,c,px,py,det,Pq,N,amp,phasebase,k,sub,gw)
   query=float(m.query_map(np.array([r]),np.array([c]),px,py,det,sub,sub,gw,Pq,N,amp,phasebase,k)[0,0])
   saved=float(stored[r,c]);rows.append({'nr':nr,'nphi':nphi,'tag':tag,'row':r,'col':c,'pixel_x_sensor':int(ix[c]),'pixel_y_sensor':int(iy[r]),'direct_numpy':direct,'numba_query':query,'saved_map':saved,'direct_vs_numba_rel':abs(direct-query)/max(abs(direct),1e-300),'direct_vs_saved_rel':abs(direct-saved)/max(abs(direct),1e-300)})
  del pup
 result={'identity':'same-key f5/365.5nm/m61/node01/p201 direct NumPy RS vs Numba point-pixel closure; diagnostic only','key':{'fiber':5,'wavelength_nm':LAM,'order':ORDER,'node':1,'roi_pixels':[201,201],'pixel_pitch_um':9,'subpixel_GL':3},'input_sha256':{'numba_baseline':sha(FAST),'high_numba_map':sha(HI),'high_metadata':sha(HI.with_suffix('.json')),'low_direct_map':sha(LO)},'high_pupil_grid':[64,128],'low_pupil_grid':[32,64],'samples':rows,'summary':{'max_direct_vs_numba_rel':max(r['direct_vs_numba_rel'] for r in rows),'max_direct_vs_saved_rel':max(r['direct_vs_saved_rel'] for r in rows),'sample_count':len(rows)},'limits':['sampled pixels only, not full-map equivalence','same pupil reconstruction inputs within each grid; no FWHM or acceptance claim']}
 p=OUT/'result.json';p.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8');print(json.dumps({'result':str(p),'sha256':sha(p),'summary':result['summary']},ensure_ascii=False))
if __name__=='__main__':main()
