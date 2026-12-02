from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, os, time
from pathlib import Path
import numpy as np
from numba import njit, prange, set_num_threads
from scipy.interpolate import PchipInterpolator

ROOT=Path.cwd(); CODE=ROOT/'work/02_analysis_code/multifiber_echelle_python_validation_20261102_v7'; RES=ROOT/'work/04_results_and_datasets/multifiber_echelle_python_validation_20261102_v7'
WAVE=CODE/'wavefront_huygens_pilot.py'; TAB=RES.parent/'multifiber_echelle_zemax_20261101_v60/source_node_table.json'; ZMX=ROOT/'work/01_simulation_models/multifiber_echelle_zemax_20261101_v57/v55_huygens_field_shift_validation.zmx'; P201=RES/'v57_fixed_aperture_calibration_response_v2/f5_400nm_m56_nr64_np128_p201_s3'
OUT=RES/'v57_numba_exact_rs_speed_check_v1'
LAM=400.0; ORDER=56; FIBER=5; NR=64; NPHI=128; PATCH=201; NSUB=3; DEG=8; FIT_NR=32; FIT_NPHI=64; PIX=9.0

def sha(path:Path)->str: return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def terms_upto(deg:int): return [(i,t-i) for t in range(deg+1) for i in range(t,-1,-1)]
def design(u,v,terms): return np.column_stack([u**i*v**j for i,j in terms])

@njit(parallel=True, fastmath=False)
def rs_intensity(Q,Pq,N,amp,phasebase,k,lam_um):
    out=np.empty(len(Q),dtype=np.float64)
    for a in prange(len(Q)):
        re=0.0; im=0.0; qx=Q[a,0]; qy=Q[a,1]; qz=Q[a,2]
        for j in range(len(Pq)):
            dx=qx-Pq[j,0]; dy=qy-Pq[j,1]; dz=qz-Pq[j,2]
            rr=math.sqrt(dx*dx+dy*dy+dz*dz)
            ux=dx/rr; uy=dy/rr; uz=dz/rr
            ob=abs(ux*N[j,0]+uy*N[j,1]+uz*N[j,2])
            fac=amp[j]*ob/(lam_um*rr)
            ph=k*(phasebase[j]+rr)
            re+=fac*math.cos(ph); im+=fac*math.sin(ph)
        out[a]=re*re+im*im
    return out

