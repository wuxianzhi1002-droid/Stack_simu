"""Verify recorded data and write the v2 report."""
from __future__ import annotations

import collections
import csv
import datetime as dt
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from PIL import Image
from scipy.stats import binomtest

from observe_stage_b import _load_hardware_inputs, smooth_lp_405_od5
from stage_b_config import (
    FIG_DIR, FIT_DIR, HERE, INPUTS_DIR, NPZ_WHITELIST_FIELDS, OBS_DIR, OUT, REPORT_PATH,
    ROOT, VAULT_DIR, atomic_bytes, atomic_json, design_matrix, file_sha256, read_json,
    rel_posix, snapshot_frozen_inputs, utc_now_iso, verify_file_sha256, wilson_ci_95,
)


def stamp(path):
    return dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def time_chain():
    events = []
    for name in ("pre_snapshot", "code_and_inputs_freeze", "truth_commitment_pre_obs"):
        t = stamp(OUT / f"{name}.json")
        events.append((name, t, t))
    for batch, suffix, score in (
        ("tier0", "_tier0", "scores_tier0_summary"), ("stageb", "", "role_isolation_and_tamper"),
    ):
        keys = read_json(OUT / f"plan_{batch}_public.json")
        times = [stamp(OBS_DIR / f"{key}.npz") for key in keys if (OBS_DIR / f"{key}.npz").exists()]
        events.append((f"{batch}_NPZ", min(times), max(times)))
        for path in (OUT / f"observation_seal{suffix}.json", FIT_DIR / f"fit_seal{suffix}.json",
                     OUT / f"{score}.json"):
            t = stamp(path)
            events.append((path.stem, t, t))
    t = stamp(OUT / "post_snapshot.json")
    events.append(("post_snapshot", t, t))
    assert all(a[2] <= b[1] for a, b in zip(events, events[1:])), events
    return events


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def observations():
    peak = collections.defaultdict(float)
    drift = collections.defaultdict(list)
    sat = collections.Counter()
    count = collections.Counter()
    statuses = collections.defaultdict(collections.Counter)
    maximum = {"demod": 0., "covariance": 0., "sigma_r": 0.}
    for batch in ("tier0", "stageb"):
        for key, spec in read_json(OUT / f"plan_{batch}_public.json").items():
            obs = OBS_DIR / f"{key}.npz"
            fit = FIT_DIR / f"{key}.json"
            private = VAULT_DIR / "realized_perturbations" / batch / f"{key}.npz"
            if not all(p.is_file() for p in (obs, fit, private)):
                continue
            count[batch] += 1
            f = read_json(fit)
            for protocol in ("A01", "P2p0"):
                if protocol in f:
                    r = f[protocol]
                    assert 1 <= len(r["top_3"]) <= 3
                    statuses[f"{batch}/{protocol}/TRF"][str(r["trf_status"])] += 1
                    statuses[f"{batch}/{protocol}/winner"][r["source"].split(":")[0]] += 1
            with np.load(obs, allow_pickle=False) as o, np.load(private, allow_pickle=False) as r:
                assert set(o.files) == NPZ_WHITELIST_FIELDS
                wave = o["wave_nm"]
                assert wave.min() >= 405. and wave.max() <= 905.
                pinv = np.linalg.pinv(design_matrix(wave, o["opd_nom_nm"]))
                c = np.einsum("kpm,ikm->ikp", pinv, o["frames_e"] / o["cross_cal_e"][..., None])
                maximum["demod"] = max(maximum["demod"], float(np.max(np.abs(c[..., 1] + 1j*c[..., 2] - o["r_hat"]))))
                assert r["speckle_delta_field"].shape == o["frames_e"].shape
                assert r["step_peak_e"].shape == r["step_peak_wavelength_nm"].shape == r["step_peak_full_well_utilization"].shape
                if batch == "tier0":
                    continue
                monitor = r["monitor_expected"]
                signal = r["signal_shot_mean_e"]
                var = (signal + (r["dark_e"] + r["read_noise_e"]**2 + r["quantization_variance_e2"])[:, None])/monitor**2
                var += signal**2 * r["monitor_variance"]/monitor**4
                assert np.array_equal(var, r["frame_variance_normalized_e2"]), key
                ac = pinv[:, 1:3]
                cov = np.einsum("kam,ikm,kbm->ikab", ac, var, ac) / o["cross_cal_e"][..., None, None]**2
                saved = r["covariance_real_imag"]
                assert np.allclose(cov, saved, rtol=2e-14, atol=1e-24), key
                maximum["covariance"] = max(maximum["covariance"], float(np.max(np.abs(cov - saved))))
                sigma = np.sqrt(np.trace(saved, axis1=-2, axis2=-1)/2)
                maximum["sigma_r"] = max(maximum["sigma_r"], float(np.max(np.abs(sigma - o["sigma_r"]))))
                if spec["route"] == "4b":
                    src = spec.get("source_4b", "EQ99X_LDLS")
                    peak[src] = max(peak[src], float(np.max(r["step_peak_full_well_utilization"])))
                    sat[src] += int(read_json(OBS_DIR / f"{key}.json")["saturation_failure"])
                if spec["module"] == "M4_Wavelength_Drift":
                    name = f"{spec['route']}/{spec['wl_drift_mode']}/{spec['wl_drift_pm']:g}"
                    dw = r["wavelength_drift_nm"] * 1000.
                    drift[name].append((float(dw.min()), float(dw.max())))
    assert maximum["demod"] <= 1e-15 and maximum["sigma_r"] == 0., maximum
    return {"counts": dict(count), "max_abs_diff": maximum, "TRF_and_winner": statuses,
            "peak": dict(peak), "saturation": dict(sat), "drift_actual_pm": {
                k: [min(v[0] for v in vs), max(v[1] for v in vs),
                    sum(max(abs(x), abs(y)) > float(k.split("/")[-1]) for x, y in vs)]
                for k, vs in drift.items()}}


