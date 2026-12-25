"""V1: sample-plane UV budgets and commercial CW catalog complement."""
from public import *
from itertools import combinations
from scipy.integrate import simpson
from design import Subsets, LASER_MW

COHERENT="https://www.coherent.com/resources/file/view/key/obis-family-ds"
OSRAM="https://look.ams-osram.com/m/3f42112f48699091/original/PLT5-520DB_P.pdf"
ROITHNER="https://www.roithner-laser.com/datasheets/ld_div/"
AERO="https://www.aerodiode.com/wp-content/uploads/2025/08/905-nm-laser-diode-model-1-300-mW-Datasheet.pdf"
SKU={
 413:("Coherent OBIS 413LX",410,420,50,None,COHERENT),
 445:("Coherent OBIS 445LX standard power bin",440,450,50,None,COHERENT),
 450:("Roithner SPL445-50-3",440,460,50,2.,"https://roithner-laser.com/datasheets/ld_fiber/spl445-50-3.pdf"),
 488:("Coherent OBIS 488LX",483,493,50,None,COHERENT),
 515:("ams OSRAM PLT5 520DB_P",510,530,10,1.,OSRAM),
 520:("candidate bin, ams OSRAM PLT5 520B family",515,530,50,None,"https://ams-osram.com/products/lasers/color-lasers-eel/osram-metal-can-to56-plt5-520b"),
 633:("Coherent OBIS 633LX",629,636,20,None,COHERENT),
 638:("Roithner RLT635-30MGS table",628,648,30,2.,ROITHNER+"rlt635-30mgs.pdf"),
 660:("Coherent OBIS 660LX",652,665,50,None,COHERENT),
 685:("Coherent OBIS 685LX",675,695,40,None,COHERENT),
 785:("Coherent OBIS 785LX",775,795,50,None,COHERENT),
 808:("Coherent OBIS 808LX",798,818,50,None,COHERENT),
 830:("Roithner S83500MG",820,840,500,None,ROITHNER+"s83500mg_rev1_0.pdf"),
 850:("Roithner RLT850-50MGS, supplier table typical 840",830,850,50,2.,ROITHNER+"rlt850-50mgs.pdf"),
 905:("AeroDIODE 905LD-1 SM/PM NI FP",902,908,300,1.,AERO)
}
GOOD_5A=np.array([413.,445.,488.,515.,638.,685.,808.,905.])


def integrate(x,profile):
    return simpson(profile,x=x)


def norm(x,profile):
    return profile/integrate(x,profile)


def light_grid():
    return np.round(np.linspace(200.,1100.,180001),9)


def source_4b(x,which):
    edges={"legacy350_950":(350,950),"span200_1100":(200,1100),"guard405_900":(405,900)}
    a,b=edges[which]
    return norm(x,np.where((x>a)&(x<b),1.,np.where((x==a)|(x==b),.5,0.)))


def laser_shape(x,nom,offset,shape):
    delta=x-nom-offset
    if shape=="multimode":
        return norm(x,power_density(delta,"5a",True,0))
    if shape=="gaussian":
        return norm(x,gaussian(delta,SIGMA))
    width=SKU[int(nom)][4] or 1.  # unspecified entries in the vendor-like stress shape use a stated 1 nm proxy
    return norm(x,.985*gaussian(delta,width/np.sqrt(8*np.log(2)))+.015*.0035/(np.pi*(delta*delta+.0035**2)))


def effective_laser(x,w,offset,shape,extinction):
    power=np.array([SKU[int(c)][3] for c in w],float)
    port=power/power.sum()
    mix=spill_matrix(len(w),"5a",extinction,0)
    route=[]
    for k,c in enumerate(w):
        source=laser_shape(x,c,offset,shape)
        route.append(source*path_transmission(w,k,x))
    # Slot weights: equal wall-time dwell; fixed per-line rated pre-combiner scaling.
    slot=np.sum(mix*port[None,:],axis=0)
    return np.einsum("k,kx->x",slot,np.stack(route))