def setup_node(node:int):
    spec=importlib.util.spec_from_file_location('wavefront_v57',WAVE); w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
    tab=json.loads(TAB.read_text(encoding='utf-8'))
    src=sorted([r for r in tab['nodes'] if int(r['fiber'])==FIBER],key=lambda r:int(r['node']))
    row=next(r for r in src if int(r['node'])==node)
    fiber_center=np.array([np.median([r['field_x_mm']-r['offset_x_mm'] for r in src]),np.median([r['field_y_mm']-r['offset_y_mm'] for r in src]),0.0])
    origin=np.array([row['field_x_mm'],row['field_y_mm'],0.0]); det=w.SURF['Fixed_8192_detector']; cam=w.SURF['Camera_OAP']
    cal_lams=np.arange(LAM-6.0,LAM+6.00001,.125); cal_lams=cal_lams[np.abs(cal_lams-LAM)>1e-9]
    cal_xy=np.array([w.chief_detector(fiber_center,float(t)/1000.0,ORDER)['xy'] for t in cal_lams])
    pxcal=PchipInterpolator(cal_lams,cal_xy[:,0]); pycal=PchipInterpolator(cal_lams,cal_xy[:,1]); center=np.array([pxcal(LAM),pycal(LAM)])
    disp=np.array([pxcal.derivative()(LAM),pycal.derivative()(LAM)]); dhat=disp/np.linalg.norm(disp)
    ix0=int(np.rint((center[0]+36.864)/.009-.5)); iy0=int(np.rint((center[1]+36.864)/.009-.5)); h=PATCH//2
    ix=np.arange(ix0-h,ix0+h+1); iy=np.arange(iy0-h,iy0+h+1); ix=ix[(ix>=0)&(ix<8192)]; iy=iy[(iy>=0)&(iy<8192)]
    qch=w.chief_detector(origin,LAM/1000.0,ORDER)
    pup=w.pupil_data(origin,LAM,ORDER,FIT_NR,FIT_NPHI); P=np.asarray(pup['points']); loc=np.asarray(pup['local']); wt=np.asarray(pup['weights'])
    dirs,_=w.angle_rule(FIT_NR,FIT_NPHI,w.CFG['na']); uv=dirs[:,:2]/w.CFG['na']; terms=terms_upto(DEG); A=design(uv[:,0],uv[:,1],terms)
    q0=det['P']+np.r_[qch['xy'],0.0]@det['R'].T; r0=np.linalg.norm(q0[None,:]-P,axis=1); W=np.asarray(pup['opls'])+r0; W-=np.average(W,weights=wt); keep=np.arange(len(W))%5!=0
    cxy=np.linalg.lstsq(A[keep],loc[keep,:2],rcond=None)[0]; cw=np.linalg.lstsq(A[keep],W[keep],rcond=None)[0]
    gx,gw=np.polynomial.legendre.leggauss(NR); r=(gx+1)*.5; wr=gw*.5; phi=(np.arange(NPHI)+.5)*(2*np.pi/NPHI); U=(r[:,None]*np.cos(phi)[None,:]).ravel(); V=(r[:,None]*np.sin(phi)[None,:]).ravel(); B=design(U,V,terms); XY=B@cxy; X,Y=XY.T; WF=B@cw
    dxu=np.zeros(len(U)); dxv=np.zeros(len(U)); dyu=np.zeros(len(U)); dyv=np.zeros(len(U))
    for c,(i,j) in zip(cxy,terms):
        if i: dxu+=c[0]*i*U**(i-1)*V**j; dyu+=c[1]*i*U**(i-1)*V**j
        if j: dxv+=c[0]*j*U**i*V**(j-1); dyv+=c[1]*j*U**i*V**(j-1)
    cx,cy,kx,ky=w.g.curvatures(cam); rad=1-(1+ky)*cy*cy*X*X-(1+kx)*cx*cx*Y*Y; sg=np.sqrt(np.maximum(rad,1e-14)); sag=(cy*X*X+cx*Y*Y)/(1+sg)
    gxv=(2*cx*X*(1+sg)+(cy*X*X+cx*Y*Y)*(1+kx)*cx*cx*X/sg)/(1+sg)**2; gyv=(2*cy*Y*(1+sg)+(cy*X*X+cx*Y*Y)*(1+ky)*cy*cy*Y/sg)/(1+sg)**2
    J=np.abs(dxu*dyv-dxv*dyu)*np.sqrt(1+gxv*gxv+gyv*gyv); Rcam=np.asarray(cam['R']); Pq=np.asarray(cam['P'])+(Rcam@np.column_stack((X,Y,sag)).T).T
    N=(Rcam@np.column_stack((-gxv,-gyv,np.ones(len(X)))).T).T; N/=np.linalg.norm(N,axis=1)[:,None]
    rref=np.linalg.norm(q0[None,:]-Pq,axis=1); cos0=np.abs(np.einsum('ij,ij->i',(q0[None,:]-Pq)/rref[:,None],N)); tr=w.trace_path(origin,[0,0,1],LAM/1000.0,ORDER); p0=tr['hits'][-1]['p']; d0=np.asarray(tr['direction']); z=float((q0-p0)@d0); cosplane=np.abs(N@d0)
    rw=np.repeat(r*wr,NPHI)*(2*np.pi/NPHI); amp=np.sqrt(np.maximum(J,0))*rw*(cos0/np.maximum(cosplane,1e-12))*(z/rref); phasebase=WF-rref; k=2*np.pi/(LAM*1e-6)
    return w,src,row,origin,fiber_center,det,center,dhat,ix,iy,Pq,N,amp,phasebase,k,pup

