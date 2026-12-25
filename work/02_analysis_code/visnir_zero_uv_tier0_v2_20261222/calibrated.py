"""Independent composite Gauss–Legendre projection of the complex RF series."""
from public import *
from scipy.special import roots_legendre

# (Legendre order, maximum panel nm, Chebyshev points, RF harmonic terms)
PRIMARY=(56,.04,28,11)
REFINE=(72,.03,36,13)


def segments(w,span,edge):
    extra=np.r_[pb.SI_W,edge+np.array([-10,-5,-2,0,2,8])]
    if span>1:
        extra=np.r_[extra,w+np.array([-5,-4,-3,-2,-1,-.42,0,.42,1,2,3,4,5])]
    inside=extra[(extra>w-span)&(extra<w+span)]
    pts=np.unique(np.r_[w-span,inside,w+span])
    # Enforce sub-panel width <= 0.32 nm within +/-1.0 nm of channel center so 28-pt
    # Chebyshev interpolation resolves multi-bounce cavity fringes at 405-905 nm to ~1e-13.
    out=[pts[0]]
    for a,b in zip(pts[:-1],pts[1:]):
        mid=0.5*(a+b)
        max_w=0.32 if abs(mid-w)<=1.05 else 1.05
        n_sub=max(1,int(np.ceil((b-a)/max_w)))
        if n_sub>1:
            out.extend(np.linspace(a,b,n_sub+1)[1:])
        else:
            out.append(b)
    return np.unique(np.asarray(out,float))


def gauss_edges(a,b,order,step):
    u,v=roots_legendre(order)
    edges=np.linspace(a,b,1+max(1,int(np.ceil((b-a)/step))))
    d=np.diff(edges)/2
    x=((edges[1:]+edges[:-1])[:,None]/2+d[:,None]*u).ravel()
    wt=(d[:,None]*v).ravel()
    return x,wt


def interpolation(a,b,n,x):
    k=np.arange(n)
    t=np.cos(np.pi*k/(n-1))
    nodes=(a+b)/2+(b-a)/2*t
    weights=(-1.)**k
    weights[[0,-1]]*=.5
    d=(np.asarray(x)[:,None]-(a+b)/2)*(2/(b-a))-t
    same=np.abs(d)<8*np.finfo(float).eps
    ratio=np.divide(weights,d,out=np.zeros_like(d),where=~same)
    normal=ratio/ratio.sum(axis=1,keepdims=True)
    hit=np.any(same,axis=1)
    normal[hit]=same[hit]
    return nodes,normal


class Response:
    def __init__(self,w,route,cal,rf,cross_cal,accuracy=PRIMARY,archival=False):
        self.w=np.asarray(w)
        self.route=route
        self.rf=rf
        n,panel,q,h=accuracy
        self.nterms=h if rf else 1
        dd=opd(w,route)
        decomp=np.linalg.pinv(design_matrix(w,dd))
        d=decomp[:,1,:]+1j*decomp[:,2,:]
        c=arm_powers(w,route)[2]
        dt=1/(6 if route=="4b" else 4*len(w))
        ratio=c[:,:,None]*dt/Q_E / cross_cal[:,None,:]
        matrix=spill_matrix(len(w),route,cal["extra"],cal["pert"])
        nodes,rproj,iproj=[],[],[]
        for k in range(len(w)):
            center,span,edge=band(w,route,k,cal)
            ed=segments(center,span,edge)
            blocks=[]
            mass=0.
            eff=0.
            for a,b in zip(ed[:-1],ed[1:]):
                x,gl=gauss_edges(a,b,n,panel)
                s=absolute_density(x,w,route,k,cal,edge)*gl
                detector=pb.detector(x,"II")[0]
                samples,basis=interpolation(a,b,q,x)
                mass+=s.sum()
                eff+=(s*detector).sum()
                blocks.append((x,s*detector,samples,basis))
            active=np.flatnonzero(matrix[:,k])
            for x,wt,samples,basis in blocks:
                nodes.append(samples)
                mat=np.zeros((self.nterms+int(rf),5,len(w),q),complex)
                mat_i=np.zeros_like(mat)
                pzt=np.exp(-2j*np.pi*dd[active,:,None]/x)
                if rf:
                    r=coating(x,cal["ar"],cal["pert"])
                    phase=np.exp(4j*np.pi*3e6*pb.glass_ii(x)/x)
                    trans=(1-abs(r)**2)/.995
                    harmonics=np.vstack([r/phase/.995, *(trans*(-r*phase)**j for j in range(self.nterms))])
                else:
                    harmonics=np.ones((1,len(x)),complex)
                for j,test in enumerate(active):
                    hphase=harmonics[:,None,:]*pzt[j]*wt
                    c_re=((d[test] @ hphase.real) @ basis)/(eff if archival else mass)
                    c_im=-((d[test] @ hphase.imag) @ basis)/(eff if archival else mass)
                    port=1. if archival else matrix[test,k]*ratio[:,k,test][None,:,None]
                    mat[:,:,test,:]=c_re[:,None,:]*port
                    mat_i[:,:,test,:]=c_im[:,None,:]*port
                rproj.append(mat)
                iproj.append(mat_i)
        self.lam=np.concatenate(nodes)
        self.model=optical(self.lam)
        self.er=np.ascontiguousarray(np.concatenate(rproj,axis=-1))
        self.ei=np.ascontiguousarray(np.concatenate(iproj,axis=-1))

    def evaluate(self,p):
        z=self.model.evaluate_complex(p[:7])
        ref=np.exp(-4j*np.pi*1e3*p[-1]/self.lam)
        fields=np.empty((self.nterms+int(self.rf),*z.shape),complex)
        if self.rf:
            fields[0]=ref
        fields[int(self.rf)]=z*ref
        for i in range(int(self.rf)+1,len(fields)):
            fields[i]=fields[i-1]*z
        return np.einsum("nrq,nrkq->rk",fields.real,self.er)+np.einsum("nrq,nrkq->rk",fields.imag,self.ei)
