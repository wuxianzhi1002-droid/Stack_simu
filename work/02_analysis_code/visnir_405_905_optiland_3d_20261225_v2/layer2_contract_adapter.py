"""Stage B calibrated complex observation with optomechanical perturbations."""
from runtime_lock import OUT, bootstrap
bootstrap()
import json
import numpy as np
from stage_models import (
    PRIMARY, INPUTS_DIR, WAVELENGTHS, _segments, _gauss_edges, _chebyshev_basis,
    load_csv_calibration_tables, design_matrix, opd_nominal, optical_model, pb,
)
from config_and_base import n_fs7980, dn_dt_fs7980_ppm_per_k


def load_contract():
    with (OUT/"optical_transfer_contract_405_905_v2.json").open(encoding="utf-8") as stream:
        schema = json.load(stream)
    if schema["schema"] != "405-905/v2":
        raise ValueError(schema["schema"])
    with np.load(OUT/"optical_transfer_contract_405_905_v2.npz",allow_pickle=False) as archive:
        arrays = dict(archive)
    assert arrays["lsf_density_5x10x401"].shape == (5,10,401)
    assert np.max(abs(np.trapz(arrays["lsf_density_5x10x401"], arrays["offsets_nm"],axis=-1)-1)) < 1e-12
    assert arrays["H_valid"].all() and arrays["lsf_valid"].all()
    assert np.array_equal(np.sort(arrays["roi_to_core_map"]),np.arange(5))
    return arrays


