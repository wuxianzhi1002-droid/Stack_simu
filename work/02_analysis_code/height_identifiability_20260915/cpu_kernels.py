"""Float64/complex128 CPU batching, exactly the same fixed-grid TMM and ILS.

The ILS is evaluated at the two grid nodes needed by each reported pixel,
rather than materializing unused convolved grid nodes. The Gaussian stencil,
physical grid, truncation, photon weighting and interpolation are unchanged.
No coarse-grid/no-ILS approximation; closure is required before use.
"""
import cmath,math
import numpy as np
from numba import njit,prange,set_num_threads

@njit(inline='always')
def adm(n,t):
    c=cmath.sqrt(1-(t/n)**2)
    if c.real<0:c=-c
    return n/c,n*c

@njit(inline='always')
def combine(r,qa,qb,phase):
    a=(qa-qb)/(qa+qb);z=r*cmath.exp(1j*phase)
    return (a+z)/(1+a*z)

@njit(inline='always')
def avg_gap(b,a,F,k,center,span):
    z=-a*b*cmath.exp(1j*k*center);v=k*span/2
    if abs(v)<1e-8:s=z/(1-z)
    else:s=(cmath.log(1-z*cmath.exp(-1j*v))-cmath.log(1-z*cmath.exp(1j*v)))/(2j*v)
    return 1-F*(1+2*s.real)

@njit(parallel=True,cache=True)
def raw_batch(ps,w,n0,alpha,stage):
    out=np.empty((len(ps),len(w)),np.float64)
    tangent=5.8284*math.sin(alpha*math.pi/180)
    ca=math.sqrt(1-tangent*tangent);qa=1/ca
    qr=5.8284/math.cos(alpha*math.pi/180);a0=(qr-qa)/(qr+qa)
    for b in prange(len(ps)):
        p=ps[b]
        for i in range(len(w)):
            nh=n0[2,i];np_=n0[3,i];ns=n0[4,i];nt=n0[5,i];nc=n0[6,i]
            if stage>0:
                nh=nh.real*(1+p[5])+1j*nh.imag
                np_=np_.real*(1+p[6])+1j*np_.imag*(1+p[9])
                ns=ns.real*(1+p[7])+1j*ns.imag
                nt=nt.real*(1+p[8])+1j*nt.imag
                nc=nc.real*(1+p[10])+1j*nc.imag*(1+p[11])
            ni=cmath.sqrt((nh*nh+np_*np_)/2)
            qh,ch=adm(nh,tangent);qi,ci=adm(ni,tangent);qp,cp=adm(np_,tangent)
            qs,cs=adm(ns,tangent);qt,ct=adm(nt,tangent);qc,cc=adm(nc,tangent)
            k=4*math.pi/w[i]
            r=(qt-qc)/(qt+qc)
            r=combine(r,qs,qt,k*ct*p[4])
            r=combine(r,qp,qs,k*cs*p[3])
            r=combine(r,qi,qp,k*cp*(p[2]-p[12]/2))
            r=combine(r,qh,qi,k*ci*p[12])
            r=combine(r,qa,qh,k*ch*(p[1]-p[12]/2))
            if stage<2:
                z=r*cmath.exp(1j*k*ca*p[0]);amp=(a0+z)/(1+a0*z);out[b,i]=abs(amp)**2
            else:
                a=a0*(1+p[23]);B=abs(r)**2;F=(1-a*a)*(1-B)/(1-a*a*B)
                slope=math.tan(p[18]*math.pi/180)
                xc=p[19]+p[24]*(w[i]-400)/200
                center=p[0]+p[22]+1000*xc*slope;span=1000*p[20]*slope
                left=avg_gap(r,a,F,k*ca,center-span/4,span/2)
                right=avg_gap(r,a,F,k*ca,center+span/4,span/2)
                out[b,i]=.5*(1-p[21])*left+.5*(1+p[21])*right
    return out

@njit(parallel=True,cache=True)
def response_batch(raw,ps,reported,shapes,weight,kernel,grid_start,step,exposure):
    out=np.empty((len(ps),len(reported)),np.float64);rad=len(kernel)//2;n=len(weight)
    for b in prange(len(ps)):
        for j in range(len(reported)):
            w=reported[j]
            error=ps[b,13]+ps[b,14]*1e-6*(w-400)
            for k in range(3):error+=ps[b,15+k]*shapes[k,j]
            pos=(w-error-grid_start)/step;left=int(math.floor(pos));alpha=pos-left
            y0=0.;y1=0.;r0=0.;r1=0.
            for k in range(len(kernel)):
                i0=min(max(left+k-rad,0),n-1);i1=min(max(left+1+k-rad,0),n-1)
                v0=kernel[k]*weight[i0];v1=kernel[k]*weight[i1]
                y0+=v0*raw[b,i0];y1+=v1*raw[b,i1];r0+=v0;r1+=v1
            out[b,j]=exposure*(y0+alpha*(y1-y0))/(r0+alpha*(r1-r0))
    return out

def configure(threads):set_num_threads(threads)

def predict(model,values,stage):
    ps=np.atleast_2d(np.asarray(values,dtype=np.float64))
    code={'structure':0,'material_axis':1,'geometry':2}[stage]
    sig=model.formal.ils_sigma_nm/model.step
    radius=int(model.formal.ils_truncate_sigma*sig+.5)
    x=np.arange(-radius,radius+1,dtype=np.float64);kernel=np.exp(-.5*x*x/(sig*sig));kernel/=kernel.sum()
    raw=raw_batch(ps,model.formal.internal_nm,model.formal.n_matrix,model.alpha,code)
    return response_batch(raw,ps,model.axis,np.asarray(model.shapes),np.asarray(model.weight),kernel,
                          model.low_internal,model.step,model.formal.exposure_ratio)