def qth():
    hw = _load_hardware_inputs()
    prof = hw["hw_4b"]["source_profiles"]
    wave = np.array([406., 898.])
    lum = np.interp(wave, hw["w_src"], hw["sources"]["Halogen_QTH_3200K"])
    sample = lum * smooth_lp_405_od5(wave)
    with np.load(OBS_DIR / "M6_4b_src__4b_K10__Halogen_QTH_3200K__00.npz", allow_pickle=False) as o:
        assert np.array_equal(o["wave_nm"][[0, -1]], wave)
        e = o["cross_cal_e"][0, [0, -1]]
    illum = [prof[k]["sample_plane_irradiance_W_m2"] for k in ("Xenon_Arc_75W", "Halogen_QTH_3200K")]
    ratios = [float(v[1] / v[0]) for v in (lum, sample, e)]
    assert [round(v, 3) for v in illum] == [163.051, 20.029]
    assert [round(v, 2) for v in ratios] == [8.21, 9.10, 19.35]
    return {"Xe_QTH_irradiance_W_m2": illum, "QTH_898_over_406_radiance_sample_e": ratios}


def audit():
    events = time_chain()
    frozen = read_json(OUT / "post_snapshot.json")
    assert not any(frozen[k] for k in ("added", "removed", "modified", "shared_modified"))
    freeze = read_json(OUT / "code_and_inputs_freeze.json")["files"]
    logs = {}
    for path in sorted((OUT / "execution_logs").glob("*.json")):
        data = read_json(path)
        assert data["source_sha256"] == freeze[rel_posix(HERE / Path(data["argv"][2]).name)]
        assert data["skipped_count"] == 0 and data["executed_count"] == data["expected_count"]
        verify_file_sha256(path.with_suffix(".txt"), data["stdout_sha256"])
        logs[path.stem] = data["executed_count"]
    figures = []
    for p in sorted(FIG_DIR.glob("*.png")):
        with Image.open(p) as im:
            assert max(abs(x - 300) for x in im.info["dpi"]) < .01
            figures.append({"path": rel_posix(p), "pixels": list(im.size), "dpi": list(im.info["dpi"])})
    assert len(figures) == 5
    t0 = read_json(OUT / "scores_tier0_summary.json")
    b_audit = read_json(OUT / "role_isolation_and_tamper.json")
    assert b_audit["tier0_reverified_from_disk"]["probe_sha256"] == t0["audit"]["probe_sha256"]
    probes = {}
    for batch, data in (("tier0", t0["audit"]), ("stage_b", b_audit)):
        iso = data["runtime_isolation_probe"]
        tamper = sum(v.get("single_byte_in_memory") == "rejected" for v in data["tamper_rejection"].values())
        assert iso["probe_count"] == 14 and iso["all_private_denied"] and tamper == 5
        probes[batch] = {"probe_count": 14, "probe_sha256": data["probe_sha256"], "tamper_rejected": tamper,
                         "invalid_scheduled_cases": data["invalid_scheduled_cases"]}
    replay = read_json(OUT / "replay_verification.json")
    assert all(v["passed"] for v in replay.values())
    check = {"created_utc": utc_now_iso(), "disk_mtime_chain": events, "execution_counts": logs,
             "frozen": frozen["historical_counts_verified"], "observations": observations(), "figures": figures,
             "isolation": probes, "qth": qth(), "Wilson_upper_0_of_48": wilson_ci_95(0, 48)[1]}
    atomic_json(OUT / "selfcheck_verification.json", check)
    write_report(check, t0, replay)


