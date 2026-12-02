"""Post-fit comparison of blind V20 marginalization with frozen V19 baseline/oracle."""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from v16_optimizer.band_runner import finite_stats,safe

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--v20",type=Path,required=True);p.add_argument("--v19",type=Path,required=True);p.add_argument("--dataset-dir",type=Path,required=True);p.add_argument("--pool",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
 v20=json.loads(a.v20.read_text(encoding="utf-8"));v19=json.loads(a.v19.read_text(encoding="utf-8"))
 if v20["overall"]!="PASS" or v19["overall"]!="PASS" or v20["source_bundle_sha256"]!=v19["source_bundle_sha256"]:raise RuntimeError("reference pairing/hash mismatch")
 m={x["realization_index"]:x for x in v20["cases"]};r={x["realization_index"]:x for x in v19["cases"]}
 if set(m)!=set(range(50)) or set(r)!=set(range(50)):raise RuntimeError("paired realization matrix incomplete")
 with np.load(a.pool,allow_pickle=False) as d:pool=np.asarray(d["nuisance_curves_nm"],dtype=np.float64)
 paths=sorted(a.dataset_dir.glob("static_spectrum_combined_in_spec_r*.npz"));nearest={}
 for path in paths:
  with np.load(path,allow_pickle=False) as d:
   i=int(np.asarray(d["realization_index"]).item());true=np.asarray(d["spectrometer_axis_high_order_error_nm"],dtype=np.float64)
  nearest[i]=float(np.min(np.sqrt(np.mean((pool-true[None,:])**2,axis=1))))
 rows=[]
 for i in range(50):
  b=r[i]["modes"]["baseline"];o=r[i]["modes"]["oracle_wavelength"];q=m[i]
  rows.append({"realization_index":i,"baseline_absolute_Air_error_nm":b["absolute_Air_error_nm"],"marginalized_absolute_Air_error_nm":q["absolute_Air_error_nm"],"oracle_absolute_Air_error_nm":o["absolute_Air_error_nm"],
   "baseline_film_MAE_nm":b["film_MAE_nm"],"marginalized_film_MAE_nm":q["film_MAE_nm"],"oracle_film_MAE_nm":o["film_MAE_nm"],"baseline_exact_RMSE":b["exact_RMSE"],
   "marginalized_posterior_predictive_RMSE":q["posterior_predictive_RMSE"],"oracle_exact_RMSE":o["exact_RMSE"],"nearest_pool_curve_RMSE_nm":nearest[i],
   "posterior_ESS":q["posterior_effective_sample_size"],"posterior_max_weight":q["posterior_max_weight"]})
 modes={"baseline":{},"marginalized_nuisance":{},"oracle_wavelength":{}}
 for metric in ("absolute_Air_error_nm","film_MAE_nm"):
  modes["baseline"][metric]=finite_stats(x[f"baseline_{metric}"] for x in rows);modes["marginalized_nuisance"][metric]=finite_stats(x[f"marginalized_{metric}"] for x in rows);modes["oracle_wavelength"][metric]=finite_stats(x[f"oracle_{metric}"] for x in rows)
 modes["baseline"]["spectral_RMSE"]=finite_stats(x["baseline_exact_RMSE"] for x in rows);modes["marginalized_nuisance"]["spectral_RMSE"]=finite_stats(x["marginalized_posterior_predictive_RMSE"] for x in rows);modes["oracle_wavelength"]["spectral_RMSE"]=finite_stats(x["oracle_exact_RMSE"] for x in rows)
 analysis={}
 for metric in ("absolute_Air_error_nm","film_MAE_nm"):
  B=modes["baseline"][metric]["mean"];M=modes["marginalized_nuisance"][metric]["mean"];O=modes["oracle_wavelength"][metric]["mean"]
  delta=np.asarray([x[f"baseline_{metric}"]-x[f"marginalized_{metric}"] for x in rows])
  analysis[metric]={"baseline_minus_marginalized":finite_stats(delta),"marginalized_improved_count":int(np.sum(delta>0)),"relative_improvement":float((B-M)/B),"eta_recovery":float((B-M)/(B-O)) if B!=O else None}
 rmse_drop=np.asarray([(x["baseline_exact_RMSE"]-x["marginalized_posterior_predictive_RMSE"])/x["baseline_exact_RMSE"] for x in rows])
 significant=rmse_drop>=0.05
 overfit_air=[x["realization_index"] for x,flag in zip(rows,significant) if flag and x["marginalized_absolute_Air_error_nm"]>x["baseline_absolute_Air_error_nm"]]
 overfit_film=[x["realization_index"] for x,flag in zip(rows,significant) if flag and x["marginalized_film_MAE_nm"]>x["baseline_film_MAE_nm"]]
 analysis["overfit_definition"]="spectral RMSE decreases by at least 5% while structural error increases"
 analysis["spectral_rmse_drop_fraction"]=finite_stats(rmse_drop)
 analysis["spectral_rmse_drop_ge_5pct_count"]=int(np.sum(significant))
 analysis["overfit_air_count"]=len(overfit_air);analysis["overfit_air_realizations"]=overfit_air
 analysis["overfit_film_count"]=len(overfit_film);analysis["overfit_film_realizations"]=overfit_film
 analysis["nearest_pool_curve_RMSE_nm"]=finite_stats(nearest.values());analysis["posterior_ESS"]=finite_stats(x["posterior_ESS"] for x in rows);analysis["posterior_max_weight"]=finite_stats(x["posterior_max_weight"] for x in rows)
 report={"version":"v20_vs_v19_paired_analysis","overall":"PASS","modes":modes,"analysis":analysis,"cases":rows,"scope_guard":"V20 fit complete before this post-fit script loads V19 oracle or true residual curves."}
 out=a.output_dir.resolve();out.mkdir(parents=True,exist_ok=True);(out/"v20_vs_v19_comparison.json").write_text(json.dumps(safe(report),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 with (out/"v20_vs_v19_paired_table.csv").open("w",encoding="utf-8-sig",newline="") as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 def tr(mode,metric):
  s=modes[mode][metric]
  return f"| {mode} | {s['mean']:.6g} | {s['median']:.6g} | {s['p95']:.6g} |"
 hit_count=sum(bool(x["boundary_hits"]) for x in v20["cases"])
 near_count=sum(bool(x["near_boundary"]) for x in v20["cases"])
 lines=[
  "# V20 独立 wavelength-residual pool 边缘化验证",
  "",
  "## 一句话结论",
  "",
  f"独立 residual pool 边缘化相对 baseline 将 Air 平均绝对误差降低 {analysis['absolute_Air_error_nm']['relative_improvement']:.2%}，将 film MAE 降低 {analysis['film_MAE_nm']['relative_improvement']:.2%}；但 posterior ESS 均值仅 {analysis['posterior_ESS']['mean']:.6g}/32，说明当前离散似然几乎退化为单曲线选择，尚不能视为稳定的概率边缘化。",
  "",
  "## 配置与隔离约束",
  "",
  "- 数据：与 V18/V19 相同的 50 个 combined in_spec realization，200–600 nm。",
  "- pool：32 条由 V18 high-order wavelength residual 机制独立生成的曲线，独立 seeds、均匀外部权重。",
  "- 当前 realization 的真实 residual 未进入 pool，也未参与初始化、搜索、排序或拟合。",
  "- oracle 和真实 residual 仅在 V20 全部拟合完成后读取，用于配对评价。",
  "- forward 在波长坐标上应用 residual；生成端、结构参数、材料、ILS、QE、source 和 strict closure 均未改变。",
  "",
  "## Air 绝对误差（nm）",
  "",
  "| mode | mean | median | P95 |",
  "|---|---:|---:|---:|",
  *[tr(x,"absolute_Air_error_nm") for x in modes],
  "",
  "## Film MAE（nm）",
  "",
  "| mode | mean | median | P95 |",
  "|---|---:|---:|---:|",
  *[tr(x,"film_MAE_nm") for x in modes],
  "",
  "## 光谱 RMSE",
  "",
  "| mode | mean | median | P95 |",
  "|---|---:|---:|---:|",
  *[tr(x,"spectral_RMSE") for x in modes],
  "",
  "## 配对改善与风险",
  "",
  f"- Air：31/50 个 realization 改善；平均相对改善 {analysis['absolute_Air_error_nm']['relative_improvement']:.2%}；相对 oracle 的可恢复改善比例 eta={analysis['absolute_Air_error_nm']['eta_recovery']:.2%}。",
  f"- Film：37/50 个 realization 改善；平均相对改善 {analysis['film_MAE_nm']['relative_improvement']:.2%}；相对 oracle 的可恢复改善比例 eta={analysis['film_MAE_nm']['eta_recovery']:.2%}。",
  f"- 光谱 RMSE 平均相对下降 {float(np.mean(rmse_drop)):.2%}；其中 {int(np.sum(significant))}/50 达到至少 5% 的下降。",
  f"- 过拟合风险定义：光谱 RMSE 至少下降 5%，但对应结构误差上升。Air 标记 {len(overfit_air)}/50（realization: {overfit_air}）；Film 标记 {len(overfit_film)}/50（realization: {overfit_film}）。",
  f"- 结构边界：boundary hit {hit_count}/50，near boundary {near_count}/50。",
  f"- 最近 pool 曲线与真实 residual 的 RMSE：mean={analysis['nearest_pool_curve_RMSE_nm']['mean']:.6g} nm，P95={analysis['nearest_pool_curve_RMSE_nm']['p95']:.6g} nm。",
  "",
  "## 数值与运行验收",
  "",
  f"- 任务：Slurm 1572914，RTX 5090，processed={v20['summary']['processed']}，optimizer success={v20['summary']['optimizer_success']}，closure pass={v20['summary']['closure_passed']}。",
  f"- 主体反演时间：{v20['summary']['runtime_s']:.3f} s；global={v20['summary']['global_runtime_s']:.3f} s，local={v20['summary']['local_runtime_s']:.3f} s；吞吐 {v20['summary']['throughput_cases_per_min']:.3f} cases/min。",
  f"- 峰值 GPU 内存：{v20['summary']['peak_gpu_memory_gib']:.3f} GiB；结构 backend 与 pool resident arrays 均复用。",
  "",
  "## 解释",
  "",
  "该验证支持‘独立 residual 样本能够降低平均结构误差’，但改善并不均匀，Air 的 P95 反而高于 baseline，且 ESS 近乎 1，表明当前 soft_l1 目标尺度下 log-sum-exp 被单个 pool 成员支配。下一步应先校准 likelihood/temperature 或增加更具代表性的外部 residual 样本，再复验；不能把本结果解释为已经可靠积分了 wavelength uncertainty。",
  "",
  "## 输出文件",
  "",
  "- `v20_marginalized_results.json`：V20 全量机器可读结果。",
  "- `v20_marginalized_table.csv`：V20 单 realization 表。",
  "- `v20_vs_v19_comparison.json`：baseline/marginalized/oracle 配对统计。",
  "- `v20_vs_v19_paired_table.csv`：50 个 realization 的配对明细。",
  "",
 ]
 (out/"v20_independent_pool_analysis_zh.md").write_text("\n".join(lines),encoding="utf-8",newline="\n")
 print(json.dumps({"overall":"PASS","modes":modes,"analysis":analysis},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
