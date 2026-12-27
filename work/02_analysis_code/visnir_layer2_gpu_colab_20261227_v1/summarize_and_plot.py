import sys
sys.dont_write_bytecode = True

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scipy.stats import binomtest
from inputs import atomic_json, digest, np, read_json
from design_n200 import TIERS
from compat import stage

ROUTE_ZH = {"4b": "十通道光栅", "5a": "八线连续波激光"}
TIER_ZH = dict(zip(TIERS, ("典型条件", "联合扰动", "空气共模与零散斑")))
PRIOR_ZH = {"A01": "无先验", "P2p0": "2 nm 先验"}
FAIL_ZH = {"execution_failure": "执行失败", "saturation_failure": "饱和",
           "missing_channel": "通道缺失", "demod_ill_conditioned": "解调病态",
           "track_mismatch": "曝光协议不匹配", "psd_violation": "协方差异常",
           "solver_fallback": "求解器回退", "fringe_jump": "条纹跳阶",
           "center": "中心腔长", "tilt": "双轴倾角", "five_roi": "五区腔长",
           "film": "四层膜厚", "trf_rejected": "TRF 未接受", "pending": "待运行"}


def paired_test(left, right, scores):
    def indexed(rows):
        found = {}
        for row in rows:
            key = (row["sample_id"], row["stratum"])
            if key in found:
                raise ValueError(f"Duplicate sample pairing key: {key}")
            found[key] = scores.get(row["case_id"])
        return found

    a, b = indexed(left), indexed(right)
    if set(a) != set(b):
        raise ValueError("Pairing requires identical scheduled specimen IDs and strata")
    counts = Counter()
    strata = defaultdict(list)
    for key in sorted(a):
        if a[key] is None or b[key] is None:
            counts["pending"] += 1
            continue
        x, y = int(a[key]["pass"]), int(b[key]["pass"])
        counts[f"{x}{y}"] += 1
        strata[key[1]].append(y-x)
    n = len(a)
    result = {"n_scheduled": n, "counts": dict(counts), "difference": None, "bootstrap95": None,
              "p_exact_mcnemar": None, "p_holm": None}
    if counts["pending"] or not n:
        return result
    rng = np.random.default_rng(202612270544)
    samples = np.zeros(10000)
    for values in strata.values():
        v = np.asarray(values)
        samples += rng.choice(v, size=(len(samples), len(v)), replace=True).sum(axis=1)
    switched = counts["01"] + counts["10"]
    result.update(difference=(counts["01"]-counts["10"])/n,
                  bootstrap95=np.quantile(samples/n, [.025, .975]).tolist(),
                  p_exact_mcnemar=float(binomtest(counts["01"], switched, .5).pvalue) if switched else 1.)
    return result


def summarize(out):
    plan = read_json(out / "public_plan.json")["rows"]
    groups = defaultdict(list)
    scores = {}
    fit_times = defaultdict(list)
    for row in plan:
        case_id = row["case_id"]
        score_path = out / "scores" / f"{case_id}.json"
        label = (row["arm"], row["route"], row["tier"], row["prior"], row["calibrated"])
        groups[label].append(row)
        if score_path.is_file():
            scored = read_json(score_path)
            fit_path = out / "fits" / f"{case_id}.json"
            if scored["case"] != row or digest(fit_path) != scored["fit_sha256"]:
                raise ValueError(f"Score/fit mismatch: {case_id}")
            scores[case_id] = scored["metrics"]
            fit = read_json(fit_path).get("fit")
            if fit is not None:
                fit_times[label].append((fit["de_seconds"], fit["trf_seconds"]))
    rates = []
    for label, rows in sorted(groups.items()):
        known = [scores[r["case_id"]] for r in rows if r["case_id"] in scores]
        passed = sum(s["pass"] for s in known)
        failures = Counter(k for s in known for k, state in s["failures"].items() if state)
        pending = len(rows)-len(known)
        if pending:
            failures["pending"] = pending
        rates.append({"group": list(label), "n_scheduled": len(rows), "n_scored": len(known),
                      "n_pending": pending, "n_pass": passed, "scheduled_pass_fraction": passed/len(rows),
                      "wilson95": None if pending else stage.wilson_ci_95(passed, len(rows)),
                      "failures_nonexclusive": dict(failures),
                      "old_film_bound_hit": sum(s["film_bound_hit"] is True for s in known),
                      "median_seconds_de_trf": np.median(fit_times[label], axis=0).tolist()
                      if fit_times[label] else None})
    tests = []
    for label, rows in sorted(groups.items()):
        arm, route, tier, prior, calibrated = label
        targets = []
        if arm in ("A", "B") and prior == "A01":
            targets.append(("prior", (arm, route, tier, "P2p0", calibrated)))
        if arm == "A" and route == "4b" and tier in TIERS[:2]:
            targets.append(("route", ("A", "5a", tier, prior, False)))
        if arm == "A" and route == "4b" and tier in (TIERS[0], TIERS[2]):
            targets.append(("track", ("B", route, tier, prior, True)))
        if arm == "pair" and not calibrated:
            targets.append(("spatial_calibration", (arm, route, tier, prior, True)))
        for contrast, target in targets:
            tests.append({"contrast": contrast, "left": list(label), "right": list(target),
                          **paired_test(rows, groups[target], scores)})
    valid = sorted([test for test in tests if test["p_exact_mcnemar"] is not None],
                   key=lambda test: test["p_exact_mcnemar"])
    adjusted = 0.
    for rank, test in enumerate(valid):
        adjusted = max(adjusted, min(1., (len(tests)-rank)*test["p_exact_mcnemar"]))
        test["p_holm"] = adjusted
    return {"scheduled_fits": len(plan), "scheduled_observations": len({r["obs_id"] for r in plan}),
            "scored_fits": len(scores), "rates": rates, "paired_tests": tests}