def write_report(check, t0, replay):
    score = read_json(OUT / "scores_stage_b_summary.json")
    pairs = read_json(OUT / "paired_inference_stage_b.json")["primary_confirmatory_fwer_0p05"]
    cells = score["summary"]
    cases = csv_rows(OUT / "scores_stage_b_cases.csv")
    primary = list(pairs.values())
    for v in primary:
        ct = v["contingency"]
        a, b = ct["a_pass_b_fail"], ct["a_fail_b_pass"]
        assert math.isclose(v["mcnemar_exact_p"], binomtest(a, a + b, .5).pvalue if a + b else 1.)
    ordered = sorted((r["mcnemar_exact_p"], r["holm_bonferroni_p_adj"]) for r in primary)
    assert math.isclose(ordered[0][1], min(1., 2 * ordered[0][0]))
    assert math.isclose(ordered[1][1], max(ordered[0][1], ordered[1][0]))
    m3 = score["track_covariance"]
    o = check["observations"]
    ts = t0["summary"]
    labels = ["C2 严格闭合", "C3 几何", "C3 零触边（全部 / 内部）"]
    report = [
        "# 验证 B 阶段 B 双路线工程筛选（20261223 v2）", "", "## 核心结论速览", "",
        f"- T0-C2 两路线分别 {ts[0]['t0_c2_strict_closure']}/8、{ts[3]['t0_c2_strict_closure']}/8。事前登记的 T0-C3 门禁{'通过' if t0['hard_gate_pass'] else '失败'}。",
    ]
    for i, r in enumerate(primary, 1):
        report.append(f"- M{i} 4b {r['pass_a']}/{r['n_paired']}、5a {r['pass_b']}/{r['n_paired']}，Holm $p_H={r['holm_bonferroni_p_adj']:.7f}$。")
    report.append("- M3 " + "，".join(
        f"{k} 配平 {v['matched']}/{v['scheduled']}、最大相对差 {v['max_relative_difference']:.3e}"
        for k, v in m3.items()) + "。")
    report.append(f"- G_replay 对 B 的 {replay['stage_b']['distinct_cases']} 例按两种顺序重放，六字段最大绝对差为 {replay['stage_b']['max_abs_diff']:.3e}。")
    report += ["", "| 术语 | 含义 |", "|---|---|",
               "| 4b、5a、same8 | 并行十通道光栅、串行八线 CW、共同八波长控制 |",
               "| A01、P2p0 | 无先验求解、使用共享观测与 2 nm 合成膜厚先验的求解 |",
               "| max-5ROI、Q95 | 五区局部腔长绝对误差的最大值、第 95 百分位 |",
               "| $\\Sigma$、$N_{\\mathrm{mod}}$ | 解调实虚统计协方差、名义调制电子校准系数 |",
               "| $p_H$ | 双侧精确 McNemar 检验的 Holm 校正值 |", "",
               "## 1. 前置校准与门禁", "",
               "采用 4 层 PMMA 口径 II、无 BARC、五 ROI 和 13 条相干路径。光学观测采样限定在 405–905 nm。405 nm / OD 5 滤片的亚 400 nm 泄漏比例单独按工程预算验证。观测采用解析校准函数和 Simpson 积分，解算使用冻结的五份 CSV 与独立 Gauss–Legendre/Chebyshev 实现。",
               "", "| 路线 | 场景 | " + " | ".join(labels) + " | max-5ROI 最大（nm） |",
               "|---|---|---:|---:|---:|---:|"]
    for r in ts:
        is_c2 = r["scenario"] == "T0_C2_cal"
        report.append(f"| {r['design_key']} | {r['scenario']} | {str(r['t0_c2_strict_closure']) + '/8' if is_c2 else '—'} | "
                      f"{str(r['t0_c3_geometry_pass']) + '/8' if not is_c2 else '—'} | "
                      f"{r['joint_zero_bound_hit_pass_all']}/8 / {r['joint_zero_bound_hit_pass_interior']}/{r['n_interior']} | {r['max_5roi_nm']:.6g} |")
    report += ["", "T0 关闭随机噪声和饱和判定，公开单位权重用于零噪求解，私库存档零统计协方差及名义满阱量。C2 要求八参和五区误差各小于 0.001 nm、复残差 RMS 小于 $10^{-8}$、积分加密差小于 $10^{-11}$ 并且 TRF 接受。C3 每路线每符号角点要求 8/8 符合 $\\lvert\\Delta L_0\\rvert<0.5\\,\\mathrm{nm}$、max-5ROI 小于 1 nm、零跳级及 TRF 接受。内部试次还要求 24/24 零触边。离膜厚界 0.15 nm 的 ID 01/02 用于敏感性诊断。",
               "", "## 2. M1–M6", "", "| 工况 | 解算 | 4b 通过/排程 | 5a 通过/排程 |", "|---|---|---:|---:|"]
    for label, module in (("M1", "M1_Track1_Tier1"), ("M2", "M2_Track1_Tier2"),
                          ("M3 异网格", "M3_Track2_Tier1"), ("M3 同八波长", "M3_Track2_same8_control")):
        for protocol in ("A01", "P2p0"):
            rows = sorted((r for r in cells if r["module"] == module and r["protocol"] == protocol), key=lambda r: r["route"])
            if rows:
                assert len(rows) == 2
                report.append(f"| {label} | {protocol} | " + " | ".join(f"{r['joint_pass_count']}/{r['n_scheduled']}" for r in rows) + " |")
    report += ["", "| 主确认 | 通过率差（百分点） | 分层配对 95% 区间 | 原始 $p$ | Holm $p_H$ |", "|---|---:|---:|---:|---:|"]
    for i, r in enumerate(primary, 1):
        ci = ", ".join(f"{x*100:+.2f}" for x in r["rate_diff_boot_95ci"])
        report.append(f"| M{i} | {r['rate_diff_a_minus_b']*100:+.2f} | [{ci}] | {r['mcnemar_exact_p']:.7f} | {r['holm_bonferroni_p_adj']:.7f} |")
    m1 = collections.defaultdict(list)
    for r in cases:
        if r["module"] == "M1_Track1_Tier1" and r["protocol"] == "A01" and r["film_bound_hit"] == "True":
            m1[f"{r['route']} / {r['stratum']}"].append(r["specimen_id"])
    touches = "。".join(f"{k} 为 {', '.join(v)}" for k, v in sorted(m1.items())) if m1 else "本版 A01 无膜厚触边"
    report += ["", f"**M1 膜厚触边。** {touches}。历史勘误将 v1 的 5a ID 39 归入配方层。",
               "", "**M2 膜厚绝对误差 Q95。** Tier-2 按序号减一映射 B1b/E2/B3/D1/B2 整档。私库归档实际载入扰动，B2 直流项为有符号半档，并保存整档振动 RMS。",
               "", "| 路线 | 解算 | PMMA（nm） | PSS（nm） | SOC（nm） | TiO₂（nm） |", "|---|---|---:|---:|---:|---:|"]
    for route in ("4b", "5a"):
        for protocol in ("A01", "P2p0"):
            selected = [r for r in cases if r["module"] == "M2_Track1_Tier2" and r["route"] == route and r["protocol"] == protocol]
            values = [np.quantile([abs(float(r[f"delta_{film}_nm"])) for r in selected], .95)
                      for film in ("PMMA", "PSS", "SOC", "TiO2")]
            report.append(f"| {route} | {protocol} | " + " | ".join(f"{v:.4f}" for v in values) + " |")
    report += ["", "**M3 双轨门禁。** 轨 1 比较名义墙时平均照度。轨 2 同八波长按每例每 ROI 每通道比较 $\\mathrm{tr}(\\Sigma)$，异网格比较每例五 ROI 平均的逐通道 $\\mathrm{tr}(\\Sigma^{-1})$ 之和。Brent 法求正缩放，5a 的 TIA 配置先在名义电子匹配工况设定，继而在固定量程求协方差匹配。same8 缩放作用在串扰之前。",
               "解调矩阵取 $M^+\\mathrm{diag}(v)(M^+)^\\mathsf{T}$ 的实虚子块并以校准电子数平方归一。逐帧条件方差用模型期望，含探测散粒、暗电流、读出、量化与光功率监测噪声的一阶传播。$\\sigma_r=\\sqrt{\\mathrm{tr}(\\Sigma)/2}$。评分独立复算。私库保存实际缩放照度、ROI 总迹、$N_{\\mathrm{mod}}$ 比及包含 0.01 底噪的有效加权 Fisher 迹比。Fisher 用相同缩放参数坐标和归一权重，在真值点评估校准模型 Jacobian。LSF、PZT、串扰及异网格的通道数和波长仍共变。",
               "", "**M4 联合波长漂移。** 正负号及名义刻度为模型压力档，实际抽样可超过档位。4b 2 pm 和 5a 1 pm 为离散筛选工作点。",
               "", "| 路线 | 联合名义档（pm） | 通过/排程 | 实际范围（pm） | 超档例数 |", "|---|---:|---:|---:|---:|"]
    for r in cells:
        if r["module"] == "M4_Wavelength_Drift" and r["wl_drift_mode"] == "joint":
            pm = r["wl_drift_pm"]
            low, high, n = o["drift_actual_pm"][f"{r['route']}/joint/{pm:g}"]
            report.append(f"| {r['route']} | {pm:g} | {r['joint_pass_count']}/{r['n_scheduled']} | {low:+.4f} 至 {high:+.4f} | {n} |")
    report += ["", "**M5 前端。** 0/1/3% 为模型复场 RMS 压力档。前端功率、开关与相关核共变。F1 与 MMF 保留为工程备选。",
               "", "| 前端 | 0% | 1% | 3% |", "|---|---:|---:|---:|"]
    for fe in ("FS", "F1", "F3", "F4"):
        rows = sorted((r for r in cells if r["module"] == "M5_5a_Fiber_Speckle" and r["frontend_5a"] == fe), key=lambda r: r["speckle_pct"])
        report.append(f"| {fe} | " + " | ".join(f"{r['joint_pass_count']}/{r['n_scheduled']}" for r in rows) + " |")
    x, q = check["qth"]["Xe_QTH_irradiance_W_m2"]
    a, b, c = check["qth"]["QTH_898_over_406_radiance_sample_e"]
    report += ["", f"**M6 光源。** 1 s 模型工况下 Xe/QTH 照度为 {x:.3f}/{q:.3f} W/m²。3200 K QTH 的 898/406 nm 谱辐亮度、滤后样品谱及名义调制电子比分别为 {a:.2f}/{b:.2f}/{c:.2f}。",
               "", "| 4b 光源 | A01 | P2p0 | 最大峰电子数/满阱 | 聚合饱和例数 |", "|---|---:|---:|---:|---:|"]
    for source in ("EQ99X_LDLS", "Xenon_Arc_75W", "Halogen_QTH_3200K"):
        module = "M1_Track1_Tier1" if source == "EQ99X_LDLS" else "M6_4b_Source_Comparison"
        rows = sorted((r for r in cells if r["module"] == module and r["source_4b"] == source and r["route"] == "4b"), key=lambda r: r["protocol"])
        rates = " | ".join(f"{r['joint_pass_count']}/{r['n_scheduled']}" for r in rows)
        report.append(f"| {source} | {rates} | {o['peak'][source]:.6f} | {o['saturation'][source]} |")
    t0f, bf = [read_json(FIT_DIR / p)["fit_status_summary"] for p in ("fit_seal_tier0.json", "fit_seal.json")]
    report += ["", "## 3. 求解与分母", "",
               f"DE 预算耗尽 T0 为 {t0f['de_budget_exhausted_all_count']}/{t0f['scheduled_cases']}，B 为 {bf['de_budget_exhausted_all_count']}/{bf['scheduled_cases']}。A01 TRF 接受 T0 为 {t0f['trf_accepted_A01_count']}，B 为 {bf['trf_accepted_A01_count']}。B 的 P2p0 接受 {bf['trf_accepted_P2p0_count']}/{bf['p2p0_total_cases']}。B 积分加密抽检 {sum(r['refinement_peak'] != '' for r in cases)} 例，最大差 {bf['max_refinement_peak']:.6e}。",
               f"B 保留 {len(cases)} 个原排程协议试次，关键失败 {sum(r['critical_failure_union'] == 'True' for r in cases)}，跳级 {sum(r['fringe_jump'] == 'True' for r in cases)}。缺漏、损坏和轨失配计入原排程失败。拟合逐例记录候选前三、胜出初值来源、DE 和 TRF 终态。",
               "", "## 4. 封存、自检与勘误", "",
               "| 终审勘误 | v2 核验位置 |", "|---|---|",
               "| M3 等电子数与协方差口径 | 第 2 节 M3，评分独立核验两种协方差指标 |",
               "| M2 4D 散斑、逐例实现和复算 | 算法冻结 Cholesky、按例私库、G_replay 和正式分片日志 |",
               "| 前承诺、角色、探针和校准 | 先冻结再承诺，双探针、双批评分、盘上时间链及第 5 节校准边界 |",
               "| C3 全体和内部 | 第 1 节按正负角点给出 C3 门禁和敏感性 |",
               "| M1、M2 叙述 | 第 2 节按真实分层与逐膜 Q95 统计，区分档位和实际载入 |",
               "| M4、M5 压力档 | 第 2 节及图 3/4 标示压力档和共变 |",
               "| M6 照度与谱比 | 第 2 节由冻结源谱及封存电子校准计算 |",
               "| 帧划分、求解、Wilson | 第 2/3/5 节记录聚合饱和、DE/TRF、积分加密抽检和 Wilson |",
               "| 图 1、图 2b | 图 1 末组图例移至横轴外，图 2b 指标为 max-5ROI |",
               "", "T0 与 B 探针各 14 项，均拒绝预定义私有文件及角色模块访问。每批五个单字节内存篡改均被拒收，B 评分重新从磁盘核验 T0。两批分开保存逐例扰动。Cholesky 重构门限为 Frobenius 绝对误差 $10^{-13}$。",
               "", "### 4.1 盘上时间链（UTC）", "", "| 事件 | 最早 | 最晚 |", "|---|---|---|"]
    report += [f"| {name} | {first} | {last} |" for name, first, last in check["disk_mtime_chain"]]
    report += ["", "## 5. 自检范围", "",
               f"公开 NPZ 复解调的全量最大绝对差为 {o['max_abs_diff']['demod']:.3e}。阶段 B 私库逐帧方差复算的矩阵最大绝对差为 {o['max_abs_diff']['covariance']:.3e}，全量公开标量标准差复算差为 {o['max_abs_diff']['sigma_r']:.3e}。",
               "首轮在 T0 两例排列判别处终止。第二轮重放通过，拟合白名单缺两份冻结材料表，未产生有效拟合。原运行记录留在 development。正式批次使用四例 T0 重放，显式准入冻结的 TiO₂ 与 Cu 光学常数表，重新执行前置快照和承诺。",
               "", "## 6. 模型边界与未验证项", "",
               "- 证据限本机模型内 L2 数值检查，独立正式终审待主控提交。Python audit hook、业务白名单与承诺链的适用范围是同一 Windows 用户下的进程隔离。NTFS 多用户权限、第三方公证和独立时间见证缺失。",
               "- 五份 CSV 由解析名义函数采样。实机独立校准、滤件真实入射与样品面累积剂量证据尚未建立，L3 UV 剂量认证待实测。",
               "- 4b 40/10/2 为聚合模型防饱和检查，逐像元与逐子帧裁剪及量化待验证。M4 工作点和 M5 散斑档属于离散模型，M6 适用 1 s 曝光；实物光源、散斑、开关和时序需要台架校准。",
               f"- 0/48 双侧 95% Wilson 上限为 {check['Wilson_upper_0_of_48']*100:.4f}%。采购定型、故障率上限不超过 5% 和 L3 均未获得本研究验证。",
               "", "## 7. 产物与复现索引", "", "### 7.1 封存文件与图件", "",
               f"- [{rel_posix(HERE)}/REPRODUCE.md](../../{rel_posix(HERE)}/REPRODUCE.md)",
               f"- {rel_posix(OUT)}/ 包含协议、两批观测与拟合、私库、全量评分、重放、执行日志与 manifest_sha256.json。"]
    report += [f"- [{v['path'].split('/')[-1]}](../../{v['path']})，300 dpi。" for v in check["figures"]]
    report += ["", "### 7.2 共享索引草案", "",
               "| 登记位置 | 草案 |", "|---|---|",
               "| wiki/sources.md | 引用 v2 协议、五校准 CSV、UV 预算、Cholesky 因子及私库封存。 |",
               "| wiki/log.md | 登记 v2 的零跳过、时间链、M3 与 G_replay 结果和独立终审状态。 |",
               "| wiki/05_CodeNotes/Analysis_Code_Function_Index.md | v2 Python 文件索引见下表，公共入口见 REPRODUCE.md。 |",
               "", "| v2 文件 | 功能与接口 | 输入、输出、依赖及验证 |", "|---|---|---|",
               "| stage_b_config.py | 冻结四版、共用协议和校验函数 | hashlib、NumPy、历史清单 → 逐文件快照 |",
               "| build_inputs_and_protocol.py | 生成输入并冻结 | SciPy、源谱、历史物性 → 校准表、Cholesky 与协议 |",
               "| gen_truth_vault.py | 生成真值先验 | NumPy、T0 原样本 → 私库与前承诺 |",
               "| observe_stage_b.py | 拟真观测与双轨诊断，支持 batch、shard、overwrite、seal | SciPy、真值及硬件输入 → 公开 NPZ、私库及观测封存，重放验证 |",
               "| G_replay.py | 独立顺序复算 | NumPy、封存观测和真值 → 六字段差异 |",
               "| csv_response_kernel.py | 校准响应 | SciPy、校准表 → 前向模型，经 T0 C2 与积分加密验证 |",
               "| solve_stage_b.py | 分片盲解、DE/TRF、探针 | SciPy、公开 NPZ 和边界 → 逐例候选与封存 |",
               "| score_stage_b.py | 历史核验、统计、M3 审计 | SciPy、拟合/观测和真值 → 评分与配对结果 |",
               "| render_figures_and_manifest.py | 图件和最终清单 | Matplotlib、评分 CSV/JSON → 5 PNG 与 SHA 清单 |",
               "| verify_and_report.py | 全量自检和报告 | SciPy、Pillow、私库和评分 → 自检 JSON 和本报告 |",
               "| run_clean.py | 清洁顺序总入口 | Python 子进程 → 逐分片日志和封存链 |"]
    contents = "\n".join(report) + "\n"
    assert not any(token in contents for token in ("70:1", "700×", "0.05 s", "P1–P3 100%"))
    atomic_bytes(REPORT_PATH, contents.encode("utf-8"))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "--post-snapshot":
        snapshot_frozen_inputs("after")
    elif mode == "--verify":
        audit()
    elif mode == "--manifest-check":
        manifest_path = OUT / "manifest_sha256.json"
        manifest = read_json(manifest_path)
        files = {rel_posix(p) for base in (HERE, OUT) for p in base.rglob("*") if p.is_file()}
        assert (files - {rel_posix(manifest_path)}) | {rel_posix(REPORT_PATH)} == set(manifest["files"])
        assert stamp(OUT / "post_snapshot.json") <= stamp(manifest_path)
        assert all("__pycache__" not in p and not p.endswith(".pyc") for p in files)
        for path, digest in manifest["files"].items():
            verify_file_sha256(ROOT / path, digest)
        print(f"manifest verified {len(manifest['files'])} files; sha256={file_sha256(manifest_path)} UTC={stamp(manifest_path)}")
    else:
        raise ValueError(mode)
    print("executed_count=1 skipped_count=0", flush=True)
