from pathlib import Path
import json, hashlib, time, sys, math
import numpy as np
from scipy.interpolate import PchipInterpolator
ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
sys.path.insert(0,str(CODE)); import wavefront_huygens_pilot as w
TAB=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'
BASE=RES/'v57_fullcore_direct_tilted_RS_extract_v6/f5_365.5nm_m61_nr32_np64_p401_s3'
NPZ=BASE/'node_01.npz'; OUT=RES/'v57_fullcore_chunk_consistency_audit_v1'; OUT.mkdir(parents=True,exist_ok=True)
LAM=365.5; ORDER=61; NA=w.CFG['na']; PIX=9.; DEG=8; FIT_NR=32; FIT_NPHI=64; NR=32; NPHI=64; NSUB=3

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest().upper()
def terms_upto(deg):return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms):return np.column_stack([u**i*v**j for i,j in terms])
def saggrad(x,y):
 rad=1-(1+ky)*cy*cy*x*x-(1+kx)*cx*cx*y*y;s=np.sqrt(np.maximum(rad,1e-14));N=cy*x*x+cx*y*y;den=1+s;gx=(2*cx*x*den+N*(1+kx)*cx*cx*x/s)/(den*den);gy=(2*cy*y*den+N*(1+ky)*cy*cy*y/s)/(den*den);return N/den,gx,gy

tab=json.loads(TAB.read_text(encoding='utf-8'));src=sorted([x for x in tab['nodes'] if int(x['fiber'])==5],key=lambda x:int(x['node']))[0];origin=np.array([src['field_x_mm'],src['field_y_mm'],0.])
det=w.SURF['Fixed_8192_detector'];cam=w.SURF['Camera_OAP']; cx,cy,kx,ky=w.g.curvatures(cam)
# Rebuild the exact v6 local PCHIP calibration and fitted complex pupil for source node 1.
orgc=np.array([np.median([x['field_x_mm']-x['offset_x_mm'] for x in tab['nodes'] if int(x['fiber'])==5]),np.median([x['field_y_mm']-x['offset_y_mm'] for x in tab['nodes'] if int(x['fiber'])==5]),0.])
cal_lams=np.arange(359.5,371.50001,.125);cal_lams=cal_lams[np.abs(cal_lams-LAM)>1e-9];cal_xy=np.array([w.chief_detector(orgc,float(t)/1000.,ORDER)['xy'] for t in cal_lams]);pxcal=PchipInterpolator(cal_lams,cal_xy[:,0]);pycal=PchipInterpolator(cal_lams,cal_xy[:,1]);centerxy=np.array([pxcal(LAM),pycal(LAM)]);dispvec=np.array([pxcal.derivative()(LAM),pycal.derivative()(LAM)]);dhat=dispvec/np.linalg.norm(dispvec)
pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI);P=np.asarray(pup['points']);loc=np.asarray(pup['local']);wt=np.asarray(pup['weights']);dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,NA);uv=dirs[:,:2]/NA
qch=w.chief_detector(origin,LAM/1000.,ORDER);q0=det['P']+np.r_[qch['xy'],0.]@det['R'].T;rr=np.linalg.norm(q0[None,:]-P,axis=1);W=np.asarray(pup['opls'])+rr;W-=np.average(W,weights=wt);keep=np.arange(len(W))%5!=0;terms=terms_upto(DEG);A=design(uv[:,0],uv[:,1],terms);cxymat=np.linalg.lstsq(A[keep],loc[keep,:2],rcond=None)[0];coefw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0]

gx0,gw0=np.polynomial.legendre.leggauss(NR);rad=(gx0+1)*.5;wr=gw0*.5;phi=(np.arange(NPHI)+.5)*(2*np.pi/NPHI);U=(rad[:,None]*np.cos(phi)[None,:]).ravel();V=(rad[:,None]*np.sin(phi)[None,:]).ravel();A2=design(U,V,terms);XY=A2@cxymat;X,Y=XY.T;W2=A2@coefw
dxu=np.zeros(len(U));dxv=np.zeros(len(U));dyu=np.zeros(len(U));dyv=np.zeros(len(U))
for cc,(i,j) in zip(cxymat,terms):
 if i:dxu+=cc[0]*i*U**(i-1)*V**j;dyu+=cc[1]*i*U**(i-1)*V**j
 if j:dxv+=cc[0]*j*U**i*V**(j-1);dyv+=cc[1]*j*U**i*V**(j-1)