def query_map(iy_ids,ix_ids,px,py,det,subx,suby,weights,Pq,N,amp,phasebase,k):
    queries=[]; npix=len(iy_ids)*len(ix_ids)
    for iy in iy_ids:
        for ix in ix_ids:
            for a in range(NSUB):
                for b in range(NSUB):
                    local=np.array([px[ix]+subx[a],py[iy]+suby[b],0.0]); queries.append(det['P']+local@det['R'].T)
    Q=np.asarray(queries,dtype=np.float64); vals=rs_intensity(Q,Pq,N,amp,phasebase,k,LAM*1e-6).reshape(npix,NSUB,NSUB)
    return np.sum(vals*weights[None,:,None]*weights[None,None,:],axis=(1,2)).reshape(len(iy_ids),len(ix_ids))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--mode',choices=['smoke','node1'],default='smoke'); ap.add_argument('--node',type=int,default=1); ap.add_argument('--patch',type=int,default=201); ap.add_argument('--threads',type=int,default=2); ap.add_argument('--rows-per-chunk',type=int,default=4); a=ap.parse_args(); global PATCH; PATCH=a.patch; set_num_threads(a.threads)
    w,src,row,origin,fc,det,center,dhat,ix,iy,Pq,N,amp,phasebase,k,pup=setup_node(a.node); OUT.mkdir(parents=True,exist_ok=True)
    ix0=int(np.rint((center[0]+36.864)/.009-.5)); iy0=int(np.rint((center[1]+36.864)/.009-.5)); h=PATCH//2; px=-36.864+(ix+.5)*.009; py=-36.864+(iy+.5)*.009; sub,gw=np.polynomial.legendre.leggauss(NSUB); gw=gw/2; sub=sub*.0045
    binding={'source_node_table':sha(TAB),'wavefront_model':sha(WAVE),'zmx':sha(ZMX),'p201_node1_npz':sha(P201/'node_01.npz'),'runner':sha(Path(__file__))}
    started=time.time(); ref=np.load(P201/'node_01.npz')['pixel_map'] if a.node==1 and PATCH==201 else None
    if a.mode=='smoke':
        ids=[(100,100),(50,50),(100,50),(150,50),(50,100),(150,100),(50,150),(100,150),(150,150),(90,105),(110,95),(130,80)]
        yids=np.array(sorted(set(i for i,j in ids))); xids=np.array(sorted(set(j for i,j in ids)))
        # keep requested points as singleton calculations for a compact smoke
        rows=[]
        for iyid,ixid in ids:
            m=query_map(np.array([iyid]),np.array([ixid]),px,py,det,sub,sub,gw,Pq,N,amp,phasebase,k)
            old=float(ref[iyid,ixid]); new=float(m[0,0]); rows.append({'iy':iyid,'ix':ixid,'rs_numba':new,'saved_direct_rs':old,'relative_abs_error':abs(new-old)/max(abs(old),1e-300)})
        out={'identity':'exact scalar direct-RS Numba kernel equivalence smoke; same source, pupil, detector points and 3x3 GL pixel area integral','mode':a.mode,'node':a.node,'threads':a.threads,'pixel_count':len(rows),'max_relative_error':max(x['relative_abs_error'] for x in rows),'median_relative_error':float(np.median([x['relative_abs_error'] for x in rows])),'binding_sha256':binding,'rows':rows,'elapsed_s':time.time()-started,'status':'NUMERICAL_EQUIVALENCE_SMOKE_ONLY'}
        path=OUT/'smoke_node01.json'; path.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); print(json.dumps({'result':str(path),'sha256':sha(path),'max_relative_error':out['max_relative_error'],'elapsed_s':out['elapsed_s']},ensure_ascii=False),flush=True); return
    # Full node1 recomputation in an isolated output/checkpoint; each checkpoint is row-prefix bound.
    outdir=OUT/f'node{a.node:02d}_p{PATCH}'; outdir.mkdir(parents=True,exist_ok=True); cp=outdir/'checkpoint.json'; pixmap=np.zeros((len(iy),len(ix)),dtype=np.float64); done=0
    if cp.exists():
        old=json.loads(cp.read_text(encoding='utf-8')); z=np.load(outdir/'checkpoint.npz'); pixmap=z['pixel_map']; done=int(old['completed_rows'])
        if old.get('binding_sha256')!=binding: raise RuntimeError('checkpoint input binding mismatch')
    for y0 in range(done,len(iy),a.rows_per_chunk):
        y1=min(y0+a.rows_per_chunk,len(iy)); block=query_map(np.arange(y0,y1),np.arange(len(ix)),px,py,det,sub,sub,gw,Pq,N,amp,phasebase,k); pixmap[y0:y1]=block
        tmp=outdir/'checkpoint.tmp.npz'; np.savez_compressed(tmp,pixel_map=pixmap); os.replace(tmp,outdir/'checkpoint.npz')
        cpdata={'identity':'exact direct-RS Numba full-pixel-map recomputation; same v2 source/pupil/kernel and 3x3 area integral','binding_sha256':binding,'completed_rows':y1,'total_rows':len(iy),'elapsed_s':time.time()-started,'pixel_map_prefix_sha256':hashlib.sha256(pixmap[:y1].tobytes()).hexdigest().upper(),'threads':a.threads,'status':'RUNNING_NOT_ACCEPTANCE'}
        cptmp=outdir/'checkpoint.tmp.json'; cptmp.write_text(json.dumps(cpdata,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); os.replace(cptmp,cp)
        print(json.dumps({'completed_rows':y1,'total_rows':len(iy),'elapsed_s':round(time.time()-started,1),'checkpoint':str(cp)},ensure_ascii=False),flush=True)
    if ref is not None:
        err=np.abs(pixmap-ref); rel=err/np.maximum(np.abs(ref),1e-300); compare={'reference':'saved v2 direct-RS p201 node01','max_abs_error':float(err.max()),'max_rel_error':float(rel.max()),'p99_rel_error':float(np.quantile(rel,.99)),'rms_rel_error':float(np.sqrt(np.mean(rel*rel))),'total_intensity_ratio':float(pixmap.sum()/ref.sum())}; status='NUMERICAL_MAP_CROSSCHECK_NOT_ACCEPTANCE'
    else:
        compare={'reference':'none; awaiting direct-RS same-ROI comparison','max_abs_error':None,'max_rel_error':None,'p99_rel_error':None,'rms_rel_error':None,'total_intensity_ratio':None}; status='NUMERICAL_MAP_PENDING_REFERENCE_NOT_ACCEPTANCE'
    out={'identity':'exact scalar direct-RS Numba pixel-map replay; same v57 input model and 3x3 GL pixel integration','status':status,'mode':a.mode,'node':a.node,'patch_pixels':PATCH,'threads':a.threads,**compare,'input_sha256':binding,'elapsed_s':time.time()-started,'pixel_map_shape':list(pixmap.shape)}
    result=outdir/'result.json'; result.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8'); np.savez_compressed(outdir/'pixel_map_numba.npz',pixel_map=pixmap); print(json.dumps({'result':str(result),'sha256':sha(result),'max_rel_error':out['max_rel_error'],'elapsed_s':out['elapsed_s']},ensure_ascii=False),flush=True)
if __name__=='__main__': main()
