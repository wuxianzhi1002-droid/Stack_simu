from __future__ import annotations
import numpy as np

def propagate_cpu(Q, Pq, N, amp, phasebase, wavelength_m, tile_q=16):
    Q=np.asarray(Q,dtype=np.float64); Pq=np.asarray(Pq,dtype=np.float64); N=np.asarray(N,dtype=np.float64)
    amp=np.asarray(amp,dtype=np.float64); phasebase=np.asarray(phasebase,dtype=np.float64)
    k=2*np.pi/wavelength_m; out=np.empty(len(Q),dtype=np.float64)
    for start in range(0,len(Q),tile_q):
        q=Q[start:start+tile_q]; dv=q[:,None,:]-Pq[None,:,:]; rr=np.linalg.norm(dv,axis=2)
        ob=np.abs(np.einsum("qpi,pi->qp",dv/rr[:,:,None],N))
        phs=np.remainder(k*(phasebase[None,:]+rr),2*np.pi)
        F=np.sum(amp[None,:]*ob*np.exp(1j*phs)/(wavelength_m*rr),axis=1)
        out[start:start+len(q)]=np.abs(F)**2
    return out

def propagate_gpu(Q, Pq, N, amp, phasebase, wavelength_m, tile_q=256, tile_p=8192, max_pairs=524288):
    try:
        import cupy as cp
    except Exception as exc:
        raise RuntimeError("CuPy is required for backend=gpu") from exc
    Q=cp.asarray(Q,dtype=cp.float64); Pq=cp.asarray(Pq,dtype=cp.float64); N=cp.asarray(N,dtype=cp.float64)
    amp=cp.asarray(amp,dtype=cp.float64); phasebase=cp.asarray(phasebase,dtype=cp.float64)
    k=cp.float64(2*cp.pi/wavelength_m); out=cp.empty((len(Q),),dtype=cp.float64)
    effective_tile_q=min(tile_q,max(1,max_pairs//min(len(Pq),tile_p)))
    for qstart in range(0,len(Q),effective_tile_q):
        q=Q[qstart:qstart+effective_tile_q]; Ftotal=cp.zeros((len(q),),dtype=cp.complex128)
        for pstart in range(0,len(Pq),tile_p):
            pend=min(pstart+tile_p,len(Pq)); pp=Pq[pstart:pend]; nn=N[pstart:pend]
            aa=amp[pstart:pend]; ww=phasebase[pstart:pend]
            dv=q[:,None,:]-pp[None,:,:]; rr=cp.linalg.norm(dv,axis=2)
            ob=cp.abs(cp.einsum("qpi,pi->qp",dv/rr[:,:,None],nn))
            phs=cp.remainder(k*(ww[None,:]+rr),2*cp.pi)
            field=aa[None,:]*ob*cp.exp(1j*phs)/(wavelength_m*rr)
            Ftotal+=cp.sum(field,axis=1,dtype=cp.complex128)
        out[qstart:qstart+len(q)]=cp.abs(Ftotal)**2
    cp.cuda.get_current_stream().synchronize()
    return cp.asnumpy(out)
