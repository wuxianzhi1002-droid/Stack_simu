"""Reproduce the synthetic BARC coefficient construction; no product data are fitted."""
from physics import BARC_EPS_INF, BARC_OSC, np
from scipy.optimize import least_squares


def main():
    wave=np.linspace(248,606,180)
    energy=1239.841984/wave
    desired=np.interp(wave,[248,275,325,375,400,450,500,600],[.27,.30,.29,.25,.21,.045,.02,.01])

    def objective(coefficients):
        f,e0,gamma=np.reshape(coefficients[1:],(-1,3)).T
        index=np.sqrt(coefficients[0]+np.sum(
            f[:,None]/(e0[:,None]**2-energy**2-1j*gamma[:,None]*energy),axis=0))
        return np.r_[2*(index.real-np.clip(index.real,1.65,1.75))*(wave<=400),
                     (index.real-1.70)*.05,index.imag-desired]

    for n in (2,3,4,5):
        initial=[2.5]+np.array([np.ones(n)*.9,np.linspace(3.5,5.5,n),np.ones(n)*.6]).T.ravel().tolist()
        fit=least_squares(objective,initial,bounds=([1]+[0,2.8,.08]*n,[5]+[15,11,4]*n),max_nfev=700)
        print(n,'oscillators: cost',fit.cost,'coefficients',np.round(fit.x,7))
    expected=np.r_[BARC_EPS_INF,BARC_OSC.ravel()]
    if not np.allclose(fit.x,expected,rtol=0,atol=2e-7):
        raise ValueError('Published five-oscillator coefficients do not match this fit')


if __name__=='__main__':
    main()
