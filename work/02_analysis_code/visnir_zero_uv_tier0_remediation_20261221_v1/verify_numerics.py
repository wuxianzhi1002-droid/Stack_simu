"""Independent audit of sealed observations and numerical normalization."""
from common import *

FIELDS = {"wave_nm", "r_hat", "sigma_r", "frames_e", "opd_nom_nm", "cross_cal_e"}


def audit():
    plan=read_json(OUT/"plan.json")
    seal=read_json(OUT/"observation_seal.json")
    assert file_sha256(OUT/"plan.json")==seal["plan"]
    margins=[]
    numerical=[]
    channels=0
    for key,spec in plan.items():
        base=OUT/"observations"
        q=base/f"{key}.npz"
        i=base/f"{key}_integration.json"
        assert file_sha256(q)==seal["observations"][key]["observation"]
        assert file_sha256(i)==seal["observations"][key]["integration"]
        with np.load(q,allow_pickle=False) as f:
            assert set(f.files)==FIELDS
            assert all(np.all(np.isfinite(f[k])) for k in f.files)
            w=f["wave_nm"]
            assert np.min(w)>=405 and np.max(w)<=(900 if spec["route"]=="4b" else 905)
            if spec["route"]=="5a":
                margins.append(float(np.min(np.diff(w))))
                assert margins[-1]>=15
            assert np.min(f["frames_e"])>=0 and np.min(f["cross_cal_e"])>0
            x=design_matrix(w,f["opd_nom_nm"])
            v=np.einsum("kdf,rkf->rkd",np.linalg.pinv(x),f["frames_e"]/f["cross_cal_e"][...,None])
            assert np.max(np.abs(f["r_hat"]-v[...,1]-1j*v[...,2]))<1e-12
        d=read_json(i)
        for s in d["spectral"]:
            channels += 1
            lam=s["power_lambda"]
            nu=s["power_wavenumber"]
            ph=s["photon_lambda"]
            phd=s["photon_wavenumber"]
            eps=abs(s["response_A_W"]-s["response_from_photons_A_W"])/s["response_A_W"]
            numerical.append((abs(lam-1),abs(nu/lam-1),abs(phd/ph-1),eps,
                              d["refinement_max_r"],max(d["demod_condition_numbers"])))
    assert len(plan)==144
    maxes=np.asarray(numerical).max(axis=0)
    assert np.max(maxes[:4])<1.e-8
    assert maxes[4]<1.e-8
    result=dict(observations=len(plan),spectral_channels=channels,min_5a_spacing_nm=min(margins),
                max_power_lambda_normalization_error=maxes[0], max_power_domain_rel_error=maxes[1],
                max_photon_domain_rel_error=maxes[2], max_qe_versus_responsivity_rel_error=maxes[3],
                max_frame_grid_refinement_complex=maxes[4], max_demod_condition=maxes[5])
    atomic_json(OUT/"numerical_audit.json",result)
    print(result)


if __name__=="__main__":
    audit()
