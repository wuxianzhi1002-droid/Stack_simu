"""Render five Chinese engineering figures and test label/legend extents."""
from runtime_lock import OUT, CACHE, bootstrap, write_json
bootstrap()
import os
os.environ["MPLCONFIGDIR"] = str(CACHE.parent/"visnir_405_905_v2_matplotlib")
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.text import Text
import json
import numpy as np
import pandas as pd

plt.rcParams.update({"font.sans-serif":["Microsoft YaHei","SimHei","DejaVu Sans"],
                     "axes.unicode_minus":False,"grid.alpha":.22,"axes.grid":True,
                     "font.size":9,"legend.fontsize":8})
FIG=OUT/"figures"


def table(name):
    return pd.read_csv(OUT/name)


def json_file(name):
    with (OUT/name).open(encoding="utf-8") as stream:
        return json.load(stream)


def canvas(title,n=3):
    fig,axes=plt.subplots(1,n,figsize=(14,4.8),dpi=300,layout="constrained")
    fig.suptitle(title,fontsize=14)
    return fig,axes


def legend(ax,ncol=2):
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.23),ncol=ncol,frameon=False)


def save(fig, name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    decorations = []
    legend_children = set()
    legends = [ax.get_legend() for ax in fig.axes if ax.get_legend() is not None]
    for lg in legends:
        legend_children.update(lg.get_texts())
        decorations.append(("图例",lg.get_window_extent(renderer)))
    hidden_ticks=set()
    for ax in fig.axes:
        for axis in (ax.xaxis,ax.yaxis):
            painted=set(axis._update_ticks())
            for tick in (*axis.get_major_ticks(),*axis.get_minor_ticks()):
                if tick not in painted:
                    hidden_ticks.update((tick.label1,tick.label2))
    for artist in fig.findobj(Text):
        if (artist.get_visible() and artist.get_text() and artist not in legend_children
                and artist not in hidden_ticks):
            bounds=artist.get_window_extent(renderer)
            if bounds.width>0 and bounds.height>0:
                decorations.append((artist.get_text(),bounds))
    collisions=[]
    for i,(label,a) in enumerate(decorations):
        if a.x0 < -1 or a.y0 < -1 or a.x1 > fig.bbox.x1+1 or a.y1 > fig.bbox.y1+1:
            collisions.append([label,"图边界"])
        for other,b in decorations[i+1:]:
            if min(a.x1,b.x1)-max(a.x0,b.x0)>2 and min(a.y1,b.y1)-max(a.y0,b.y0)>2:
                collisions.append([label,other])
    fig.savefig(FIG/name,dpi=300)
    plt.close(fig)
    return {"file":name,"text_or_legend_count":len(decorations),"overlap":collisions}


def figure1():
    vals=json_file("m3_clearance_audit.json")
    new=vals[-1]
    fig,axs=canvas("405–905 nm 主机三维处方投影与凸包净空",2)
    ax=axs[0]
    c=new["centers"]
    for path in new["paths"]:
        xx,_,zz=np.array([c[k] for k in path]).T
        ax.plot(xx,zz,color="#327a8d",lw=1.3)
    for key in ("OAP2","BS","CompRF","PD","LP405"):
        x,y,z=c[key]
        ax.scatter(x,z,s=20)
    ax.axhline(0,color="#85405d",linestyle=":")
    ax.set(xlabel="全局 X（mm）",ylabel="全局 Z（mm）",title="三维追迹处方的 X–Z 投影")
    ax=axs[1]
    cats=["非共端光束","实体","光学实体–光束","镜座–光束","TO-18 两两"]
    for idx,rec in enumerate((vals[0],new)):
        distances=[x if x is not None else np.nan for x in rec["min_clearances_mm"].values()]
        ax.barh(np.arange(5)+idx*.32,distances,height=.30,label=("旧处方","当前处方")[idx])
    ax.axvline(2,linestyle=":",color="black",label="四主类门槛")
    ax.set(yticks=np.arange(5)+.16,yticklabels=cats,xlabel="最小下界（mm）",title="TO-18 单独列示")
    legend(ax,3)
    return save(fig,"fig1_三维处方与净空.png")


def figure2():
    im=table("m1_imaging_convergence.csv")
    im=im.query("variant=='opt_v1' and n_rays==60000")
    ef=table("m2_efficiency_vs_prior.csv").query("mirror_coat=='Ag' and NA==0.0125")
    fig,axs=canvas("两臂名义三维成像与各参考面通量",2)
    for (na,m),t in im.groupby(["NA","M"]):
        q=t.groupby("wavelength_nm")[["rmsA_um","rmsB_um"]].max().max(axis=1)
        axs[0].plot(q.index,q.values,marker=".",label=f"NA {na:g}，{m}×")
    axs[0].axvline(405,ls=":",c="black")
    axs[0].set(title="每区 60,000 光线 · 400 nm 为应力点",xlabel="波长（nm）",ylabel="最大点列 RMS（µm）")
    legend(axs[0],2)
    for key,name in [("eta_illum_kohler_pre_bs_diel","分束前折算"),("eta_illum_wafer_pre_filter_diel","晶圆面去长通"),("return_trans_eff_diel","返回面／晶圆面")]:
        axs[1].plot(ef.wavelength_nm,ef[key],marker=".",label=name)
    axs[1].set(title="保护银与介质分束 · 三维仿真估算",xlabel="波长（nm）",ylabel="各自参考面功率比")
    legend(axs[1],2)
    return save(fig,"fig2_名义成像与通量.png")


def figure3():
    spec=table("m2_spectrometer_channels.csv")
    order=table("m2_spectrometer_second_order.csv").query("core_idx==2")
    fig,axs=canvas("五芯光栅线型、色散和同窗二阶功率")
    for focus,band in spec.groupby("defocus_mm"):
        r=band.groupby("wavelength_nm").fwhm_nm
        axs[0].plot(r.mean(),label=f"焦面 {focus:+.1f} mm")
        axs[0].fill_between(r.mean().index,r.min(),r.max(),alpha=.13)
    axs[0].set(xlabel="波长（nm）",ylabel="FWHM（nm）",title="五芯均值与范围")
    legend(axs[0],2)
    for field,name in [("raw_power_ratio_blaze","标称闪耀"),("raw_power_ratio_conservative","二阶效率取一阶的 25%"),("lp550_suppressed_ratio_blaze","标称闪耀＋分段长通"),("lp550_suppressed_ratio_conservative","25% 代理＋分段长通")]:
        axs[1].semilogy(order.lambda_m1_nm,order[field],".-",label=name)
    axs[1].set(xlabel="一阶波长（nm）",ylabel="二阶／一阶同窗功率",title="中心芯 · 谱向 ±2 px、空间 24 px")
    legend(axs[1],2)
    with np.load(OUT/"spectrometer_response.npz",allow_pickle=False) as f:
        for i,w in ((0,406),(5,659),(9,898)):
            axs[2].plot(f["offsets_nm"],f["lsf"][1,2,i],label=f"{w} nm")
    axs[2].set(xlabel="相对已标定质心的波长（nm）",ylabel="线型密度（$\\mathrm{nm}^{-1}$）",title="中心芯 · 面积归一")
    legend(axs[2],3)
    return save(fig,"fig3_光栅线型与二阶.png")


def figure4():
    geo=table("m4_tolerance_mc.csv").query("NA==0.0125 and wavelength_nm==905")
    diff=table("m4_diffraction_crosstalk.csv").query("NA==0.0125 and M==1 and grid_n==1024")
    laser=table("m2_laser_combiner_summary.csv")
    fig,axs=canvas("装配公差、采样串扰与八线对准")
    order=("tight","medium","wide")
    tags=("紧档","中档","宽档")
    for m,block in geo.groupby("M"):
        q=block.groupby("tier").max_centroid_bias_um.quantile(.95)
        axs[0].plot(tags,q.loc[list(order)],".-",label=f"{m}×")
    axs[0].set(ylabel="五区最大质心偏移 Q95（µm）",title="905 nm · 100 个装配姿态")
    legend(axs[0])
    for tier,tag in zip(order,tags):
        t=diff[diff.case=="P95_"+tier].groupby("wavelength_nm")
        ln=axs[1].plot(t.self_collect.min(),label=f"{tag}自收")[0]
        axs[1].plot(t.max_adj_xt.max(),ls="--",color=ln.get_color(),label=f"{tag}串扰")
    axs[1].set(xlabel="波长（nm）",ylabel="几何点列与圆瞳卷积比例",title="逐波长第 95 顺位 · 1×")
    legend(axs[1],3)
    for name,b in laser.groupby("frontend"):
        axs[2].plot(tags,b.set_index("tier").loc[list(order)].inter_line_spread_p95_um,".-",label=name)
    axs[2].set(ylabel="最远线偏离八线均值 Q95（µm）",title="共同 OAP2 面 · 4:1 物方代理")
    legend(axs[2])
    return save(fig,"fig4_装调公差与串扰.png")


def figure5():
    ghost=table("m5_ghost_branches.csv").query("mode=='AR005'")
    pzt=table("m5_pzt_tip_tilt_demod.csv").query("NA==0.0125")
    fig,axs=canvas("鬼像、PMMA 差温和 PZT 步进")
    groups=[("补偿窗前面 1°","CompRF_front_1deg_wedge"),("补偿窗后面 1°","CompRF_rear_1deg_wedge")]
    vals=[ghost[ghost.branch==g].ghost_power_ratio.max() for _,g in groups]
    labels=[g for g,_ in groups]
    for tilt in (0,3):
        r=ghost[(ghost.M==24)&ghost.branch.str.startswith("B2_win")&(ghost.angle_or_wedge_deg==tilt)]
        labels.append(f"B2 窗 {tilt}°")
        vals.append(r.ghost_power_ratio.max() if len(r) else np.nan)
    axs[0].barh(labels,vals)
    axs[0].set(xlabel="对同臂单位反射信号的功率比",title="前后面分支最大值 · 0 表示未命中")
    for route,color in (("4b","tab:blue"),("5a","tab:orange")):
        src=OUT/f"pmma_thermal_sweep_{route}.csv"
        raw=pd.read_csv(src) if src.exists() else pd.concat([
            pd.read_csv(OUT/f"pmma_thermal_sweep_{route}_both_{sign:+d}.csv") for sign in (-1,1)])
        t=raw.query("mode=='both' and case=='nominal_30_10_40_40'").sort_values("dT_K")
        axs[1].plot(t.dT_K,t.film_nm,".",color=color,label=route)
    axs[1].set_yscale("symlog",linthresh=.15)
    axs[1].axhline(.5,ls=":",color="black",label="0.5 nm")
    axs[1].axhline(5,ls="--",color="black",label="5 nm")
    axs[1].set(xlabel="RF 相对补偿窗的温差（K）",ylabel="最大膜厚误差（nm）",title="4L PMMA · 两项温度效应同施")
    legend(axs[1],2)
    for scheme,t in pzt.groupby("scheme"):
        tag={"grating_6step":"光栅共用六步","laser_4step":"激光逐线四步","laser_shared32":"激光共享 32 步"}.get(scheme,scheme)
        axs[2].plot(t.groupby("peak_tilt_urad").spurious_tilt_norm_urad.max(),".-",label=tag)
    axs[2].set(xlabel="步进偏摆峰值（µrad）",ylabel="解调伪倾角（µrad）",title="三维追迹与逐步相位解调代理")
    legend(axs[2])
    return save(fig,"fig5_鬼像差温与偏摆.png")


if __name__=="__main__":
    FIG.mkdir(parents=True,exist_ok=True)
    checks=[render() for render in (figure1,figure2,figure3,figure4,figure5)]
    write_json(OUT/"figure_layout_checks.json",checks)
    if any(item["overlap"] for item in checks):
        raise SystemExit(1)
