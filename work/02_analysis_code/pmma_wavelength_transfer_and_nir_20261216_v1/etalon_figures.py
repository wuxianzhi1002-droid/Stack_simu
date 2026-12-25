"""Check Gaussian RF-window etalon suppression, numerical quadrature and figures."""
from itertools import product
import os
from pathlib import Path

from pmma_baseline import OUT, NOMINAL, Model, group_index, window_reflection, base, detector, tabulation, nk
from freeze import read, save
from designs import csv_table, SIOPT, ROBUST
from lineshape_and_forward_v3 import lineshape_quadrature_grid
import numpy as np

def etalon():
    rows=[]
    wavelengths=[250,400,600,700,900,1000,1050,1200,1400,1530,1650,1700]
    for material, center, width in product(("I","II"),wavelengths,(.05,.20,.35,.50)):
        ng=float(group_index(float(center),material))
        group_opd=6e6*ng
        lc=2*np.sqrt(np.log(2))*center**2/(np.pi*width)
        def integrate(refine):
            wave,w=lineshape_quadrature_grid(center,width,max_opd_nm=group_opd*2,grid_refine=refine)
            r=Model(wave,material=material).evaluate_complex(NOMINAL)
            t=window_reflection(wave,r,material=material)/.995
            n=base.c79_refractive_index(wave) if material=="I" else __import__("pmma_baseline").glass_ii(wave)
            fft=np.trapz(np.exp(-4j*np.pi*n*3e6/wave)*w,wave)
            diff=np.trapz((t-r)*w,wave,axis=1)
            return fft,diff,len(wave)
        a=integrate(1)
        b=integrate(2)
        error=max(abs(b[0]-a[0]),max(abs(b[1]-a[1])))
        rows.append({"material":material,"wavelength_nm":center,"fwhm_nm":width,"ng":ng,
                     "rf_group_roundtrip_mm":group_opd/1e6,"fsr_nm":center**2/group_opd,
                     "coherence_1e_mm":lc/1e6,"gaussian_linear_gamma":float(np.exp(-(group_opd/lc)**2)),
                     "quadrature_bare_gamma":float(abs(b[0])),"direct_top_amplitude":float(np.sqrt(.005)*abs(b[0])/.995),
                     "rf_minus_no_rf_complex_max":float(max(abs(b[1]))),"refinement_error_abs":float(error),
                     "refine1_nodes":a[2],"refine2_nodes":b[2]})
    csv_table(OUT/"b_etalon.csv",rows)
    save(OUT/"b_etalon_summary.json",{
        "max_refinement_error":max(r["refinement_error_abs"] for r in rows),
        "max_rf_group_roundtrip_mm":max(r["rf_group_roundtrip_mm"] for r in rows),
        "min_rf_group_roundtrip_mm":min(r["rf_group_roundtrip_mm"] for r in rows),
        "by_material_width":{
            f"{m}_{w:g}":max((r for r in rows if r["material"]==m and r["fwhm_nm"]==w),
                             key=lambda r:r["rf_minus_no_rf_complex_max"])
            for m,w in product(("I","II"),(.05,.20,.35,.50))}})
    print("Etalon integrated:",len(rows), "max refinement error",max(r["refinement_error_abs"] for r in rows),flush=True)

