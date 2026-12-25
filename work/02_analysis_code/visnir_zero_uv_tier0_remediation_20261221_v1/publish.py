"""Build four archival figures, populate report tables, and verify product hashes."""
from common import *
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def figures(summary, cases, design):
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 120, "savefig.dpi": 300})
    target = OUT / "figures"
    target.mkdir(exist_ok=True)
    colors=["#2166ac","#d6604d","#1b7837"]
    variants = ("linear_inverse_lambda","freeze_material_carrier","freeze_PZT","RF_on",
                "linear_freeze_material_PZT")
    r1 = table(OUT/"r1_error_propagation.csv")
    fig, axs = plt.subplots(1,2,figsize=(9.0,3.5),layout="constrained")
    x=np.arange(len(variants))
    for j,(prefix,label) in enumerate((("VisNIR","Vis–NIR"),("PureNIR","Pure NIR"))):
        sel = {r["change"]:r for r in r1 if r["design"].startswith(prefix)}
        axs[0].bar(x+(j-.5)*.33,[float(sel[v]["peak_complex"]) for v in variants],.32,color=colors[j],label=label)
        axs[1].bar(x+(j-.5)*.33,[abs(float(sel[v]["delta_L0_nm"])) for v in variants],.32,color=colors[j],label=label)
    for ax in axs:
        ax.set_xticks(x, ["Linear\n1/λ","Frozen\ndispersion","Frozen\nPZT","RF on","Joint"])
        ax.set_yscale("log")
        ax.grid(axis="y",alpha=.2)
    axs[0].set_ylabel("Peak complex-observation change")
    axs[1].set_ylabel("Propagated center-gap error (nm)")
    axs[0].legend(frameon=False)
    fig.savefig(target/"fig1_counterfactuals.png")
    plt.close(fig)

    keys=list(design)
    fig, axs=plt.subplots(2,1,figsize=(8.8,6.5),height_ratios=[1.65,1.],layout="constrained")
    for j,key in enumerate(keys):
        d=design[key]
        c=colors[0 if key.startswith("4b") else 1]
        axs[0].scatter(d["wavelengths_nm"],np.full(len(d["wavelengths_nm"]),j),color=c,s=24)
        axs[1].bar(j,d["worst_min_eig"],color=c)
    axs[0].set_yticks(range(len(keys)),keys)
    axs[0].set_xlabel("Nominal channel center (nm)")
    axs[0].invert_yaxis()
    axs[0].grid(axis="x",alpha=.2)
    axs[1].set_xticks(range(len(keys)),keys,rotation=37,ha="right",rotation_mode="anchor")
    axs[1].set_yscale("log")
    axs[1].set_ylabel("Worst-recipe minimum eigenvalue")
    fig.savefig(target/"fig2_wavelength_design.png")
    plt.close(fig)

    tkeys=list(dict.fromkeys(r["design"] for r in summary))
    fig, axs=plt.subplots(1,2,figsize=(9.6,4.0),layout="constrained")
    for ix,key in enumerate(tkeys):
        for j,gate in enumerate("ABC"):
            t=[r for r in cases if r["design"]==key and r["gate"]==gate]
            for ax,m in zip(axs,("max_roi_nm","component_rms")):
                vals=np.maximum([float(r[m]) for r in t],1e-15)
                ax.scatter(ix+(j-1)*.24+np.linspace(-.04,.04,len(t)),vals,
                           color=colors[j],label="T0-"+gate if ix==0 else None,s=14,alpha=.8)
    for ax,y,lbl in zip(axs,(.001,1e-8),("Maximum five-ROI error (nm)","Complex residual component RMS")):
        ax.axhline(y,color=".35",ls="--",lw=1)
        ax.set_yscale("log")
        ax.set_xticks(range(len(tkeys)),tkeys,rotation=33,ha="right",rotation_mode="anchor")
        ax.set_ylabel(lbl)
        ax.grid(axis="y",alpha=.2)
    axs[0].legend(frameon=False,ncol=3,loc="upper left")
    fig.savefig(target/"fig3_tier0_cases.png")
    plt.close(fig)

    f=table(OUT/"etalon_coherence.csv")
    fig,ax=plt.subplots(figsize=(6.1,3.6),layout="constrained")
    u=np.arange(3)
    for i,w in enumerate((898.,905.)):
        rows=[r for r in f if float(r["wavelength_nm"])==w]
        ax.bar(u+(i-.5)*.34,[float(r["coherence"]) for r in rows],.32,color=colors[i],label=f"{w:g} nm")
    ax.set_xticks(u,["Gaussian","Lorentzian","Flat top"])
    ax.set_yscale("log")
    ax.set_ylabel("RF first-return coherence magnitude")
    ax.set_title("3 mm window, 0.20 nm FWHM")
    ax.legend(frameon=False)
    ax.grid(axis="y",alpha=.2)
    fig.savefig(target/"fig4_etalon_lineshapes.png")
    plt.close(fig)
    for png in target.glob("*.png"):
        with Image.open(png) as im:
            assert all(abs(d-300)<.02 for d in im.info["dpi"])
            im.verify()