sag,gxv,gyv=saggrad(X,Y);J=np.abs(dxu*dyv-dxv*dyu)*np.sqrt(1+gxv*gxv+gyv*gyv);Rcam=np.asarray(cam['R']);Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sag)).T).T;N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T;N/=np.linalg.norm(N,axis=1)[:,None];tr=w.trace_path(origin,[0,0,1],LAM/1000.,ORDER);p0=tr['hits'][-1]['p'];d0=np.asarray(tr['direction']);z=float((q0-p0)@d0);rref=np.linalg.norm(q0[None,:]-Pq,axis=1);cos0=np.abs(np.einsum('ij,ij->i',((q0[None,:]-Pq)/rref[:,None]),N));cosplane=np.abs(N@d0);rw=np.repeat(rad*wr,NPHI)*(2*np.pi/NPHI);amp=np.sqrt(np.maximum(J,0))*rw*(cos0/np.maximum(cosplane,1e-12))*(z/rref);phasebase=W2-rref;k=2*np.pi/(LAM*1e-6)

d=np.load(NPZ);reference=np.asarray(d['pixel_map']);ix=np.asarray(d['pixel_x_index']);iy=np.asarray(d['pixel_y_index']);
# Deterministic 5x5 spread across map plus exact peak; same physical sensor pixel IDs in every chunk run.
sel_idx=np.unique(np.round(np.linspace(4,len(iy)-5,5)).astype(int));sel_jdx=np.unique(np.round(np.linspace(4,len(ix)-5,5)).astype(int));pixels={(int(i),int(j)) for i in sel_idx for j in sel_jdx};peak=np.unravel_index(np.argmax(reference),reference.shape);pixels.add(tuple(map(int,peak)));pixels=sorted(pixels)
sub,gw=np.polynomial.legendre.leggauss(NSUB);gw=gw/2;sub=sub*.0045;weights=gw[:,None]*gw[None,:]

def integrate(chunk):
 out=np.zeros(len(pixels),float); start=time.perf_counter()
 for ip,(iyloc,ixloc) in enumerate(pixels):
  x=-36.864+(ix[ixloc]+.5)*.009;y=-36.864+(iy[iyloc]+.5)*.009
  local=np.array([[x+sx,y+sy] for sx in sub for sy in sub]);Q=det['P']+(np.column_stack((local,np.zeros(len(local))))@det['R'].T)
  vals=[]
  for st in range(0,len(Q),chunk):
   q=Q[st:st+chunk];dv=q[:,None,:]-Pq[None,:,:];dist=np.linalg.norm(dv,axis=2);ob=np.abs(np.einsum('qpi,pi->qp',dv/dist[:,:,None],N));phs=np.remainder(k*(phasebase[None,:]+dist),2*np.pi);F=np.sum(amp[None,:]*ob*np.exp(1j*phs)/(LAM*1e-6*dist),axis=1);vals.extend(np.abs(F)**2)
  out[ip]=np.einsum('ab,ab->',weights,np.asarray(vals).reshape(NSUB,NSUB))
 return out,time.perf_counter()-start

records=[]
for chunk in (16,32,64):
 fresh,elapsed=integrate(chunk);ref=np.array([reference[i,j] for i,j in pixels]);absd=np.abs(fresh-ref);reld=absd/np.maximum(np.abs(ref),1e-30)
 records.append({'chunk_points':chunk,'elapsed_s':elapsed,'selected_pixels':len(pixels),'max_abs_difference':float(absd.max()),'max_relative_difference':float(reld.max()),'median_relative_difference':float(np.median(reld)),'max_reference_intensity':float(np.max(ref)),'max_RSS_bytes':None,'pixel_samples':[{'row':i,'col':j,'sensor_x':int(ix[j]),'sensor_y':int(iy[i]),'reference':float(a),'recomputed':float(b),'relative_difference':float(c)} for (i,j),a,b,c in zip(pixels,ref,fresh,reld)]})
try:
 import psutil; rss=psutil.Process().memory_info().rss
 for x in records:x['max_RSS_bytes']=int(rss)
except Exception:pass
meta={'identity':'isolated v6-kernel chunk-size consistency/throughput test on existing node_01 map; does not alter running v6','fiber':5,'node':1,'wavelength_nm':LAM,'order':ORDER,'pupil_grid':[NR,NPHI],'pixel_area_rule':'same 3x3 Gauss-Legendre area average','selected_pixel_rule':'fixed 5x5 spread over saved p401 map plus map peak, same absolute sensor indices at each chunk size','inputs':{'v6_runner_sha256':sha(CODE/'v57_fullcore_direct_tilted_RS_extract_v6.py'),'wavefront_model_sha256':sha(CODE/'wavefront_huygens_pilot.py'),'source_table_sha256':sha(TAB),'reference_node_npz_sha256':sha(NPZ)},'chunk_sizes':records,'status':'diagnostic subset only; not a full propagation or convergence proof'}
OUTFILE=OUT/'result.json';OUTFILE.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'output':str(OUTFILE),'sha256':sha(OUTFILE),'chunk_results':[{'chunk':x['chunk_points'],'s':x['elapsed_s'],'max_rel':x['max_relative_difference']} for x in records]},ensure_ascii=False),flush=True)