class Figure:
    def __init__(self, title, subtitle, nrows, font_file):
        self.image = Image.new("RGB", (1800, max(500, 200+58*nrows)), "#ffffff")
        self.draw = ImageDraw.Draw(self.image)
        self.boxes = []
        self.font_file = font_file
        self.text(60, 32, title, 46, "#162e43")
        self.text(60, 103, subtitle, 29, "#4b6275")

    def text(self, x, y, label, size, color="#112f44", anchor="lt"):
        options = [self.font_file] if self.font_file else [
            "NotoSansCJK-Regular.ttc", "msyh.ttc", "simhei.ttf", "PingFang.ttc"]
        for option in options:
            try:
                font = ImageFont.truetype(str(option), size)
                break
            except OSError:
                continue
        else:
            raise RuntimeError("Supply an available Chinese font with --font")
        box = self.draw.textbbox((x, y), label, font=font, anchor=anchor)
        if not (0 <= box[0] <= box[2] <= self.image.width and 0 <= box[1] <= box[3] <= self.image.height):
            raise ValueError(f"Clipped label: {label}")
        for prior in self.boxes:
            if max(prior[0], box[0]) < min(prior[2], box[2]) and max(prior[1], box[1]) < min(prior[3], box[3]):
                raise ValueError(f"Overlapping labels: {label}")
        self.boxes.append(box)
        self.draw.text((x, y), label, font=font, fill=color, anchor=anchor)

    def bar(self, lo, hi, y, color="#267b89"):
        self.draw.rectangle((lo, y, hi, y+22), fill=color)

    def interval(self, lo, hi, y):
        self.draw.line((lo, y, hi, y), fill="#162e43", width=3)
        for position in (lo, hi):
            self.draw.line((position, y-5, position, y+5), fill="#162e43", width=3)

    def save(self, file):
        self.image.save(file, dpi=(300, 300))
        with Image.open(file) as reopened:
            dpi = reopened.info["dpi"]
            if any(abs(v-300) > .1 for v in dpi):
                raise ValueError(f"PNG DPI mismatch: {dpi}")
        return {"dpi": list(dpi), "text_boxes_nonoverlapping": len(self.boxes), "image_size": list(self.image.size)}


def zh_group(label):
    arm, route, tier, prior, calibrated = label
    route_name = ROUTE_ZH[route]
    if arm == "pair":
        return f"空间配对 / {'已定标' if calibrated else '未定标'}"
    return f"{arm} / {route_name} / {TIER_ZH[tier]} / {PRIOR_ZH[prior]}"