def figures():
    import csv
    mplconfig=OUT/"plot_runtime"
    mplconfig.mkdir(exist_ok=True)
    os.environ["MPLCONFIGDIR"]=str(mplconfig)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size":10,"figure.facecolor":"white","axes.spines.top":False,"axes.spines.right":False})
    a=read(OUT/"design_a.json")
    summary=read(OUT/"m0.json")
    fig,axes=plt.subplots(1,2,figsize=(11,4.6),layout="constrained")
    for i,(key,data) in enumerate(summary.items()):
        if key=="archived_HSQ_operating_point":
            continue
        axes[0].scatter(data["quadrature"]["wavelengths_nm"],np.full(10,i),marker="|",s=220)
        axes[1].plot(np.arange(4),data["frozen_definition"]["crlb_1sigma"][3:7],"o-",label=key.replace("_"," "))
    axes[0].set_yticks(range(4),["Frozen HSQ","PMMA on frozen set","PMMA D-opt","PMMA E-opt"])
    axes[0].set(xlabel="Wavelength (nm)",title="Selected wavelength sets")
    axes[1].set_xticks(range(4),["HSQ / PMMA","PSS","SOC","TiO₂"])
    axes[1].set(yscale="log",ylabel="CRLB 1σ (nm)",title="Same frozen noise and scaling")
    axes[1].legend(fontsize=8)
    fig.savefig(OUT/"fig1_m0_controls.png",dpi=320)
    plt.close(fig)
    with (OUT/"a1_directed_transfer.csv").open(encoding="utf-8-sig") as source:
        transfer=list(csv.DictReader(source))
    fig,axes=plt.subplots(2,2,figsize=(9.2,8.3),layout="constrained")
    for col,criterion in enumerate(("D","E")):
        selected=[r for r in transfer if r["criterion"]==criterion]
        for row,metric in enumerate(("kappa_ratio","sigma_ratio_PSS_nm")):
            matrix=np.array([float(r[metric]) if r[metric] else np.nan for r in selected]).reshape(6,6)
            ax=axes[row,col]; rendered=ax.imshow(np.log10(matrix),cmap="coolwarm",vmin=-.65,vmax=.65)
            ax.set_xticks(range(6),range(1,7)); ax.set_yticks(range(6),range(1,7))
            ax.set(xlabel="Target recipe",ylabel="Source recipe",title=f"{criterion}-opt · "+("Condition ratio" if row==0 else "PSS 1σ ratio"))
            for i,j in product(range(6),repeat=2):
                ax.text(j,i,f"{matrix[i,j]:.2f}",ha="center",va="center",fontsize=8)
    fig.colorbar(rendered,ax=axes,shrink=.8,label="log₁₀(ratio)")
    fig.savefig(OUT/"fig2_a1_transfer.png",dpi=320)
    plt.close(fig)

    with (OUT/"b_etalon.csv").open(encoding="utf-8-sig") as source:
        erows=list(csv.DictReader(source))
    fig,axes=plt.subplots(1,2,figsize=(11.2,4.5),layout="constrained")
    wave=np.arange(250.,1701.)
    for mat,style in (("I","--"),("II","-")):
        for col,component in enumerate(("real","imag")):
            n=getattr(nk("cu_johnson.yml",wave),component) if mat=="II" else np.full(len(wave),[1.1,2.5][col])
            ax=axes[0]
            ax.plot(wave,n,style,label=f"{mat}: Cu {'n' if col==0 else 'k'}")
    for width in (.05,.20,.35,.50):
        sub=[r for r in erows if r["material"]=="II" and float(r["fwhm_nm"])==width]
        axes[1].semilogy([float(r["wavelength_nm"]) for r in sub],
                         [max(float(r["rf_minus_no_rf_complex_max"]),1e-16) for r in sub],"o-",label=f"{width:g} nm")
    axes[0].set(xlabel="Wavelength (nm)",ylabel="Optical constant",title="Copper optical constants")
    axes[1].set(xlabel="Wavelength (nm)",ylabel="Maximum RF-induced complex amplitude",title="3 mm RF window, Gaussian bandpass")
    for ax in axes:
        ax.legend(fontsize=8)
    fig.savefig(OUT/"fig3_material_etalon.png",dpi=320)
    plt.close(fig)

    results_b=OUT/"blind_b/summary.json"
    results_a=OUT/"blind_a2/summary.json"
    if not results_b.exists() or not results_a.exists():
        return
    b=read(results_b); a=read(results_a)
    fig, axes=plt.subplots(2,1,figsize=(11,8.7),layout="constrained",height_ratios=(2,1))
    cross=[r for r in b if r["cohort"]=="cross"]
    tags=list(dict.fromkeys(r["config"] for r in cross))
    for i,regime in enumerate(("A01","A11")):
        rows=[next(r for r in cross if r["config"]==tag and r["regime"]==regime) for tag in tags]
        points=np.arange(len(tags))+(i-.5)*.36
        color=("tab:blue","tab:orange")[i]
        axes[0].bar(points,[100*r["films_lt_2_rate"] for r in rows],width=.35,alpha=.65,color=color,
                    label=f"{regime} · four films")
        axes[0].plot(points,[100*r["films_and_geometry_lt_2_rate"] for r in rows],"s",mfc="white",
                     mec=color,ms=4,label=f"{regime} · films + geometry")
    axes[0].set_xticks(range(len(tags)),[k.replace("B_","").replace("_"," ") for k in tags],rotation=32,ha="right")
    axes[0].set(ylabel="Pass / 24 (%)",title="B · 2 nm film threshold and 1 nm five-region geometry gate",ylim=(-4,105))
    for i,regime in enumerate(("A01","A11")):
        vals=[]
        for tag in (SIOPT,ROBUST):
            row=next(r for r in a if r["config"]==tag and r["regime"]==regime)
            vals.extend([row[m+"_rate"]*100 for m in ("geometry_pass","films_lt_1","films_lt_1.5","films_lt_2")])
        axes[1].bar(np.arange(8)+(i-.5)*.36,vals,width=.35,label=regime)
    axes[1].set_xticks(range(8),["Geom","1","1.5","2"]*2)
    axes[1].text(1.5,97,"Nominal D",ha="center")
    axes[1].text(5.5,97,"Worst-recipe E",ha="center")
    axes[1].set(ylabel="Pass / 24 (%)",xlabel="Film threshold (nm) or geometry gate",title="A2 · paired blind cohort",ylim=(0,108))
    for ax in axes:
        ax.legend(fontsize=8,loc="upper right")
    fig.savefig(OUT/"fig4_blind_passes.png",dpi=320)
    plt.close(fig)

if __name__=="__main__":
    import sys
    {"etalon":etalon,"figures":figures}[sys.argv[1]]()

