"""Sensitivity to a flat broadband source and catalog-rated CW output points."""
from common import *
from design import Subsets, source_density, LASER_MW, broadband
from scipy.integrate import simpson

# Wavelength examples with rated powers in mW. Other points retain the explicit design proxy.
CATALOG_MW = {405:50., 413:50., 445:50., 450:50., 488:50., 515:10., 520:50.,
              638:30., 660:50., 685:40., 808:50., 830:500., 850:50., 905:300.}


class FlatBroadband(Subsets):
    def currents(self, idx, fixed=None):
        if fixed is not None:
            return super().currents(idx, fixed)
        w = self.grid[idx]
        observed_bw = .2 * np.sqrt(np.pi/(4*np.log(2)))
        source = longpass(w) * observed_bw
        full = np.trapz(np.mean(self.a+self.b,axis=0),x=self.grid)
        factor = self.total / full
        a,b,c = (arr[:,idx]*(source*factor) for arr in (self.a,self.b,self.cross))
        dc = a*self.baseline[:,:,idx]+b
        frames = (dc[...,None]+np.abs(c[...,None])*self.mod[:,:,idx])*self.resp[idx,None]
        return w, frames, np.abs(c)*self.resp[idx], 1./6., source


def run():
    designs = read_json(OUT/"designs.json")
    broad = FlatBroadband(np.arange(405,901),"4b")
    summary = {}
    for key in ("4b_K8","4b_K10","4b_same8"):
        idx = np.searchsorted(broad.grid,designs[key]["wavelengths_nm"])
        summary[key] = broad.metrics(idx,detail=True)
    for k in (8,10):
        summary[f"4b_K{k}_flat_reselected"] = broadband(broad,k)
    for key,item in designs.items():
        if key[:2] != "5a":
            continue
        w = np.array(item["wavelengths_nm"])
        rows = item["5a-C"]["paths"]
        powers=np.array([CATALOG_MW.get(int(x),LASER_MW[int(x)]) for x in w])
        eff=np.array([r["combiner_eff"] for r in rows])
        transmission=np.array([r["sample_eff"] for r in rows])
        sub=np.array([r["sample_sub400_fraction"] for r in rows])
        summary[key]=dict(wavelengths_nm=w.tolist(),catalog_or_proxy_mW=powers.tolist(),
                          weighted_combiner_eff=float(powers@eff/powers.sum()),
                          weighted_sample_eff=float(powers@transmission/powers.sum()),
                          estimated_sample_mW_per_serial_slot=float(np.mean(powers*transmission)),
                          below_400_fraction=float((powers*transmission)@sub/(powers@transmission)))
    atomic_json(OUT/"physical_power_sensitivity.json",summary)
    rows = []
    x = np.linspace(350., 950., 240001)
    below = x <= 400.
    for center in (400., 405., 410., 413., 420.):
        for profile in ("Gaussian", "multimode"):
            s = source_density(x-center,profile)*longpass(x)
            rows.append(dict(center_nm=center,profile=profile,passed_power=simpson(s,x=x),
                             sub400_fraction=simpson(s[below],x=x[below])/simpson(s,x=x)))
    write_csv(OUT/"shortwave_center_sensitivity.csv",rows)


if __name__ == "__main__":
    run()