def draw_all(out, report, font):
    results = {}
    rates = report["rates"]
    x0, x1 = 730, 1480
    width = x1-x0
    fig = Figure("各工况的综合通过率", "分母为排程数　｜　完成整组时显示 Wilson 95% 区间", len(rates), font)
    for i, row in enumerate(rates):
        y = 163+58*i
        fig.text(60, y, zh_group(row["group"]), 28)
        fig.bar(x0, x1, y+3, "#e7eef2")
        fraction = row["scheduled_pass_fraction"]
        if fraction:
            fig.bar(x0, x0+width*fraction, y+3)
        if row["wilson95"]:
            lo, hi = row["wilson95"]
            fig.interval(x0+width*lo, x0+width*hi, y+14)
        fig.text(1520, y, f'{row["n_pass"]}/{row["n_scheduled"]}', 28)
    results["01_pass_rates.png"] = fig.save(out / "01_pass_rates.png")

    comparisons = report["paired_tests"]
    fig = Figure("同一试样的综合通过率差", "右组减左组　｜　横线为分层配对自助法 95% 区间", len(comparisons), font)
    short_name = {"prior": "加入先验", "route": "路线比较", "track": "加入有损混合", "spatial_calibration": "空间定标"}
    middle = (x0+x1)/2
    for i, row in enumerate(comparisons):
        y = 163+58*i
        arm, route, tier, prior, _ = row["left"]
        label = f"{short_name[row['contrast']]} / {arm} / {route} / {TIER_ZH[tier]} / {PRIOR_ZH[prior]}"
        fig.text(60, y, label, 26)
        fig.bar(x0, x1, y+3, "#e7eef2")
        fig.interval(middle, middle, y+14)
        if row["bootstrap95"] is not None:
            lo, hi = row["bootstrap95"]
            delta = row["difference"]
            fig.interval(middle+width*lo/2, middle+width*hi/2, y+14)
            fig.draw.ellipse((middle+width*delta/2-5, y+9, middle+width*delta/2+5, y+19), fill="#267b89")
        value = "待完成" if row["difference"] is None else f'{row["difference"]*100:+.1f} 点'
        fig.text(1520, y, value, 28)
    results["02_paired_differences.png"] = fig.save(out / "02_paired_differences.png")

    totals = Counter()
    for row in rates:
        totals.update(row["failures_nonexclusive"])
    fig = Figure("失效原因与待完成数", "一项拟合可触发多个原因　｜　统计覆盖全部排程", len(FAIL_ZH), font)
    max_count = max(totals.values(), default=1)
    for i, (key, label) in enumerate(FAIL_ZH.items()):
        y = 163+58*i
        fig.text(60, y, label, 28)
        count = totals[key]
        if count:
            fig.bar(x0, x0+width*count/max_count, y+3, "#b96947" if key != "pending" else "#8a9ca9")
        fig.text(1520, y, str(count), 28)
    results["03_failures.png"] = fig.save(out / "03_failures.png")

    timed = [row for row in rates if row["median_seconds_de_trf"] is not None]
    fig = Figure("差分进化与局部精修耗时", "蓝色为差分进化，橙色为 TRF　｜　各组以秒计的中位时长", len(timed), font)
    maximum = max((sum(r["median_seconds_de_trf"]) for r in timed), default=1.)
    for i, row in enumerate(timed):
        y = 163+58*i
        fig.text(60, y, zh_group(row["group"]), 28)
        de, trf = row["median_seconds_de_trf"]
        split = x0+width*de/maximum
        fig.bar(x0, split, y+3)
        fig.bar(split, x0+width*(de+trf)/maximum, y+3, "#d78955")
        fig.text(1520, y, f"{de:.1f} / {trf:.1f}", 26)
    results["04_timing.png"] = fig.save(out / "04_timing.png")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--font", type=Path)
    samples = parser.add_mutually_exclusive_group()
    samples.add_argument("--sample-two", action="store_true")
    samples.add_argument("--sample-smoke", action="store_true")
    args = parser.parse_args()
    if (args.out / "manifest_sha256.json").exists():
        raise SystemExit("Run is sealed")
    report = summarize(args.out)
    if args.sample_smoke:
        gate = read_json(args.out / "smoke_gate.json")
        if not (gate["n_scheduled"] == 4 and report["scored_fits"] == 4):
            raise SystemExit("Smoke schedule is incomplete")
        report["smoke_gate"] = gate
    elif not args.sample_two and report["scheduled_fits"] != report["scored_fits"]:
        raise SystemExit("Production schedule is incomplete")
    report["figure_audit"] = draw_all(args.out, report, args.font)
    atomic_json(args.out / "summary.json", report)