class SpectralResponse:
    """Calibrated five-ROI, step-resolved forward operator with optional added optical perturbations."""

    def __init__(self, route, cross_cal_e, contract=None, *, real=False, rowwise_projection=False):
        self.route = route
        self.design = "4b_K10" if route=="4b" else "5a_K8_margin"
        self.w = WAVELENGTHS[self.design]
        self.dd = opd_nominal(self.w, route)
        demod = np.linalg.pinv(design_matrix(self.w,self.dd))
        self.demod = demod[:,1]+1j*demod[:,2]
        self.cal = np.asarray(cross_cal_e,float)
        self.contract = contract
        self.real = real
        self.rowwise_projection = rowwise_projection
        self.tables = tbl = load_csv_calibration_tables(str(INPUTS_DIR.resolve()))
        self.blocks = {}
        self.centers = contract["roi_centers_mm"] if real else np.array([[0,0],[-.25,0],[.25,0],[0,-.25],[0,.25]])
        order,step,cheb,self.harmonics = PRIMARY
        extras = [445.,447.,449.] if real and route=="4b" else []
        self.source_waves = np.r_[self.w,extras]
        self.power = np.ones((5,len(self.w)),complex)
        if real:
            band = np.searchsorted(contract["W18_nm"],self.w)
            m = int(route=="5a")
            a,b = contract["H_A"][0,m][:,band],contract["H_B"][0,m][:,band]
            cross = a*b.conj()
            self.power = cross/abs(cross)

        all_nodes = []
        node_count = 0
        for k,center in enumerate(self.source_waves):
            is_order = k>=len(self.w)
            span = 6.0 if route=="5a" else (1. if real else .95)
            if is_order:
                span = .5
            edges = _segments(center,span)
            panels = []
            mass = np.zeros(5)
            effective = np.zeros(5)
            for lo,hi in zip(edges[:-1],edges[1:]):
                x,wg = _gauss_edges(lo,hi,order,step)
                nodes,basis = _chebyshev_basis(lo,hi,cheb,x)
                off = x-center
                lp = np.clip(tbl["lp"](x),0,1)
                if route=="5a":
                    profile = np.maximum(0,tbl["s5_src"](off))*np.clip(tbl["s5_paths"][f"path_5a_nm_{int(center)}"](off),0,1)
                elif is_order:
                    wlong = 2*center
                    port = np.searchsorted(self.w,wlong)
                    # Second-order wavelength support is half of the same spatial profile.
                    profile = 2*self._lsf(port,2*off)
                elif real:
                    profile = self._lsf(k,off)
                else:
                    profile = np.maximum(0,tbl["lsf_4b"](off))
                source = np.broadcast_to(profile*lp*wg,(5,len(x)))
                weighted = source*pb.detector(x,"II")[0]
                mass += source.sum(axis=1)
                effective += weighted.sum(axis=1)
                panel_slice = slice(node_count,node_count+cheb)
                node_count += cheb
                all_nodes.append(nodes)
                panels.append((panel_slice,x,weighted,basis))
            self.blocks[k] = panels,mass,effective/mass
        self.lam=np.concatenate(all_nodes)
        self.model=optical_model(self.lam)
        self.nominal=self.operator()

    def _lsf(self, port, offsets):
        c = self.contract
        return np.stack([np.interp(offsets,c["offsets_nm"],c["lsf_density_5x10x401"][r,port],left=0,right=0)
                         for r in c["roi_to_core_map"]])

    def operator(self, *, delta_air=0., delta_etalon=0., tip_urad=0., tip_axis=0, shared=False, mix=None):
        """Construct quadrature projections. All offsets are independent signed inputs."""
        n = len(self.w)
        con = self.contract
        terms = []
        order_mode = mix.removesuffix("_only") if mix is not None else None
        power_scale = [self.blocks[k][2] for k in range(n)]
        for k,center in enumerate(self.source_waves):
            if k>=n and order_mode not in ("raw","lp550"):
                continue
            panels,mass,resp = self.blocks[k]
            if k<n and self.route=="5a":
                targets = np.flatnonzero(self.tables["ext_5a"][:,k])
            else:
                targets = (k if k<n else int(np.searchsorted(self.w,2*center)),)
            panel_physics={}
            for sl,x,_,_ in panels:
                dn = dn_dt_fs7980_ppm_per_k(x)*1e-6
                n_fs = n_fs7980(x)
                cte = .55e-6
                opd_air = 6.e6*((n_fs+dn*delta_air-1)*(1+cte*delta_air)-(n_fs-1))
                ph = np.exp(4j*np.pi*3.e6*(pb.glass_ii(x)+pb.glass_ii_dn_dt(x)*delta_etalon)
                            *(1+cte*delta_etalon)/x)
                ar = self.tables["ar_re"](x)+1j*self.tables["ar_im"](x)
                harmonics = np.vstack([ar/ph/.995,*((1-abs(ar)**2)/.995*(-ar*ph)**h
                                                    for h in range(self.harmonics))])
                panel_physics[sl.start]=opd_air,harmonics
            for j in targets:
                if k<n:
                    coupling = (self.tables["ext_5a"][j,k]*self.cal[:,k]/resp/self.cal[:,j]
                                if self.route=="5a" else 1/resp)
                    transfer = np.diag(coupling).astype(complex)
                    if mix in ("spatial","raw","lp550") and self.route=="4b":
                        order_map = con["roi_to_core_map"]
                        a = con["spatial_10x5x5"][k][np.ix_(order_map,order_map)].copy()
                        np.fill_diagonal(a,0)
                        flux = self.cal[:,k]/power_scale[k]
                        transfer += a*(flux[:,None]/self.cal[:,j])*resp[:,None]
                else:
                    pair=np.where(con["order_pairs_nm"][:,1]==center)[0][0]
                    a=con["order_"+order_mode][pair,0]
                    indices=con["roi_to_core_map"]
                    transfer = a[np.ix_(indices,indices)].astype(complex)
                    # Geometry is relative to same-port first order; apply detector responsivity ratio.
                    transfer *= (resp[:,None]/np.asarray(power_scale[j])[None,:])
                if mix=="m4" and (self.real and k<n and j==k and self.w[k] in con["m4_waves_nm"]):
                    wi = int(np.searchsorted(con["m4_waves_nm"],self.w[k]))
                    matrix = con["m4_joint"][0,int(self.route=="5a"),0,wi].copy()
                    np.fill_diagonal(matrix,0)
                    transfer += matrix
                real_parts,imag_parts=[],[]
                for sl,x,weights,basis in panels:
                    opd_air,harmonics=panel_physics[sl.start]
                    frac = (np.arange(6)/5 if self.route=="4b" else
                            (j*4+np.arange(4))/31 if shared else np.arange(4)/3)
                    tip = 2*self.centers[:,tip_axis,None]*tip_urad*frac
                    if self.real and tip_urad:
                        scheme = "grating_6step" if self.route=="4b" else ("laser_shared32" if shared else "laser_4step")
                        trace = con["pzt_trace_values"]
                        mask = ((con["pzt_trace_scheme"]==scheme)&(con["pzt_trace_axis"]=="XY"[tip_axis])
                                &(trace[:,0]==.0125)&(trace[:,1]==self.w[j]))
                        src,base = (trace[mask&(trace[:,2]==peak),6] for peak in (abs(tip_urad),0.))
                        if len(src)==5*len(frac) and len(base)==len(src):
                            tip = (src-base).reshape(len(frac),5).T*np.sign(tip_urad)
                    weighted=(weights/mass[:,None])[:,None,:]
                    if not tip_urad and not self.rowwise_projection:
                        step_phase=np.exp(-2j*np.pi*(self.dd[j,:,None]-opd_air)/x[None,:])
                        synth=harmonics[:,None,:]*step_phase[None,:,:]
                        left=np.einsum("s,hsx->hx",self.demod[j],synth.real)
                        right=-np.einsum("s,hsx->hx",self.demod[j],synth.imag)
                        # Laser responses share their spectral density across the five fibers.
                        w_use=weighted[:1] if self.route=="5a" else weighted
                        coef_re=(left[None,:,:]*w_use)@basis
                        coef_im=(right[None,:,:]*w_use)@basis
                        ph=self.power[:,k,None,None] if k<n else np.ones((5,1,1))
                        real_parts.append(coef_re*ph.real+coef_im*ph.imag)
                        imag_parts.append(coef_im*ph.real-coef_re*ph.imag)
                    else:
                        step_phase=np.exp(-2j*np.pi*(self.dd[j][None,:,None]+tip[:,:,None]-opd_air)/x[None,None,:])
                        synth=harmonics[None,:,None,:]*step_phase[:,None,:,:]
                        if k<n:
                            synth *= self.power[:,k,None,None,None]
                        left=np.einsum("s,rhsx->rhx",self.demod[j],synth.real)*weighted
                        right=-np.einsum("s,rhsx->rhx",self.demod[j],synth.imag)*weighted
                        real_parts.append(left@basis)
                        imag_parts.append(right@basis)
                channel_slice = slice(panels[0][0].start,panels[-1][0].stop)
                terms.append((j,channel_slice,np.concatenate(real_parts,axis=-1),
                              np.concatenate(imag_parts,axis=-1),transfer))
        return terms

    def evaluate(self,p,operator=None):
        z = self.model.evaluate_complex(p[:7])
        ref = np.exp(-4j*np.pi*1.e3*p[7]/self.lam)
        fields = np.empty((5,self.harmonics+1,len(self.lam)),complex)
        fields[:,0] = ref
        for h in range(1,self.harmonics+1):
            fields[:,h] = fields[:,h-1]*z
        out = np.zeros((5,len(self.w)),complex)
        for j,sl,re,im,transfer in (self.nominal if operator is None else operator):
            f = fields[:,:,sl]
            out[:,j] += np.einsum("rhq,rhq->r",f.real,re)@transfer + np.einsum("rhq,rhq->r",f.imag,im)@transfer
        return out