def evaluate():
    x=light_grid()
    uv=x<=400.
    s_uv=norm(x,np.where(x<400.,1.,np.where(x==400.,.5,0.)))
    sparse={}
    for shift in (-5.,0.,5.):
        for shape in ("gaussian","multimode","catalog_wings"):
            for ext in (False,True):
                sparse[(shift,shape,ext)]=effective_laser(x,GOOD_5A,shift,shape,ext)
    ref=source_4b(x,"legacy350_950")
    a0=lp(x,400,4)*ref
    a0_exact=integrate(x[uv],a0[uv])/integrate(x,a0)
    archived=read_json(V1_OUT/"broadband_sample_band.json")["flat_350_to_950_longpass_only_sub400"]
    rows=[]
    spectra=[]
    for route,data in [
        ("4b", [(k,0.,False,source_4b(x,k)) for k in ("legacy350_950","span200_1100","guard405_900")]),
        ("5a", [(shape,s,e,value) for (s,shape,e),value in sparse.items()])]:
        for src,shift,ext,s in data:
            for edge in (400,405,408):
                for od in (4,5):
                    for blue in (0.,-1.):
                        trans=lp(x,edge+blue,od) if edge!=400 or blue==0 else lp(x-blue,edge,od)
                        denom=integrate(x,trans*s)
                        filtered_uv=integrate(x[uv],(trans*s)[uv])
                        inband_uv=integrate(x[uv],(trans*s_uv)[uv])
                        for stray_name,pre,bypass in (("clean",0.,0.),("engineering",1e-3,3e-5),("bypass_stress",1e-3,3e-4)):
                            numer=filtered_uv+pre*inband_uv+bypass
                            total=denom+pre*inband_uv+bypass
                            ratio=numer/total
                            rows.append(dict(route=route,source=src,center_shift_nm=shift,extinction=ext,
                                             edge_nm=edge,edge_blue_shift_nm=blue,od=od,stray=stray_name,
                                             uv_W=numer*MEASUREMENT_REF_W,total_W=total*MEASUREMENT_REF_W,
                                             uv_ratio=ratio,meets=bool(ratio<1e-4),
                                             max_bypass_W_positive_margin=max(0.,(1e-4*(denom+pre*inband_uv)-(filtered_uv+pre*inband_uv))/(1-1e-4))*MEASUREMENT_REF_W))
                        if src in ("legacy350_950","multimode") and shift==0. and blue==0. and od==5 and (ext or route=="4b"):
                            spectra.append((f"{route}_edge{edge}",trans*s*MEASUREMENT_REF_W))
    summary={"legacy_ratio_200_1100":a0_exact,"prior_v1_ratio":archived,
             "threshold":1e-4,"pre_filter_reference_W":MEASUREMENT_REF_W,
             "reference_plane":"sample before reflection; W is conditional on normalized 1 mW incident before filter and combiner.",
             "min_qualified_modeled_pair":{},"worst_by_edge":[]}
    for route in ROUTES:
        for miss in ("clean","engineering","bypass_stress"):
            worst=[]
            for edge in (400,405,408):
                for od in (4,5):
                    eligible=[r for r in rows if r["route"]==route and r["edge_nm"]==edge and r["od"]==od and r["stray"]==miss]
                    mr=max(eligible,key=lambda r:r["uv_ratio"])
                    worst.append(mr)
            summary["worst_by_edge"].extend(worst)
            good=[(r["edge_nm"],r["od"]) for r in worst if r["meets"]]
            summary["min_qualified_modeled_pair"][f"{route}_{miss}"]=list(min(good)) if good else None
    write_csv(OUT/"uv_budget_200_1100.csv",rows)
    write_csv(OUT/"sample_plane_spectra.csv",[{**{"wavelength_nm":float(x[i])},
                                              **{label:float(f[i]) for label,f in spectra}} for i in range(0,len(x),20)])
    atomic_json(OUT/"uv_budget_summary.json",summary)


def opt():
    rows=[]
    for center,raw in SKU.items():
        name,a,b,p,w,url=raw
        rows.append(dict(design_center_nm=center,sku=name,manufacturer_min_nm=a,manufacturer_max_nm=b,
                         output_mW_design_bin=p,manufacturer_FWHM_nm=w if w is not None else "",
                         source=url,excluded=center==850))
        LASER_MW[center]=p
    write_csv(OUT/"cw_sku_evidence.csv",rows)
    w=np.array([k for k in SKU if k!=850],float)
    model=Subsets(w,"5a")
    low=np.array([SKU[int(k)][1] for k in w]); hi=np.array([SKU[int(k)][2] for k in w])
    def use(idx,kind):
        nominal=w[list(idx)]
        if np.any(np.diff(nominal)<15): return False
        if kind=="nominal":
            return True
        if kind=="plusminus_5":
            return bool(np.min(np.diff(nominal)-10.)>=15)
        return bool(np.min(low[list(idx[1:])]-hi[list(idx[:-1])])>=15)
    exhaustive=[]
    for kind in ("nominal","plusminus_5","catalog_intervals"):
        for k in (8,10):
            rows=[]
            for v in combinations(range(len(w)),k):
                if use(v,kind):
                    score=model.metrics(np.array(v))["worst_min_eig"]
                    rows.append((score,v))
            winner=model.metrics(np.array(max(rows)[1]),detail=True) if rows else None
            exhaustive.append(dict(policy=kind,k=k,feasible=len(rows),best=winner))
    supported=[]
    for k in range(len(w),1,-1):
        supported=[v for v in combinations(range(len(w)),k) if use(v,"catalog_intervals")]
        if supported: break
    ix=np.searchsorted(w,GOOD_5A)
    gaps=low[ix[1:]]-hi[ix[:-1]]
    atomic_json(OUT/"cw_reoptimized.json",dict(summary=exhaustive,removed_SKU=SKU[850][0],
                supplier_max_k=k, supplier_max_k_feasible=len(supported),
                rlt850_typical_nm=840,rlt850_fwhm_nm=2,rlt850_vs830_typical_spacing_nm=10,
                a_v1_K10_score=34866.33094115745,
                margin8=dict(wavelengths_nm=GOOD_5A.tolist(),supplier_pairwise_min_gaps_nm=gaps.tolist(),
                             score=model.metrics(ix)["worst_min_eig"],qualifies_nominal=True,qualifies_supplier=bool(np.min(gaps)>=15))))
    print([(r["policy"],r["k"],r["feasible"],None if r["best"] is None else r["best"]["worst_min_eig"]) for r in exhaustive],flush=True)


def shared():
    criteria={
      "8/10_and_Wilson":("8/10","86.2","72.25"),
      "UVA_and_400":("UVA","400 nm"),
      "PureNIR_and_BARC_single_factor":("58.3%","单因子"),
      "GH_and_fixed_pool":("4.42e-10","固定池"),
      "DE_and_ROI":("de_success=False","0/24"),
    }
    evidence={}
    for p in REGISTRY:
        lines=(ROOT/p).read_text(encoding="utf-8").splitlines()
        evidence[p]={"criteria":{name:[i+1 for i,l in enumerate(lines) if all(x.lower() in l.lower() for x in terms)]
                                for name,terms in criteria.items()},
                     "a_v1_link":[i+1 for i,l in enumerate(lines) if "VisNIR_ZeroUV_Tier0_Remediation_20261221_v1" in l]}
    atomic_json(OUT/"shared_correction_evidence.json",evidence)


if __name__=="__main__":
    evaluate()
    opt()
    shared()