def fmt(x):
    return f"{float(x):.4g}"


def inject(doc, name, payload):
    a,b=f"<!-- {name}:start -->",f"<!-- {name}:end -->"
    i,j=doc.index(a),doc.index(b)
    return doc[:i+len(a)] + "\n\n" + payload.rstrip() + "\n\n" + doc[j:]


def publication():
    summary=read_json(OUT/"t0_review_summary.json")
    cases=table(OUT/"t0_review_cases.csv")
    d=read_json(OUT/"designs.json")
    trim=read_json(OUT/"physical_power_sensitivity.json")
    integ=table(OUT/"integration_summary.csv")
    figures(summary,cases,d)
    doc=REPORT.read_text(encoding="utf-8")
    by_gate={g:[r for r in summary if r["gate"]==g] for g in "ABC"}
    notes=[]
    for gate,rs in by_gate.items():
        notes.append(f"T0-{gate} 达到闭合阈值 {sum(r['closure'] for r in rs)}/{sum(r['n'] for r in rs)}")
    findings="- "+ "，".join(notes)+"。各架构和配方的失败均保留在第 4 节。"
    doc=inject(doc,"core",findings)
    designs=["| 配置 | 波长（nm） | 最坏配方最小特征值 | 可行子集数 | 固定池最优分数 | 固定池原最优重评分 |","|---|---|---:|---:|---:|---:|"]
    for key,r in d.items():
        designs.append(f"| {key} | {' / '.join(f'{x:g}' for x in r['wavelengths_nm'])} | {fmt(r['worst_min_eig'])} | {r.get('valid','—')} | {fmt(r['fixed_pool_score']) if 'valid' in r else '—'} | {fmt(r['fixed_pool_choice_rescored']) if 'valid' in r else '—'} |")
    designs+=["","| 5a 配置 | 合束效率，模型功率 | 合束效率，目录额定功率或代理 | 样品面亚 400 nm 功率占比，目录权重 |",
               "|---|---:|---:|---:|"]
    for key,r in trim.items():
        if key.startswith("5a"):
            designs.append(f"| {key} | {100*d[key]['5a-C']['source_weighted_combiner_eff']:.2f}% | {100*r['weighted_combiner_eff']:.2f}% | {fmt(r['below_400_fraction'])} |")
    designs.append("")
    designs.append("以 405–900 nm 平坦源带宽归一、公共六步采集时，4b 原 K10 和 K8 的 Fisher 分数分别为 "
                   f"{fmt(trim['4b_K10']['worst_min_eig'])} 和 {fmt(trim['4b_K8']['worst_min_eig'])}。"
                   f"同一敏感性口径重选 K10 为 {' / '.join(f'{x:g}' for x in trim['4b_K10_flat_reselected']['wavelengths_nm'])} nm"
                   f"，分数 {fmt(trim['4b_K10_flat_reselected']['worst_min_eig'])}。")
    doc=inject(doc,"r2","\n".join(designs))
    cols=("delta_gap_nm","beta_x_edge_nm","beta_y_edge_nm","max_roi_nm","delta_arm_nm","delta_PMMA_nm",
          "delta_PSS_nm","delta_SOC_nm","delta_TiO2_nm","component_rms","max_channel_complex","max_parameter_nm")
    rows=["| 配置 | 门禁 | 达到闭合阈值 | TRF 接受 | DE 预算用尽 | 最大八参误差（nm） | 最大五区域误差（nm） | 最大加权 RMS | 最大通道复残差 |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summary:
        rows.append(f"| {r['design']} | {r['gate']} | {r['closure']}/{r['n']} | {r['final_accepted']}/{r['n']} | {r['de_budget_exhausted']}/{r['n']} | "+
                    " | ".join(fmt(r[k+"_max"]) for k in ("max_parameter_nm","max_roi_nm","component_rms","max_channel_complex"))+" |")
    rows+=["","| T0-C 配置 | 中心 | x 边缘 | y 边缘 | 五区域 | 参考臂 | PMMA | PSS | SOC | TiO₂ |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in by_gate["C"]:
        rows.append(f"| {r['design']} | "+" | ".join(fmt(r[k+"_max"]) for k in cols[:9])+" |")
    rows.append("")
    rows.append("网格两倍加密最大复观测变化为 "+fmt(max(float(r["refinement_max_r"]) for r in integ))+
                "，名义解调矩阵最大条件数为 "+fmt(max(float(r["max_condition"]) for r in integ))+"。")
    audit=read_json(OUT/"numerical_audit.json")
    rows.append(f"波长域和波数域功率积分的最大相对差为 {fmt(audit['max_power_domain_rel_error'])}，光子积分的最大相对差为 {fmt(audit['max_photon_domain_rel_error'])}。响应度与光子/QE 计数的最大相对差为 {fmt(audit['max_qe_versus_responsivity_rel_error'])}。")
    diagnostic=read_json(OUT/"nominal_kernel_truth_summary.json")
    for item in diagnostic["failed_same_model_cases"]:
        rows.append(f"同模未闭合样本 {item['key']}，最终拟合 RMS 为 {fmt(item['fit_rms'])}，"
                    f"评分端代入真值的同一名义核 RMS 为 {fmt(item['truth_rms'])}，"
                    f"中心偏差 {fmt(item['center_error_nm'])} nm，"
                    + ("记录为搜索或参数估计误差。" if item["disposition"]=="search_or_parameter_error"
                       else "记录为模型或积分一致性差异。"))
    doc=inject(doc,"r3","\n".join(rows))
    REPORT.write_text(doc,encoding="utf-8")


def seal():
    freeze("after")
    inputs=read_json(OUT/"scientific_frozen_inputs.json")
    p=OUT/"manifest_sha256.json"
    paths=[q for d in (HERE,OUT) for q in d.rglob("*") if q.is_file() and q != p]+[REPORT]
    assert not any("__pycache__" in q.parts or q.suffix==".pyc" for q in paths)
    assert sum(q.suffix==".png" for q in paths)==4
    for py in HERE.glob("*.py"):
        compile(py.read_bytes(),str(py),"exec")
    files={q.relative_to(ROOT).as_posix():file_sha256(q) for q in sorted(paths)}
    atomic_json(p,dict(algorithm="SHA-256",file_count=len(files),files=files,
                       scientific_unchanged=inputs["scientific_equal"],shared_wiki_unchanged=inputs["shared_equal"]))
    on_disk=read_json(p)["files"]
    assert files=={k:file_sha256(ROOT/k) for k in on_disk}
    print(f"{len(files)} products verified; manifest SHA-256 {file_sha256(p)}",flush=True)


if __name__=="__main__":
    if "--seal-only" not in sys.argv:
        publication()
    seal()
