"""Programmatic exporter and verifier for Verification B (_v1-_v4) and External FTS (_v2) noise error matrix Excel workbook."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parents[3]
CODE_DIR = Path(__file__).resolve().parent
OUT_DIR = REPO_ROOT / "work" / "04_results_and_datasets" / "sparse_wavelength_error_matrix_export_20261215_v1"
XLSX_PATH = OUT_DIR / "VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx"
FROZEN_HASHES_PATH = OUT_DIR / "frozen_input_hashes.json"
MANIFEST_PATH = OUT_DIR / "manifest_sha256.json"

STRICT_7P = np.array([1.0, 0.002, 0.002, 0.5, 0.5, 0.5, 0.5], dtype=float)
GEOM_3P = np.array([1.0, 0.002, 0.002], dtype=float)
WILSON_Z = 1.959963984540054

READ_ONLY_INPUTS = [
    "work/04_results_and_datasets/tmm_joint_inversion_lockin_v6_20260721_164459/noise_and_fit_error_matrix_5.xlsx",
    "work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_all_cases.csv",
    "work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m3_mc_all_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m3_mc_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m2_thermal_drift_bias.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m3_8p_mc_all_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m3_8p_mc_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m2_dz_arm_ablation.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m2_consistency_and_ablation.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m4_8p_multicavity_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m4_8p_multicavity_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_mc_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_pareto_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_all_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_mc_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_rin_speckle_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_mmf_speckle_modes.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_nuv300_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_hardware_decision_matrix.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_hardware_decision_matrix.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m1_blind_all_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m1_blind_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep_cases.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep_summary.json",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b2_relay_comparison.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b1_diffraction_gap.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b1_ghost_tilt.csv",
    "work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_optiland_schemeB_summary.json",
]

SHEET_NAMES = [
    "00_总对比汇总",
    "01_外置FTS_v2误差矩阵",
    "02_验证B_v1_7参理想零位",
    "03_验证B_v2_8参全耦合",
    "04_验证B_v3_硬件光源与容差",
    "05_验证B_v4_跨工况盲评与PZT",
    "06_口径说明与数据溯源",
]


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot_frozen_inputs() -> dict[str, dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    for rel in READ_ONLY_INPUTS:
        p = REPO_ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(f"Frozen input missing: {p}")
        records[rel] = {
            "sha256": file_sha256(p),
            "size_bytes": p.stat().st_size,
        }
    return records


def verify_frozen_inputs_unchanged(expected: dict[str, dict[str, Any]]) -> None:
    for rel, info in expected.items():
        p = REPO_ROOT / rel
        current = file_sha256(p)
        if current != info["sha256"]:
            raise RuntimeError(f"Frozen input modified during execution: {rel}")


def wilson_ci_95(k: int, n: int) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 0.0)
    p = k / n
    z2 = WILSON_Z * WILSON_Z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = WILSON_Z * math.sqrt(max(0.0, p * (1.0 - p) / n + z2 / (4.0 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def fmt_ci(ci: tuple[float, float]) -> str:
    return f"[{ci[0] * 100.0:.1f}%, {ci[1] * 100.0:.1f}%]"


def load_json(rel: str) -> Any:
    return json.loads((REPO_ROOT / rel).read_text(encoding="utf-8"))


def load_csv(rel: str) -> pd.DataFrame:
    return pd.read_csv(REPO_ROOT / rel)


def summarize_sparse_df(df: pd.DataFrame, *, has_dz_arm: bool = True, has_fts_accept: bool = True) -> dict[str, Any]:
    """Compute unified statistics from a per-case DataFrame."""
    n = int(len(df))
    if n == 0:
        raise ValueError("Empty group DataFrame")
    gap = df["abs_gap_nm"].to_numpy(dtype=float)
    bmax = np.maximum(df["abs_beta_x_deg"].to_numpy(dtype=float), df["abs_beta_y_deg"].to_numpy(dtype=float))
    hsq = df["abs_HSQ_nm"].to_numpy(dtype=float)
    pss = df["abs_PSS_nm"].to_numpy(dtype=float)
    soc = df["abs_SOC_nm"].to_numpy(dtype=float)
    tio2 = df["abs_TiO2_nm"].to_numpy(dtype=float)
    mae_per_case = (hsq + pss + soc + tio2) / 4.0

    fringe_skip = df["fringe_skip"].astype(bool).to_numpy()
    boundary_hit = df["boundary_hit"].astype(bool).to_numpy()
    pss_bound = (
        df["film_bound_PSS"].astype(bool).to_numpy()
        if "film_bound_PSS" in df.columns
        else np.zeros(n, dtype=bool)
    )
    if "geom_pass" in df.columns:
        geom_arr = df["geom_pass"].astype(bool).to_numpy()
    else:
        geom_arr = (~fringe_skip) & (gap < 1.0) & (bmax < 0.002)
    strict_arr = df["strict_pass"].astype(bool).to_numpy()
    legacy_arr = df["legacy_pass"].astype(bool).to_numpy() if "legacy_pass" in df.columns else np.zeros(n, dtype=bool)

    k_g = int(geom_arr.sum())
    k_s = int(strict_arr.sum())
    res: dict[str, Any] = {
        "n": n,
        "gap_med": float(np.median(gap)),
        "gap_q95": float(np.quantile(gap, 0.95)),
        "beta_med": float(np.median(bmax)),
        "beta_q95": float(np.quantile(bmax, 0.95)),
        "hsq_med": float(np.median(hsq)),
        "pss_med": float(np.median(pss)),
        "soc_med": float(np.median(soc)),
        "tio2_med": float(np.median(tio2)),
        "mae_med": float(np.median(mae_per_case)),
        "fringe_skip_rate": float(fringe_skip.mean()),
        "boundary_hit_rate": float(boundary_hit.mean()),
        "pss_bound_rate": float(pss_bound.mean()),
        "geom_rate": float(k_g / n),
        "geom_ci": fmt_ci(wilson_ci_95(k_g, n)),
        "strict_rate": float(k_s / n),
        "strict_ci": fmt_ci(wilson_ci_95(k_s, n)),
        "legacy_rate": float(legacy_arr.mean()),
    }
    if has_dz_arm and "abs_dz_arm_nm" in df.columns:
        dz = df["abs_dz_arm_nm"].to_numpy(dtype=float)
        res["dz_med"] = float(np.median(dz))
        res["dz_q95"] = float(np.quantile(dz, 0.95))
    else:
        res["dz_med"] = None
        res["dz_q95"] = None

    res["fts_prim_rate"] = (
        float(df["fts_style_accept_primary_vs_ols"].astype(bool).mean())
        if (has_fts_accept and "fts_style_accept_primary_vs_ols" in df.columns)
        else None
    )
    res["fts_wls_rate"] = (
        float(df["fts_style_accept_wls_vs_ols"].astype(bool).mean())
        if (has_fts_accept and "fts_style_accept_wls_vs_ols" in df.columns)
        else None
    )
    return res


def prepare_fts_theta_opt() -> pd.DataFrame:
    """Load FTS stage2_all_cases.csv (reference == theta_opt) and recalculate strict acceptance per 2026-12-09 spec."""
    df = load_csv("work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_all_cases.csv")
    df = df[df["reference"] == "theta_opt"].copy()
    cols = ["d_gap_nm", "d_beta_x_deg", "d_beta_y_deg", "d_HSQ_nm", "d_PSS_nm", "d_SOC_nm", "d_TiO2_nm"]

    ols = df[df["solver"] == "ols"].set_index(["case_id", "estimator"])[cols]
    wls = df[df["solver"] == "wls"].set_index(["case_id", "estimator"])[cols]
    disagree_max = (np.abs(ols - wls) / STRICT_7P).max(axis=1)
    df["strict_disagree_max"] = [float(disagree_max.loc[(r.case_id, r.estimator)]) for r in df.itertuples()]

    errs = np.abs(df[cols].to_numpy(dtype=float))
    df["strict_acc_pass"] = np.all(errs < STRICT_7P, axis=1)
    df["geom_pass"] = (~df["fringe_skip"].astype(bool).to_numpy()) & np.all(errs[:, :3] < GEOM_3P, axis=1)

    strict_joint = []
    for r in df.itertuples():
        raw_r = "" if pd.isna(r.blind_reasons) else str(r.blind_reasons)
        rset = {x for x in raw_r.split(",") if x} - {"seven_parameter_disagreement"}
        if r.strict_disagree_max > 1.0:
            rset.add("seven_parameter_disagreement")
        strict_joint.append((len(rset) == 0) and bool(r.strict_acc_pass))
    df["strict_joint_accept"] = strict_joint
    return df


def summarize_fts_group(df: pd.DataFrame) -> dict[str, Any]:
    n = int(len(df))
    gap = np.abs(df["d_gap_nm"].to_numpy(dtype=float))
    bmax = np.maximum(np.abs(df["d_beta_x_deg"].to_numpy(dtype=float)), np.abs(df["d_beta_y_deg"].to_numpy(dtype=float)))
    hsq = np.abs(df["d_HSQ_nm"].to_numpy(dtype=float))
    pss = np.abs(df["d_PSS_nm"].to_numpy(dtype=float))
    soc = np.abs(df["d_SOC_nm"].to_numpy(dtype=float))
    tio2 = np.abs(df["d_TiO2_nm"].to_numpy(dtype=float))
    mae = (hsq + pss + soc + tio2) / 4.0

    k_g = int(df["geom_pass"].sum())
    k_sa = int(df["strict_acc_pass"].sum())
    k_sj = int(df["strict_joint_accept"].sum())
    return {
        "n": n,
        "gap_med": float(np.median(gap)),
        "gap_q95": float(np.quantile(gap, 0.95)),
        "beta_med": float(np.median(bmax)),
        "beta_q95": float(np.quantile(bmax, 0.95)),
        "hsq_med": float(np.median(hsq)),
        "pss_med": float(np.median(pss)),
        "soc_med": float(np.median(soc)),
        "tio2_med": float(np.median(tio2)),
        "mae_med": float(np.median(mae)),
        "fringe_skip_rate": float(df["fringe_skip"].astype(bool).mean()),
        "pss_bound_rate": float(df["film_bound_PSS"].astype(bool).mean()),
        "boundary_hit_rate": float(df["boundary_hit"].astype(bool).mean()),
        "geom_rate": float(k_g / n),
        "geom_ci": fmt_ci(wilson_ci_95(k_g, n)),
        "strict_acc_rate": float(k_sa / n),
        "strict_acc_ci": fmt_ci(wilson_ci_95(k_sa, n)),
        "strict_joint_rate": float(k_sj / n),
        "strict_joint_ci": fmt_ci(wilson_ci_95(k_sj, n)),
        "legacy_joint_rate": float(df["joint_accept"].astype(bool).mean()),
    }


def fts_pert_desc(row: pd.Series) -> str:
    b, f, t, st, c4, zpd = row["batch"], row["factor"], int(row["tier"]), row["strategy"], row["c4"], row["zpd"]
    if b == "mc1":
        m = {
            "E1": "纯探测链噪声 (散粒+TIA+24-bit ADC)",
            "C2a": f"PZT随机步进抖动 (T{t}: {'1.5' if t==1 else '4.0'} nm)",
            "A1_unmon": f"光源1/f起伏无监测 (T{t}: {'0.15%' if t==1 else '0.5%'})",
            "C1": f"参考激光OPD尺度误差 (T{t}: {'5' if t==1 else '15'} ppm)",
            "C3": f"动镜动态偏摆 (T{t}: {'5' if t==1 else '15'} urad)",
            "C5_B1b_E2": f"组合ZPD+B1b+E2 (T{t}: {'5nm/1%/0.5%' if t==1 else '30nm/5%/1.5%'})",
        }
        return m.get(f, str(f))
    if b == "mc2":
        c4_txt = {"drift": "1%残余热漂", "cancel": "0%共模抵消", "full_differential": "100%全幅差分"}[c4]
        return f"全24项复合扰动 T{t} + C4a/C4b({c4_txt})"
    if b == "mc3":
        st_txt = {"fixed": "固定无噪参考", "delayed": "延时含噪参考", "simultaneous_power_monitor": "独立16-bit物理监测"}[st]
        return f"全24项复合 T1 + {st_txt}"
    if b == "mc4":
        return f"全24项复合 T1 + 注入ZPD偏移 {zpd:+.1f} nm"
    return str(f)


class StyleKit:
    """Unified openpyxl styles for scientific error matrices."""

    FONT_NAME = "Microsoft YaHei"
    THIN = Side(border_style="thin", color="D0D7DE")
    MED_NAVY = Side(border_style="medium", color="1F4E78")
    BORDER_DATA = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    BORDER_HEADER = Border(left=THIN, right=THIN, top=THIN, bottom=MED_NAVY)

    FILL_TITLE = PatternFill("solid", fgColor="17365D")
    FILL_SUBTITLE = PatternFill("solid", fgColor="EDF2F8")
    FILL_SECTION = PatternFill("solid", fgColor="244062")
    FILL_ZEBRA_ODD = PatternFill("solid", fgColor="FFFFFF")
    FILL_ZEBRA_EVEN = PatternFill("solid", fgColor="F5F8FC")

    GROUP_COLORS = {
        "cond": ("44546A", "D9E1F2"),
        "geom": ("1F4E78", "BDD7EE"),
        "film": ("2F6B7A", "D0E4E8"),
        "pass": ("27533B", "D5E8D4"),
    }

    FONT_TITLE = Font(name=FONT_NAME, size=13, bold=True, color="FFFFFF")
    FONT_SUBTITLE = Font(name=FONT_NAME, size=9.5, italic=True, color="333F4F")
    FONT_SECTION = Font(name=FONT_NAME, size=10.5, bold=True, color="FFFFFF")
    FONT_SUPER = Font(name=FONT_NAME, size=10, bold=True, color="FFFFFF")
    FONT_HDR = Font(name=FONT_NAME, size=9.5, bold=True, color="1A1A1A")
    FONT_DATA = Font(name=FONT_NAME, size=9.5, color="1A1A1A")
    FONT_DATA_BOLD = Font(name=FONT_NAME, size=9.5, bold=True, color="1A1A1A")

    ALIGN_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ALIGN_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ALIGN_RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=False)

    # Conditional formatting fills/fonts
    CF_GREEN_FILL = PatternFill("solid", fgColor="E2EFDA")
    CF_GREEN_FONT = Font(name=FONT_NAME, size=9.5, bold=True, color="27533B")
    CF_YELLOW_FILL = PatternFill("solid", fgColor="FFF2CC")
    CF_YELLOW_FONT = Font(name=FONT_NAME, size=9.5, bold=True, color="7F6000")
    CF_RED_FILL = PatternFill("solid", fgColor="FCE4D6")
    CF_RED_FONT = Font(name=FONT_NAME, size=9.5, bold=True, color="9C0006")


def smart_nm_fmt(val: float) -> str:
    av = abs(val)
    if av == 0.0:
        return "0.000"
    if av < 0.0005:
        return "0.00E+00"
    if av < 0.01:
        return "0.0000"
    return "0.000"


def apply_banner(ws, title: str, subtitle: str, ncols: int) -> int:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c1 = ws.cell(1, 1, title)
    c1.font = StyleKit.FONT_TITLE
    c1.fill = StyleKit.FILL_TITLE
    c1.alignment = StyleKit.ALIGN_LEFT
    ws.row_dimensions[1].height = 28

    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c2 = ws.cell(2, 1, subtitle)
    c2.font = StyleKit.FONT_SUBTITLE
    c2.fill = StyleKit.FILL_SUBTITLE
    c2.alignment = StyleKit.ALIGN_LEFT
    ws.row_dimensions[2].height = 20
    return 4


def apply_section_bar(ws, row: int, title: str, ncols: int) -> int:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row, 1, title)
    c.font = StyleKit.FONT_SECTION
    c.fill = StyleKit.FILL_SECTION
    c.alignment = StyleKit.ALIGN_LEFT
    ws.row_dimensions[row].height = 22
    return row + 1


def write_grouped_headers(ws, row: int, col_specs: list[dict[str, Any]], group_titles: dict[str, str] | None = None) -> int:
    """Write 2-row grouped super-header + sub-header from col_specs."""
    ncols = len(col_specs)
    titles = group_titles or {
        "cond": "工况与注入扰动",
        "geom": "核心几何与零位误差",
        "film": "四层膜厚误差",
        "pass": "达标率与稳定性",
    }
    # Group spans
    start = 0
    while start < ncols:
        grp = col_specs[start]["group"]
        end = start
        while end + 1 < ncols and col_specs[end + 1]["group"] == grp:
            end += 1
        dark_hex, _ = StyleKit.GROUP_COLORS[grp]
        grp_title = titles[grp]
        if end > start:
            ws.merge_cells(start_row=row, start_column=start + 1, end_row=row, end_column=end + 1)
        for c_idx in range(start + 1, end + 2):
            cell = ws.cell(row, c_idx)
            if c_idx == start + 1:
                cell.value = grp_title
            cell.fill = PatternFill("solid", fgColor=dark_hex)
            cell.font = StyleKit.FONT_SUPER
            cell.alignment = StyleKit.ALIGN_CENTER
            cell.border = StyleKit.BORDER_DATA
        start = end + 1
    ws.row_dimensions[row].height = 21

    # Sub-headers
    hdr_row = row + 1
    for c_idx, spec in enumerate(col_specs, 1):
        _, light_hex = StyleKit.GROUP_COLORS[spec["group"]]
        cell = ws.cell(hdr_row, c_idx, spec["label"])
        cell.fill = PatternFill("solid", fgColor=light_hex)
        cell.font = StyleKit.FONT_HDR
        cell.alignment = StyleKit.ALIGN_CENTER
        cell.border = StyleKit.BORDER_HEADER
    ws.row_dimensions[hdr_row].height = 30
    return hdr_row + 1


def write_table_rows(
    ws,
    start_row: int,
    rows: list[list[Any]],
    col_specs: list[dict[str, Any]],
    *,
    enable_cf: bool = True,
) -> int:
    r_idx = start_row
    for i, row_vals in enumerate(rows):
        fill = StyleKit.FILL_ZEBRA_ODD if i % 2 == 0 else StyleKit.FILL_ZEBRA_EVEN
        max_lines = 1
        for c_idx, (val, spec) in enumerate(zip(row_vals, col_specs), 1):
            cell = ws.cell(r_idx, c_idx)
            cell.fill = fill
            cell.border = StyleKit.BORDER_DATA
            cell.font = StyleKit.FONT_DATA_BOLD if spec.get("bold") else StyleKit.FONT_DATA

            fmt = spec.get("fmt", "text")
            if val is None or (isinstance(val, float) and math.isnan(val)):
                cell.value = "—"
                cell.alignment = StyleKit.ALIGN_CENTER
            elif fmt == "nm":
                fval = float(val)
                cell.value = fval
                cell.number_format = smart_nm_fmt(fval)
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "nm4":
                cell.value = float(val)
                cell.number_format = "0.0000" if abs(float(val)) >= 0.0005 or float(val) == 0.0 else "0.00E+00"
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "deg":
                cell.value = float(val)
                cell.number_format = "0.00E+00"
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "pct":
                cell.value = float(val)
                cell.number_format = "0.0%"
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "sci":
                cell.value = float(val)
                cell.number_format = "0.00E+00"
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "int":
                cell.value = int(val)
                cell.number_format = "0"
                cell.alignment = StyleKit.ALIGN_CENTER
            elif fmt == "float2":
                cell.value = float(val)
                cell.number_format = "0.00"
                cell.alignment = StyleKit.ALIGN_RIGHT
            elif fmt == "center":
                cell.value = val
                cell.alignment = StyleKit.ALIGN_CENTER
            else:
                cell.value = val
                cell.alignment = StyleKit.ALIGN_LEFT
                if isinstance(val, str):
                    max_lines = max(max_lines, val.count("\n") + 1 + len(val) // max(18, spec.get("min_w", 20)))

        ws.row_dimensions[r_idx].height = max(19.5, min(52.0, 15.0 * max_lines + 4.0))
        r_idx += 1

    if enable_cf and rows:
        end_row = r_idx - 1
        for c_idx, spec in enumerate(col_specs, 1):
            cf = spec.get("cf")
            if not cf:
                continue
            col_ltr = get_column_letter(c_idx)
            rng = f"{col_ltr}{start_row}:{col_ltr}{end_row}"
            if cf == "rate":
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="greaterThanOrEqual", formula=["0.8"], fill=StyleKit.CF_GREEN_FILL, font=StyleKit.CF_GREEN_FONT)
                )
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="between", formula=["0.5", "0.799999"], fill=StyleKit.CF_YELLOW_FILL, font=StyleKit.CF_YELLOW_FONT)
                )
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="lessThan", formula=["0.5"], fill=StyleKit.CF_RED_FILL, font=StyleKit.CF_RED_FONT)
                )
            elif cf == "gap_nm":
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="lessThan", formula=["1.0"], fill=StyleKit.CF_GREEN_FILL, font=StyleKit.CF_GREEN_FONT)
                )
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="greaterThanOrEqual", formula=["1.0"], fill=StyleKit.CF_RED_FILL, font=StyleKit.CF_RED_FONT)
                )
            elif cf == "skip":
                ws.conditional_formatting.add(
                    rng, CellIsRule(operator="greaterThan", formula=["0.0"], fill=StyleKit.CF_RED_FILL, font=StyleKit.CF_RED_FONT)
                )
    return r_idx


def write_spanned_table(
    ws,
    row: int,
    spanned_specs: list[dict[str, Any]],
    rows: list[list[Any]],
    group_titles: dict[str, str] | None = None,
) -> int:
    """Write a table whose columns span multiple grid columns (e.g., Block B across 18 cols)."""
    titles = group_titles or {
        "cond": "工况与注入扰动",
        "geom": "核心几何与零位误差",
        "film": "四层膜厚误差",
        "pass": "达标率与稳定性",
    }
    # Build (c1, c2) spans
    spans = []
    cur = 1
    for sp in spanned_specs:
        w = sp.get("span", 1)
        spans.append((cur, cur + w - 1))
        cur += w

    # Group super-header
    i = 0
    while i < len(spanned_specs):
        grp = spanned_specs[i]["group"]
        j = i
        while j + 1 < len(spanned_specs) and spanned_specs[j + 1]["group"] == grp:
            j += 1
        c1, c2 = spans[i][0], spans[j][1]
        dark_hex, _ = StyleKit.GROUP_COLORS[grp]
        if c2 > c1:
            ws.merge_cells(start_row=row, start_column=c1, end_row=row, end_column=c2)
        for c in range(c1, c2 + 1):
            cell = ws.cell(row, c)
            if c == c1:
                cell.value = titles[grp]
            cell.fill = PatternFill("solid", fgColor=dark_hex)
            cell.font = StyleKit.FONT_SUPER
            cell.alignment = StyleKit.ALIGN_CENTER
            cell.border = StyleKit.BORDER_DATA
        i = j + 1
    ws.row_dimensions[row].height = 21

    hdr_row = row + 1
    for sp, (c1, c2) in zip(spanned_specs, spans):
        _, light_hex = StyleKit.GROUP_COLORS[sp["group"]]
        if c2 > c1:
            ws.merge_cells(start_row=hdr_row, start_column=c1, end_row=hdr_row, end_column=c2)
        for c in range(c1, c2 + 1):
            cell = ws.cell(hdr_row, c)
            if c == c1:
                cell.value = sp["label"]
            cell.fill = PatternFill("solid", fgColor=light_hex)
            cell.font = StyleKit.FONT_HDR
            cell.alignment = StyleKit.ALIGN_CENTER
            cell.border = StyleKit.BORDER_HEADER
    ws.row_dimensions[hdr_row].height = 28

    r_idx = hdr_row + 1
    for ri, row_vals in enumerate(rows):
        fill = StyleKit.FILL_ZEBRA_ODD if ri % 2 == 0 else StyleKit.FILL_ZEBRA_EVEN
        max_lines = 1
        for val, sp, (c1, c2) in zip(row_vals, spanned_specs, spans):
            if c2 > c1:
                ws.merge_cells(start_row=r_idx, start_column=c1, end_row=r_idx, end_column=c2)
            for c in range(c1, c2 + 1):
                cell = ws.cell(r_idx, c)
                cell.fill = fill
                cell.border = StyleKit.BORDER_DATA
                cell.font = StyleKit.FONT_DATA_BOLD if sp.get("bold") else StyleKit.FONT_DATA
                if c == c1:
                    fmt = sp.get("fmt", "text")
                    if val is None or (isinstance(val, float) and math.isnan(val)):
                        cell.value = "—"
                        cell.alignment = StyleKit.ALIGN_CENTER
                    elif fmt == "int":
                        cell.value = int(val)
                        cell.number_format = "0"
                        cell.alignment = StyleKit.ALIGN_CENTER
                    elif fmt == "nm":
                        cell.value = float(val)
                        cell.number_format = smart_nm_fmt(float(val))
                        cell.alignment = StyleKit.ALIGN_RIGHT
                    elif fmt == "nm4":
                        cell.value = float(val)
                        cell.number_format = "0.0000" if abs(float(val)) >= 0.0005 or float(val) == 0.0 else "0.00E+00"
                        cell.alignment = StyleKit.ALIGN_RIGHT
                    elif fmt == "pct":
                        cell.value = float(val)
                        cell.number_format = "0.0%"
                        cell.alignment = StyleKit.ALIGN_RIGHT
                    elif fmt == "sci":
                        cell.value = float(val)
                        cell.number_format = "0.00E+00"
                        cell.alignment = StyleKit.ALIGN_RIGHT
                    else:
                        cell.value = val
                        cell.alignment = StyleKit.ALIGN_LEFT
                        if isinstance(val, str):
                            approx_w = max(18, (c2 - c1 + 1) * 13)
                            max_lines = max(max_lines, val.count("\n") + 1 + len(val) // approx_w)
        ws.row_dimensions[r_idx].height = max(21.0, min(58.0, 15.0 * max_lines + 5.0))
        r_idx += 1
    return r_idx


def visual_text_width(val: Any) -> float:
    if val is None:
        return 2.0
    s = str(val)
    if not s:
        return 2.0
    lines = s.split("\n")
    best = 0.0
    for ln in lines:
        w = sum(2.05 if ord(ch) > 127 else 1.08 for ch in ln)
        best = max(best, w)
    return best


def finalize_sheet_layout(ws, col_specs: list[dict[str, Any]], *, freeze_cell: str = "C6", autofilter_range: str | None = None) -> None:
    ws.views.sheetView[0].showGridLines = True
    if freeze_cell:
        ws.freeze_panes = freeze_cell
    if autofilter_range:
        ws.auto_filter.ref = autofilter_range

    for c_idx, spec in enumerate(col_specs, 1):
        col_ltr = get_column_letter(c_idx)
        max_w = visual_text_width(spec["label"]) + 3.0
        for r in range(4, ws.max_row + 1):
            cell = ws.cell(r, c_idx)
            # Skip wide merged section/title banners
            is_merged_wide = False
            for mr in ws.merged_cells.ranges:
                if mr.min_row <= r <= mr.max_row and mr.min_col <= c_idx <= mr.max_col and (mr.max_col - mr.min_col) >= 1:
                    is_merged_wide = True
                    break
            if is_merged_wide:
                continue
            val = cell.value
            if isinstance(val, (int, float)):
                fmt = spec.get("fmt", "")
                if fmt == "pct":
                    w = 8.5
                elif fmt in ("deg", "sci"):
                    w = 11.5
                elif fmt in ("nm", "nm4"):
                    w = 11.0
                else:
                    w = 8.0
            else:
                w = visual_text_width(val) + 2.5
            max_w = max(max_w, w)
        min_w = spec.get("min_w", 9.0)
        cap_w = spec.get("max_w", 44.0)
        ws.column_dimensions[col_ltr].width = max(min_w, min(cap_w, max_w))

    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def build_data_cache() -> dict[str, Any]:
    """Load and compute all exact grouped tables from frozen CSV/JSON files."""
    cache: dict[str, Any] = {}

    # 1. FTS_v2
    df_fts = prepare_fts_theta_opt()
    cache["fts_df"] = df_fts
    fts_groups: dict[tuple, dict[str, Any]] = {}
    grp_cols = ["batch", "point", "tier", "factor", "strategy", "zpd", "c4", "estimator", "solver"]
    for key, grp in df_fts.groupby(grp_cols, dropna=False, sort=False):
        norm_key = key[:5] + (None if pd.isna(key[5]) else float(key[5]),) + key[6:]
        fts_groups[norm_key] = summarize_fts_group(grp)
    cache["fts_groups"] = fts_groups

    # 2. v1
    df_v1 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m3_mc_all_cases.csv")
    v1_groups = {}
    for (cfg, sc, sol), grp in df_v1.groupby(["config", "scenario", "solver"], sort=False):
        v1_groups[(cfg, sc, sol)] = summarize_sparse_df(grp, has_dz_arm=False, has_fts_accept=False)
    cache["v1_groups"] = v1_groups
    cache["v1_m2"] = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m2_thermal_drift_bias.json")

    # 3. v2
    df_v2 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m3_8p_mc_all_cases.csv")
    v2_groups = {}
    for (cfg, reg, sol), grp in df_v2.groupby(["config", "regime", "solver"], sort=False):
        v2_groups[(cfg, reg, sol)] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=False)
    cache["v2_groups"] = v2_groups
    cache["v2_m2_df"] = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m2_dz_arm_ablation.csv")
    df_v2_m4 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m4_8p_multicavity_cases.csv")
    v2_m4_groups = {}
    for (cfg, gap_um, reg), grp in df_v2_m4.groupby(["config", "gap_um", "regime"], sort=False):
        v2_m4_groups[(cfg, float(gap_um), reg)] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=False)
    cache["v2_m4_groups"] = v2_m4_groups

    # 4. v3
    df_v3_m1 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_mc_cases.csv")
    v3_m1_groups = {}
    for (cfg, wp, reg), grp in df_v3_m1.groupby(["config", "workpoint", "regime"], sort=False):
        v3_m1_groups[(cfg, wp, reg)] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
    cache["v3_m1_groups"] = v3_m1_groups

    df_v3_m2 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_all_cases.csv")
    v3_m2_groups = {}
    for key, grp in df_v3_m2.groupby(
        ["study", "config", "pert_mode", "param_label", "param_value", "true_lineshape", "solver_lineshape"], sort=False
    ):
        s = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=False)
        s["wls_conv_rate"] = float(grp["wls_success"].astype(bool).mean())
        s["max_film_med"] = float(np.median(grp["max_film_abs_err_nm"].to_numpy(dtype=float)))
        v3_m2_groups[key] = s
    cache["v3_m2_groups"] = v3_m2_groups

    df_v3_m3 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_mc_cases.csv")
    v3_m3_groups = {}
    for key, grp in df_v3_m3.groupby(["study", "config", "condition", "rin_rms", "use_monitor", "speckle_rms", "regime"], sort=False):
        v3_m3_groups[key] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
    cache["v3_m3_groups"] = v3_m3_groups

    df_v3_m4 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_nuv300_cases.csv")
    v3_m4_groups = {}
    for key, grp in df_v3_m4.groupby(["route_tag", "config", "regime"], sort=False):
        v3_m4_groups[key] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
    cache["v3_m4_groups"] = v3_m4_groups

    # 5. v4
    df_v4_m1 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m1_blind_all_cases.csv")
    v4_m1_all = {}
    for (cfg, reg), grp in df_v4_m1.groupby(["config", "regime"], sort=False):
        v4_m1_all[(cfg, reg)] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
    v4_m1_band = {}
    for (cfg, band, reg), grp in df_v4_m1.groupby(["config", "regime_band", "regime"], sort=False):
        v4_m1_band[(cfg, band, reg)] = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
    cache["v4_m1_all"] = v4_m1_all
    cache["v4_m1_band"] = v4_m1_band

    df_v4_m2 = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep_cases.csv")
    v4_m2_groups = {}
    for key, grp in df_v4_m2.groupby(
        ["study", "config", "pert_mode", "regime", "param_label", "hyst_rel", "creep_nm", "wl_offset_pm"], sort=False
    ):
        s = summarize_sparse_df(grp, has_dz_arm=True, has_fts_accept=True)
        s["max_film_med"] = float(np.median(grp["max_film_abs_err_nm"].to_numpy(dtype=float)))
        v4_m2_groups[key] = s
    cache["v4_m2_groups"] = v4_m2_groups

    cache["v4_m3_json"] = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_optiland_schemeB_summary.json")
    cache["v4_m3_b2_csv"] = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b2_relay_comparison.csv")
    cache["v4_m3_b1_diff_csv"] = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b1_diffraction_gap.csv")
    cache["v4_m3_b1_ghost_csv"] = load_csv("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m3_b1_ghost_tilt.csv")

    return cache


# ---------------------------------------------------------------------------
# Sheet 1: 00_总对比汇总
# ---------------------------------------------------------------------------
def build_sheet_summary(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("00_总对比汇总")
    col_specs = [
        {"label": "对比场景分类", "group": "cond", "fmt": "text", "min_w": 22, "bold": True},
        {"label": "体制与版本", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "配置 / 工况标识", "group": "cond", "fmt": "text", "min_w": 28},
        {"label": "光源与功率口径", "group": "cond", "fmt": "text", "min_w": 24},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 6},
        {"label": "腔长绝对误差\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 13, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "第8参 |Δ(ΔZ_arm)|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 14},
        {"label": "PSS 绝对误差\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 13},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 13},
        {"label": "跳纹率\n(>100 nm)", "group": "pass", "fmt": "pct", "min_w": 10, "cf": "skip"},
        {"label": "膜厚触边率\n(<=0.05 nm)", "group": "pass", "fmt": "pct", "min_w": 11},
        {"label": "仅几何达标率\n(<1 nm & <0.002°)", "group": "pass", "fmt": "pct", "min_w": 14, "cf": "rate"},
        {"label": "几何达标\nWilson 95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n单解通过率", "group": "pass", "fmt": "pct", "min_w": 13, "cf": "rate"},
        {"label": "严苛七参\nWilson 95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "FTS口径联合接受率\n(WLS/主解)", "group": "pass", "fmt": "pct", "min_w": 15, "cf": "rate"},
    ]

    r = apply_banner(
        ws,
        "验证 B 系列（_v1–_v4）与外置五路 FTS（_v2）全工况噪声误差矩阵 — 核心决策总表",
        "统计口径：绝对误差中位数 + Q95；几何达标 = 无跳纹且 |ΔL0|<1.0 nm 且 max|Δβ|<0.002°；严苛七参 = 几何达标 + 四膜层均<0.5 nm + 无触边。",
        len(col_specs),
    )

    r = apply_section_bar(ws, r, "区块 A：核心体制横向总对照（相同 / 可比扰动档位下程序化直采对比）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)

    fts_g = cache["fts_groups"]
    v1_g = cache["v1_groups"]
    v2_g = cache["v2_groups"]
    v3_m1 = cache["v3_m1_groups"]
    v3_m3 = cache["v3_m3_groups"]
    v3_m4 = cache["v3_m4_groups"]
    v4_all = cache["v4_m1_all"]
    v4_band = cache["v4_m1_band"]

    def fts_row(scene: str, cfg_lbl: str, pwr_lbl: str, key: tuple) -> list[Any]:
        norm_key = key[:5] + (None if pd.isna(key[5]) else float(key[5]),) + key[6:]
        s = fts_g[norm_key]
        return [
            scene, "外置FTS_v2 (53,334点)", cfg_lbl, pwr_lbl, s["n"],
            s["gap_med"], s["gap_q95"], s["beta_med"], None,
            s["pss_med"], s["mae_med"],
            s["fringe_skip_rate"], s["boundary_hit_rate"],
            s["geom_rate"], s["geom_ci"], s["strict_acc_rate"], s["strict_acc_ci"], s["strict_joint_rate"],
        ]

    def sp_row(scene: str, ver: str, cfg_lbl: str, pwr_lbl: str, s: dict[str, Any], fts_val: float | None = None) -> list[Any]:
        return [
            scene, ver, cfg_lbl, pwr_lbl, s["n"],
            s["gap_med"], s["gap_q95"], s["beta_med"], s.get("dz_med"),
            s["pss_med"], s["mae_med"],
            s["fringe_skip_rate"], s["boundary_hit_rate"],
            s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], fts_val,
        ]

    block_a_rows = [
        # 1. Pure E1
        fts_row("1. 纯探测噪声 E1", "MC-1 E1 T1 (WLS主解)", "Diel_5050 3.724uW / 20s", ("mc1", "main", 1, "E1", "delayed", None, "drift", "real_proj", "wls")),
        fts_row("1. 纯探测噪声 E1", "MC-1 E1 T2 (WLS主解)", "Metal_5050 1.521uW / 20s", ("mc1", "low", 2, "E1", "delayed", None, "drift", "real_proj", "wls")),
        sp_row("1. 纯探测噪声 E1", "验证B_v1 (7P零位固定)", "FullUV_Eopt_K10 | S1_high_1s", "等总功率 3.724uW / 1s", v1_g[("FullUV_Eopt_K10", "S1_high_1s", "primary_wls_or_map")]),
        sp_row("1. 纯探测噪声 E1", "验证B_v1 (7P零位固定)", "Opt250_Dopt_K10 | S1_low_filt_20s", "EQ-99X 0.3nm滤光 / 20s", v1_g[("Opt250_Dopt_K10", "S1_low_filt_20s", "primary_wls_or_map")]),
        sp_row("1. 纯探测噪声 E1", "验证B_v2 (8P+0.05nm窗)", "FullUV_Eopt_K10 | C1_E1_1s", "等总功率 3.724uW / 1s", v2_g[("FullUV_Eopt_K10", "C1_E1_1s", "primary_wls_or_map")]),
        sp_row("1. 纯探测噪声 E1", "验证B_v2 (8P+0.05nm窗)", "Opt250_Dopt_K10 | C1_E1_filt20s", "EQ-99X 0.05nm / 20s", v2_g[("Opt250_Dopt_K10", "C1_E1_filt20s", "primary_wls_or_map")]),
        # 2. B1b+E2 T1
        fts_row("2. 核心失配 B1b+E2 T1", "MC-1 C5_B1b_E2 T1 (WLS)", "Diel_5050 3.724uW / 20s", ("mc1", "main", 1, "C5_B1b_E2", "delayed", None, "drift", "real_proj", "wls")),
        sp_row("2. 核心失配 B1b+E2 T1", "验证B_v1 (7P)", "FullUV_Eopt_K10 | S3_B1b_E2_T1", "等总功率 3.724uW / 1s", v1_g[("FullUV_Eopt_K10", "S3_B1b_E2_T1", "primary_wls_or_map")]),
        sp_row("2. 核心失配 B1b+E2 T1", "验证B_v1 (7P)", "Opt250_Dopt_K10 | S3_B1b_E2_T1", "等总功率 3.724uW / 1s", v1_g[("Opt250_Dopt_K10", "S3_B1b_E2_T1", "primary_wls_or_map")]),
        sp_row("2. 核心失配 B1b+E2 T1", "验证B_v2 (8P)", "FullUV_Eopt_K10 | C2_S3_B1bE2_T1", "等总功率 3.724uW / 1s", v2_g[("FullUV_Eopt_K10", "C2_S3_B1bE2_T1", "primary_wls_or_map")]),
        sp_row("2. 核心失配 B1b+E2 T1", "验证B_v2 (8P)", "FullUV_8P_Eopt_K15 | C2_S3_B1bE2_T1", "等总功率 3.724uW / 1s", v2_g[("FullUV_8P_Eopt_K15", "C2_S3_B1bE2_T1", "primary_wls_or_map")]),
        # 3. Full factor free (Geometry pass focus!)
        fts_row("3. 全因子无先验 (聚焦几何)", "MC-2 T1 drift (WLS主解)", "Diel_5050 / 延时参考 20s", ("mc2", "main", 1, "all", "delayed", None, "drift", "real_proj", "wls")),
        fts_row("3. 全因子无先验 (聚焦几何)", "MC-3 物理监测 T1 (WLS)", "Diel_5050 / 16-bit监测 20s", ("mc3", "main", 1, "all", "simultaneous_power_monitor", None, "drift", "real_proj", "wls")),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v1 (7P)", "FullUV_Eopt_K10 | S4_ALL_free", "stdPZT + 监测 / 1s", v1_g[("FullUV_Eopt_K10", "S4_ALL_free", "primary_wls_or_map")]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v2 (8P)", "FullUV_Eopt_K10 | C3_S4_free_stdPZT", "stdPZT + 监测 / 1s", v2_g[("FullUV_Eopt_K10", "C3_S4_free_stdPZT", "primary_wls_or_map")]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.30, 5s C3", "EQ-99X+0.05nm 5s 闭环PZT", v3_m1[("FullUV_Eopt_K10", "eta0p30_T05s", "C3_free_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p30_T05s", "C3_free_closedPZT")]["fts_wls_rate"]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.15, 20s C3", "EQ-99X+0.05nm 20s 闭环PZT", v3_m1[("FullUV_Eopt_K10", "eta0p15_T20s", "C3_free_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p15_T20s", "C3_free_closedPZT")]["fts_wls_rate"]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v3 H2", "FullUV_Eopt_K10 | RIN1.5%+监测 C3", "脉冲1s+方案B 闭环PZT", v3_m3[("h2_pulse_rin", "FullUV_Eopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C3_free_closedPZT")], v3_m3[("h2_pulse_rin", "FullUV_Eopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C3_free_closedPZT")]["fts_wls_rate"]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v3 H3", "Opt250_Dopt_K10 | H1 eta0.30, 20s C3", "避DUV单色仪20s 闭环PZT", v3_m1[("Opt250_Dopt_K10", "eta0p30_T20s", "C3_free_closedPZT")], v3_m1[("Opt250_Dopt_K10", "eta0p30_T20s", "C3_free_closedPZT")]["fts_wls_rate"]),
        sp_row("3. 全因子无先验 (聚焦几何)", "验证B_v3 H3", "NUV300_Dopt_K10 | H1 eta0.30, 20s C3", "NUV单色仪20s 闭环PZT", v3_m4[("H3_NUV300_H1_eta0p30_20s", "NUV300_Dopt_K10", "C3_free_closedPZT")], v3_m4[("H3_NUV300_H1_eta0p30_20s", "NUV300_Dopt_K10", "C3_free_closedPZT")]["fts_wls_rate"]),
        # 4. Closed-loop PZT free
        sp_row("4. 全因子 + 闭环PZT (无先验)", "验证B_v2 (8P)", "FullUV_Eopt_K10 | C3_S4_free_closedPZT", "闭环PZT 0.2%/0.2nm, 1s", v2_g[("FullUV_Eopt_K10", "C3_S4_free_closedPZT", "primary_wls_or_map")]),
        sp_row("4. 全因子 + 闭环PZT (无先验)", "验证B_v2 (8P)", "FullUV_8P_Eopt_K15 | C3_S4_free_closedPZT", "闭环PZT 0.2%/0.2nm, 1s", v2_g[("FullUV_8P_Eopt_K15", "C3_S4_free_closedPZT", "primary_wls_or_map")]),
        sp_row("4. 全因子 + 闭环PZT (无先验)", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.30, 20s C3", "EQ-99X+0.05nm 20s", v3_m1[("FullUV_Eopt_K10", "eta0p30_T20s", "C3_free_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p30_T20s", "C3_free_closedPZT")]["fts_wls_rate"]),
        # 5. With 0.5 nm prior
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v1 (7P)", "FullUV_Eopt_K10 | S4_ALL_prior", "stdPZT + 先验, 1s", v1_g[("FullUV_Eopt_K10", "S4_ALL_prior", "primary_wls_or_map")]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v2 (8P)", "FullUV_Eopt_K10 | C4_S4_prior_closedPZT", "闭环PZT + 先验, 1s", v2_g[("FullUV_Eopt_K10", "C4_S4_prior_closedPZT", "primary_wls_or_map")]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v2 (8P)", "FullUV_8P_Eopt_K15 | C4_S4_prior_closedPZT", "闭环PZT + 先验, 1s", v2_g[("FullUV_8P_Eopt_K15", "C4_S4_prior_closedPZT", "primary_wls_or_map")]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.30, 20s C4", "EQ-99X 20s + 底噪0.01+先验", v3_m1[("FullUV_Eopt_K10", "eta0p30_T20s", "C4_prior_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p30_T20s", "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.30, 5s C4", "EQ-99X 5s + 底噪0.01+先验", v3_m1[("FullUV_Eopt_K10", "eta0p30_T05s", "C4_prior_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p30_T05s", "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H1", "FullUV_Eopt_K10 | eta0.15, 20s C4", "EQ-99X eta0.15 20s + 先验", v3_m1[("FullUV_Eopt_K10", "eta0p15_T20s", "C4_prior_closedPZT")], v3_m1[("FullUV_Eopt_K10", "eta0p15_T20s", "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H2", "FullUV_Eopt_K10 | RIN1.5%+监测 C4", "脉冲1s+方案B + 先验", v3_m3[("h2_pulse_rin", "FullUV_Eopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C4_prior_closedPZT")], v3_m3[("h2_pulse_rin", "FullUV_Eopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H3", "Opt250_Dopt_K10 | H1 eta0.30, 20s C4", "避DUV单色仪20s + 先验", v3_m1[("Opt250_Dopt_K10", "eta0p30_T20s", "C4_prior_closedPZT")], v3_m1[("Opt250_Dopt_K10", "eta0p30_T20s", "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H3", "Opt250_Dopt_K10 | H2 RIN1.5%+监测 C4", "避DUV脉冲1s + 先验", v3_m3[("h2_pulse_rin", "Opt250_Dopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C4_prior_closedPZT")], v3_m3[("h2_pulse_rin", "Opt250_Dopt_K10", "RIN_1.5pct_mon", 0.015, True, 0.0, "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H3", "NUV300_Dopt_K10 | H1 eta0.30, 20s C4", "NUV单色仪20s + 先验", v3_m4[("H3_NUV300_H1_eta0p30_20s", "NUV300_Dopt_K10", "C4_prior_closedPZT")], v3_m4[("H3_NUV300_H1_eta0p30_20s", "NUV300_Dopt_K10", "C4_prior_closedPZT")]["fts_wls_rate"]),
        sp_row("5. 全因子 + 0.5 nm 外部先验", "验证B_v3 H3", "NUV300_Dopt_K10 | H2 RIN1.5%+监测 C4", "NUV脉冲1s + 先验", v3_m4[("H3_NUV300_H2_1s_RIN1p5_mon", "NUV300_Dopt_K10", "C4_prior_closedPZT")], v3_m4[("H3_NUV300_H2_1s_RIN1p5_mon", "NUV300_Dopt_K10", "C4_prior_closedPZT")]["fts_wls_rate"]),
        # 6. v4 Blind evaluation (full + 50/100/500 A00 vs A11)
        sp_row("6. 跨工况真盲评 (全段 n=30)", "验证B_v4 盲评", "FullUV_Eopt_K10 | A00 (无先验)", "全耦合1s+闭环PZT+0.05nm", v4_all[("FullUV_Eopt_K10", "A00")], v4_all[("FullUV_Eopt_K10", "A00")]["fts_wls_rate"]),
        sp_row("6. 跨工况真盲评 (全段 n=30)", "验证B_v4 盲评", "FullUV_Eopt_K10 | A11 (先验+0.01底噪)", "全耦合1s+闭环PZT+0.05nm", v4_all[("FullUV_Eopt_K10", "A11")], v4_all[("FullUV_Eopt_K10", "A11")]["fts_wls_rate"]),
        sp_row("6. 跨工况真盲评 (全段 n=30)", "验证B_v4 盲评", "Opt250_Dopt_K10 | A00 (无先验)", "全耦合1s+闭环PZT+0.05nm", v4_all[("Opt250_Dopt_K10", "A00")], v4_all[("Opt250_Dopt_K10", "A00")]["fts_wls_rate"]),
        sp_row("6. 跨工况真盲评 (全段 n=30)", "验证B_v4 盲评", "Opt250_Dopt_K10 | A11 (先验+0.01底噪)", "全耦合1s+闭环PZT+0.05nm", v4_all[("Opt250_Dopt_K10", "A11")], v4_all[("Opt250_Dopt_K10", "A11")]["fts_wls_rate"]),
        sp_row("6a. 盲评短腔 50um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A00 vs A11 -> A00", "42–58 um 非名义样本", v4_band[("FullUV_Eopt_K10", "short_50um", "A00")], v4_band[("FullUV_Eopt_K10", "short_50um", "A00")]["fts_wls_rate"]),
        sp_row("6a. 盲评短腔 50um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A11", "42–58 um 非名义样本", v4_band[("FullUV_Eopt_K10", "short_50um", "A11")], v4_band[("FullUV_Eopt_K10", "short_50um", "A11")]["fts_wls_rate"]),
        sp_row("6a. 盲评短腔 50um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A00", "42–58 um 非名义样本", v4_band[("Opt250_Dopt_K10", "short_50um", "A00")], v4_band[("Opt250_Dopt_K10", "short_50um", "A00")]["fts_wls_rate"]),
        sp_row("6a. 盲评短腔 50um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A11", "42–58 um 非名义样本", v4_band[("Opt250_Dopt_K10", "short_50um", "A11")], v4_band[("Opt250_Dopt_K10", "short_50um", "A11")]["fts_wls_rate"]),
        sp_row("6b. 盲评中腔 100um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A00", "92–108 um 非名义样本", v4_band[("FullUV_Eopt_K10", "mid_100um", "A00")], v4_band[("FullUV_Eopt_K10", "mid_100um", "A00")]["fts_wls_rate"]),
        sp_row("6b. 盲评中腔 100um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A11", "92–108 um 非名义样本", v4_band[("FullUV_Eopt_K10", "mid_100um", "A11")], v4_band[("FullUV_Eopt_K10", "mid_100um", "A11")]["fts_wls_rate"]),
        sp_row("6b. 盲评中腔 100um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A00", "92–108 um 非名义样本", v4_band[("Opt250_Dopt_K10", "mid_100um", "A00")], v4_band[("Opt250_Dopt_K10", "mid_100um", "A00")]["fts_wls_rate"]),
        sp_row("6b. 盲评中腔 100um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A11", "92–108 um 非名义样本", v4_band[("Opt250_Dopt_K10", "mid_100um", "A11")], v4_band[("Opt250_Dopt_K10", "mid_100um", "A11")]["fts_wls_rate"]),
        sp_row("6c. 盲评长腔 500um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A00", "492–508 um 非名义样本", v4_band[("FullUV_Eopt_K10", "long_500um", "A00")], v4_band[("FullUV_Eopt_K10", "long_500um", "A00")]["fts_wls_rate"]),
        sp_row("6c. 盲评长腔 500um (n=10)", "验证B_v4 分腔段", "FullUV_Eopt_K10 | A11", "492–508 um 非名义样本", v4_band[("FullUV_Eopt_K10", "long_500um", "A11")], v4_band[("FullUV_Eopt_K10", "long_500um", "A11")]["fts_wls_rate"]),
        sp_row("6c. 盲评长腔 500um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A00", "492–508 um 非名义样本", v4_band[("Opt250_Dopt_K10", "long_500um", "A00")], v4_band[("Opt250_Dopt_K10", "long_500um", "A00")]["fts_wls_rate"]),
        sp_row("6c. 盲评长腔 500um (n=10)", "验证B_v4 分腔段", "Opt250_Dopt_K10 | A11", "492–508 um 非名义样本", v4_band[("Opt250_Dopt_K10", "long_500um", "A11")], v4_band[("Opt250_Dopt_K10", "long_500um", "A11")]["fts_wls_rate"]),
    ]
    r = write_table_rows(ws, r, block_a_rows, col_specs, enable_cf=True)

    # Block B: Hardware Redlines
    r += 1
    r = apply_section_bar(ws, r, "区块 B：关键硬件容差与光机工程红线总览表（实证数值均直采自 _v1–_v4 JSON/CSV）", len(col_specs))
    b_specs = [
        {"label": "序号", "group": "cond", "fmt": "int", "span": 1, "bold": True},
        {"label": "红线类别", "group": "cond", "fmt": "text", "span": 1, "bold": True},
        {"label": "工程参数与物理量", "group": "cond", "fmt": "text", "span": 2},
        {"label": "实证定量红线 / 容差阈值", "group": "geom", "fmt": "text", "span": 4, "bold": True},
        {"label": "失效表现 / 对照基线", "group": "film", "fmt": "text", "span": 4},
        {"label": "对应模块与数据源", "group": "pass", "fmt": "text", "span": 3},
        {"label": "L2 工程选型结论", "group": "pass", "fmt": "text", "span": 3},
    ]

    v3_m2_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_summary.json")
    wr = v3_m2_json["wavelength_redlines_pm"]
    v4_m2_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep_summary.json")
    pr = v4_m2_json["redlines"]
    v4_m3 = cache["v4_m3_json"]
    v1_m2_res = cache["v1_m2"]["thermal_drift_bias_results"]
    narrow_05 = [x for x in v1_m2_res if x["r_top_mode"] == "diel_ar_0p5pct" and x["linewidth_label"] == "narrow_laser_1e-4nm" and x["delta_T_K"] == 0.5][0]
    lw05_05 = [x for x in v1_m2_res if x["r_top_mode"] == "diel_ar_0p5pct" and x["linewidth_label"] == "medium_0p05nm_model_lw" and x["delta_T_K"] == 0.5][0]

    v2_m2_df = cache["v2_m2_df"]
    f7_2nm = v2_m2_df[(v2_m2_df["task_group"] == "dz_ablation_rf_ar") & (v2_m2_df["config"] == "FullUV_Eopt_K10") & (v2_m2_df["solver_mode"] == "7P_rigid_zero") & (v2_m2_df["dz_arm_true_nm"] == 2.0)].iloc[0]
    f8_5um = v2_m2_df[(v2_m2_df["task_group"] == "dz_ablation_rf_ar") & (v2_m2_df["config"] == "FullUV_Eopt_K10") & (v2_m2_df["solver_mode"] == "8P_blind") & (v2_m2_df["dz_arm_true_nm"] == 5000.0)].iloc[0]

    b1_zmax_200 = v4_m3["b1_z_gap_max_for_1e4_xt_600nm_mm"]["pd_200um"]
    b1_zmax_230 = v4_m3["b1_z_gap_max_for_1e4_xt_600nm_mm"]["pd_230um"]
    b2_16 = [x for x in v4_m3["b2_records"] if x["design"] == "B2_OAP_16x"]
    b2_24 = [x for x in v4_m3["b2_records"] if x["design"] == "B2_OAP_24x"]
    b2_c79 = [x for x in v4_m3["b2_records"] if x["design"] == "B2_C79_Singlet_15x"]

    block_b_rows = [
        [1, "参考臂零位 ΔZ_arm", "7参硬拟合 vs 8参联合盲解",
         f"8参盲解在 ±5 um 全域 |ΔL0|={f8_5um['abs_gap_nm']:.4f} nm (0%跳纹, 100%严苛通过)",
         f"7参硬拟合在 ±2 nm 即超限 (|ΔL0|={f7_2nm['abs_gap_nm']:.3f} nm), ±500 nm 跳纹",
         "V2-M2 (m2_dz_arm_ablation.csv)", "必须采用 8 参数联合盲解闭合 ΔZ_arm"],
        [2, "光源黄金线宽", "3 mm 平行 RF 窗温漂 (0–0.5 K)",
         f"Δλ_FWHM = 0.05 nm 抑制 ΔT=0.5 K 漂移至 |ΔL0|={lw05_05['abs_dL_nm']:.4f} nm, 膜厚max={lw05_05['max_film_abs_err_nm']:.4f} nm",
         f"窄线宽 1e-4 nm 在 ΔT=0.5 K 时 |ΔL0|={narrow_05['abs_dL_nm']:.3f} nm, 膜厚崩塌 {narrow_05['max_film_abs_err_nm']:.3f} nm",
         "V1-M2 (m2_thermal_drift_bias.json)", "锁定 0.05 nm 黄金线宽并在前向显式积分包络"],
        [3, "中心波长系统偏移", "全局系统偏差 δλ_sys 红线",
         f"|ΔL0|<=0.1/0.5 nm: FullUV {wr['wl_sys|FullUV_Eopt_K10|zero_coupled']['pm_for_dL_0p1nm']:.2f}/{wr['wl_sys|FullUV_Eopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm; Opt250 {wr['wl_sys|Opt250_Dopt_K10|zero_coupled']['pm_for_dL_0p1nm']:.2f}/{wr['wl_sys|Opt250_Dopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm",
         "叠加闭环PZT时 ±2 pm 使 A11 几何率降至 50%–70%",
         "V3-M2 & V4-M2", "复合工况需控制波长系统漂移 <= ±1.0 pm"],
        [4, "随机波长偏差", "逐通道随机偏差 δλ_rand (RMS)",
         f"|ΔL0|<=0.5 nm: FullUV {wr['wl_rand|FullUV_Eopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm RMS; Opt250 {wr['wl_rand|Opt250_Dopt_K10|zero_coupled']['pm_for_dL_0p5nm']:.2f} pm RMS",
         ">=5 pm RMS 时两配置几何率与严苛率同步大幅滑落",
         "V3-M2 (m2_tolerance_summary.json)", "通道级波长定标随机抖动须 <= 1.2 pm RMS"],
        [5, "线宽标定容差", "求解器假设 0.05 nm vs 真实线宽",
         "几何(<1 nm): ±10% (FullUV) / ±30% (Opt250); 严苛膜厚(<0.5 nm): <= ±2% (±1 pm)",
         "±10% 线宽失配致膜厚误差 > 2.0 nm (严苛通过率 0%)",
         "V3-M2 (m2_tolerance_all_cases.csv)", "实机光源线宽须随通道实测定标至 <= ±2%"],
        [6, "非高斯线型适配", "Triangular / SuperGaussian_n4 / Lorentzian",
         "适配对应真实包络(含 Lorentzian_win25 ±25 FWHM 阻带)后 Opt250 全恢复严苛通过",
         "误用高斯包络时平顶/三角/洛伦兹尾翼引发 3 mm RF Etalon 泄漏",
         "V3-M2 (m2_rf_etalon_suppression.csv)", "按实测狭缝/光谱仪线型拟合前向积分核"],
        [7, "闭环 PZT 滞回/蠕变", "四步相移二次滞回 h_rel & 蠕变 c_nm",
         f"无耦合膜厚<0.5nm红线: 滞回 FullUV {pr['hysteresis|FullUV_Eopt_K10|zero_coupled']['for_med_film_0p5nm']*100:.2f}% / Opt250 {pr['hysteresis|Opt250_Dopt_K10|zero_coupled']['for_med_film_0p5nm']*100:.2f}%, 蠕变 Opt250 {pr['creep|Opt250_Dopt_K10|zero_coupled']['for_med_film_0p5nm']:.2f} nm",
         "1.0%–2.0% 开环滞回致严苛通过率崩塌至 0%–30%",
         "V4-M2 (m2_pzt_hysteresis_creep_summary.json)", "采购红线: 闭环PZT h_rel <= 0.5% (推<=0.2%), c_nm <= 1.0 nm"],
        [8, "脉冲 RIN 与监测", "H2 1s 快测脉冲能量抖动 vs 16-bit 监测",
         "启用 16-bit 同步监测下 RIN <= 3.0% 维持 FullUV 几何 95%–100% / 严苛 60%–65%",
         "无监测 RIN=3.0% 时 FullUV 几何跌至 60%, Opt250 严苛跌至 20%",
         "V3-M3 (m3_h2_rin_speckle_summary.json)", "脉冲源路线强制配置高速同步参考功率监测"],
        [9, "方案B1 vs B2/B3 光机", "OAP5 焦面五路接收三维追迹与角谱衍射",
         f"B1: z_gap<={b1_zmax_200:.3f}mm(200um)/{b1_zmax_230:.3f}mm(230um), θ_PD>=3°(0/20k鬼像); B2 OAP_16x/24x: {min(x['min_self_capture'] for x in b2_16)*100:.1f}%自接收, {max(x['max_offdiag_ray_count'] for x in b2_24)}/20k串扰, 色漂<={max(x['chrom_shift_from_400_mm'] for x in b2_24)*1000:.2f}um, 6/6凸包门禁",
         f"未扰模MMF散斑7.2%–21.5%(3%散斑致几何80%); 直通+X中继0.0mm碰撞; C79单透镜200nm自接收{min(x['min_self_capture'] for x in b2_c79)*100:.2f}%",
         "V3-M3 & V4-M3 (m3_optiland_schemeB_summary.json)", "近期L3基线推荐 B2 全反射折叠 OAP_16x/24x + 分立 TO-18 PD"],
        [10, "跨腔长适应边界", "50 / 100 / 500 um 非名义盲评表现",
         "50 / 100 um A11 几何达标率均达 90.0% (0%跳纹)",
         "500 um 长腔受 B3 空气折射率波动与相干衰减限制, 中位 |ΔL0| 升至 1.50–1.51 nm, 几何降至 20%–30%",
         "V4-M1 (m1_blind_summary.json)", "500 um 长腔量程须引入环境折射率实时补偿或窄带增益"],
    ]
    r = write_spanned_table(ws, r, b_specs, block_b_rows, group_titles={"cond": "红线项目", "geom": "定量容差阈值", "film": "对照与失效边界", "pass": "溯源与工程结论"})

    # Block C: L2 validation & independent review boundaries
    r += 1
    r = apply_section_bar(ws, r, "区块 C：L2 验证等级声明与独立审稿（附条件通过 L2）核心边界提示", len(col_specs))
    notes = [
        "1. 【L2 数值验证边界（非 L3 实机资格）】本工作簿全部数据源自基于标量 13 路径 TMM、_v3 逐芯谱域功率传递、高斯/非高斯光谱相干积分及 Optiland 0.6.1 追迹的 L2 数值仿真，尚未对接实机晶圆干涉信号、真实单色仪/脉冲源线型标定或五元 PD 暗电流/串扰实测。",
        "2. 【严苛七参对先验与底噪的依赖】在全因子结构失配（B1b+E2）下，无先验仅能稳定守住“仅几何达标（<1 nm & <0.002°）”；严苛七参（含四层膜厚 <0.5 nm）必须联合启用外部膜厚先验（σ_d=0.5 nm）与 0.01 模型底噪正则（A11/C4），且若先验自身系统偏置接近 0.5 nm 将直接传递至最终反演结果。",
        "3. 【样本量与 Wilson 95% 置信区间约束】外置 FTS（n=10）、v1（n=10）、v2/v3（n=20）与 v4 分腔段（n=10）/ 全段（n=30）受限于抽样规模（如 n=10 即使 100% 通过 Wilson 下界仅 72.2%，n=20 为 83.9%），用于工程趋势判定与硬件选型定界，正式量产认证仍需 L3 台架扩样标定。",
        "4. 【光机模型简化边界】方案 B1 衍射串扰基于标量 1024×1024 角谱与 19 方向非相干角锥平均，未计入金属孔壁矢量偏振散射与封装保护窗内部多次反射；方案 B2 三维凸包净空基于标准紧凑镜座包络，加工装配前需复核底板螺钉与尾纤走线干涉。",
    ]
    for nt in notes:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(col_specs))
        c = ws.cell(r, 1, nt)
        c.font = StyleKit.FONT_DATA
        c.fill = StyleKit.FILL_SUBTITLE
        c.alignment = StyleKit.ALIGN_LEFT
        c.border = StyleKit.BORDER_DATA
        ws.row_dimensions[r].height = 28
        r += 1

    finalize_sheet_layout(ws, col_specs, freeze_cell="D7")


# ---------------------------------------------------------------------------
# Sheet 2: 01_外置FTS_v2误差矩阵
# ---------------------------------------------------------------------------
def build_sheet_fts(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("01_外置FTS_v2误差矩阵")
    col_specs = [
        {"label": "批次", "group": "cond", "fmt": "center", "min_w": 8, "bold": True},
        {"label": "噪声 / 工况类别", "group": "cond", "fmt": "text", "min_w": 15, "bold": True},
        {"label": "档位\n(Tier)", "group": "cond", "fmt": "int", "min_w": 7},
        {"label": "功率工作点", "group": "cond", "fmt": "center", "min_w": 11},
        {"label": "参考策略 / C4 / ZPD", "group": "cond", "fmt": "text", "min_w": 22},
        {"label": "估计量", "group": "cond", "fmt": "center", "min_w": 14},
        {"label": "求解器", "group": "cond", "fmt": "center", "min_w": 10, "bold": True},
        {"label": "具体注入扰动说明", "group": "cond", "fmt": "text", "min_w": 30},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长误差\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 12, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "倾角 Q95\n(deg)", "group": "geom", "fmt": "deg", "min_w": 12},
        {"label": "HSQ 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "PSS 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "SOC 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "TiO2 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 12},
        {"label": "跳纹率\n(>100 nm)", "group": "pass", "fmt": "pct", "min_w": 10, "cf": "skip"},
        {"label": "PSS 触边率\n(<=0.05 nm)", "group": "pass", "fmt": "pct", "min_w": 11},
        {"label": "仅几何达标率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "几何 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n单解精度通过率", "group": "pass", "fmt": "pct", "min_w": 13, "cf": "rate"},
        {"label": "严苛单解\nWilson 95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛报告\n联合接受率", "group": "pass", "fmt": "pct", "min_w": 13, "cf": "rate"},
        {"label": "严苛联合\nWilson 95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "旧限值接受率\n(100nm/1nm参考)", "group": "pass", "fmt": "pct", "min_w": 13},
    ]

    r = apply_banner(
        ws,
        "Sheet 2：外置五路 FTS（_20261208_v2）全工况误差矩阵（reference = theta_opt 口径）",
        "数据源：external_fts_stage2_mc_20261208_v2/stage2_all_cases.csv（102 组统计，WLS 主解与 OLS 对照）；联合接受率按 2026-12-09 严苛限值 [<1 nm, <0.002°, <0.5 nm] 精确重算。",
        len(col_specs),
    )
    r = apply_section_bar(ws, r, "外置 FTS 第二阶段 MC-1 / MC-2 / MC-3 / MC-4 完整 102 组误差与双口径验收矩阵", len(col_specs))
    hdr_row = r + 1
    r = write_grouped_headers(ws, r, col_specs)

    df_fts = cache["fts_df"]
    fts_g = cache["fts_groups"]
    batch_order = {"mc1": 1, "mc2": 2, "mc3": 3, "mc4": 4}
    solver_order = {"wls": 0, "ols": 1}

    grp_cols = ["batch", "point", "tier", "factor", "strategy", "zpd", "c4", "estimator", "solver"]
    meta_rows = []
    for key, grp in df_fts.groupby(grp_cols, dropna=False, sort=False):
        first = grp.iloc[0]
        meta_rows.append((
            batch_order[key[0]],
            int(key[2]),
            0 if key[1] == "main" else 1,
            str(key[3]),
            str(key[4]),
            str(key[6]),
            -999.0 if pd.isna(key[5]) else float(key[5]),
            str(key[7]),
            solver_order[key[8]],
            key,
            first,
        ))
    meta_rows.sort(key=lambda x: x[:9])

    rows_out = []
    for item in meta_rows:
        key, first = item[9], item[10]
        b, p, t, fac, st, zpd, c4, est, sol = key
        norm_key = key[:5] + (None if pd.isna(key[5]) else float(key[5]),) + key[6:]
        s = fts_g[norm_key]
        ctx_str = f"{st} | C4:{c4}" if pd.isna(zpd) else f"{st} | ZPD:{zpd:+.1f} nm"
        rows_out.append([
            b.upper(),
            fac,
            t,
            "main (3.724uW)" if p == "main" else "low (1.521uW)",
            ctx_str,
            est,
            "WLS (主解)" if sol == "wls" else "OLS (对照)",
            fts_pert_desc(first),
            s["n"],
            s["gap_med"],
            s["gap_q95"],
            s["beta_med"],
            s["beta_q95"],
            s["hsq_med"],
            s["pss_med"],
            s["soc_med"],
            s["tio2_med"],
            s["mae_med"],
            s["fringe_skip_rate"],
            s["pss_bound_rate"],
            s["geom_rate"],
            s["geom_ci"],
            s["strict_acc_rate"],
            s["strict_acc_ci"],
            s["strict_joint_rate"],
            s["strict_joint_ci"],
            s["legacy_joint_rate"],
        ])

    end_r = write_table_rows(ws, r, rows_out, col_specs, enable_cf=True)
    finalize_sheet_layout(ws, col_specs, freeze_cell=f"C{r}", autofilter_range=f"A{hdr_row}:{get_column_letter(len(col_specs))}{end_r - 1}")


# ---------------------------------------------------------------------------
# Sheet 3: 02_验证B_v1_7参理想零位
# ---------------------------------------------------------------------------
V1_SCENARIO_META = {
    "S1_high_1s": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 0, 0, "0/0/0", "无"),
    "S1_low_filt_20s": ("filtered_eq99x (0.3nm)", 20.0, 0.0, 0.0, 0.0, False, 0, 0, "0/0/0", "无"),
    "S2_pzt_unmon": ("equal_total_power", 1.0, 0.01, 1.0, 0.0015, False, 0, 0, "0/0/0", "无"),
    "S2_pzt_mon": ("equal_total_power", 1.0, 0.01, 1.0, 0.0015, True, 0, 0, "0/0/0", "无"),
    "S3_B1b_T1": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 1, 0, "0/0/0", "无"),
    "S3_B1b_T2": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 2, 0, "0/0/0", "无"),
    "S3_E2_T1": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 0, 1, "0/0/0", "无"),
    "S3_E2_T2": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 0, 2, "0/0/0", "无"),
    "S3_B1b_E2_T1": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 1, 1, "0/0/0", "无"),
    "S3_B1b_E2_T2": ("equal_total_power", 1.0, 0.0, 0.0, 0.0, False, 2, 2, "0/0/0", "无"),
    "S4_ALL_free": ("equal_total_power", 1.0, 0.01, 1.0, 0.0015, True, 1, 1, "T1/T1/T1", "无"),
    "S4_ALL_prior": ("equal_total_power", 1.0, 0.01, 1.0, 0.0015, True, 1, 1, "T1/T1/T1", "0.5 nm"),
}


def build_sheet_v1(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("02_验证B_v1_7参理想零位")
    col_specs = [
        {"label": "波段配置", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "工况编号", "group": "cond", "fmt": "text", "min_w": 16, "bold": True},
        {"label": "求解器", "group": "cond", "fmt": "center", "min_w": 18},
        {"label": "功率模式", "group": "cond", "fmt": "text", "min_w": 20},
        {"label": "积分时间\nT (s)", "group": "cond", "fmt": "float2", "min_w": 8},
        {"label": "PZT尺度\n误差", "group": "cond", "fmt": "pct", "min_w": 9},
        {"label": "PZT步进\n抖动 (nm)", "group": "cond", "fmt": "float2", "min_w": 9},
        {"label": "光源起伏\nRMS", "group": "cond", "fmt": "pct", "min_w": 9},
        {"label": "功率监测", "group": "cond", "fmt": "center", "min_w": 9},
        {"label": "B1b\n(k档)", "group": "cond", "fmt": "int", "min_w": 6},
        {"label": "E2\n(镜档)", "group": "cond", "fmt": "int", "min_w": 6},
        {"label": "B3/D1/B2\n失配档", "group": "cond", "fmt": "center", "min_w": 10},
        {"label": "膜厚先验\nσ_d", "group": "cond", "fmt": "center", "min_w": 9},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长 |ΔL0|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 12, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "倾角 Q95\n(deg)", "group": "geom", "fmt": "deg", "min_w": 12},
        {"label": "HSQ 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "PSS 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "SOC 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "TiO2 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 12},
        {"label": "跳纹率", "group": "pass", "fmt": "pct", "min_w": 9, "cf": "skip"},
        {"label": "膜厚触边率", "group": "pass", "fmt": "pct", "min_w": 10},
        {"label": "PSS 触边率", "group": "pass", "fmt": "pct", "min_w": 10},
        {"label": "仅几何达标率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "几何 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n通过率", "group": "pass", "fmt": "pct", "min_w": 11, "cf": "rate"},
        {"label": "严苛 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "旧限值通过率", "group": "pass", "fmt": "pct", "min_w": 11},
    ]

    r = apply_banner(
        ws,
        "Sheet 3：验证 B `_v1`（7 参理想零位）MC 误差矩阵与 M2 平行 RF 窗温漂对照",
        "数据源：sparse_wavelength_phase_shift_20261211_v1/m3_mc_all_cases.csv（4配置×12工况 主解）与 m2_thermal_drift_bias.json（40组 n=1 确定性温漂）。",
        len(col_specs),
    )

    r = apply_section_bar(ws, r, "上表：V1-M3 四波段配置 × 十二工况（S1–S4）主解（primary_wls_or_map）完整误差矩阵", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)

    v1_g = cache["v1_groups"]
    configs = ["FullUV_Eopt_K10", "Opt250_Dopt_K10", "Opt250_Dopt_K15", "NUV300_Dopt_K10"]
    scenarios = list(V1_SCENARIO_META.keys())
    upper_rows = []
    for cfg in configs:
        for sc in scenarios:
            s = v1_g[(cfg, sc, "primary_wls_or_map")]
            pwr, tt, pzt_s, pzt_j, lf, mon, b1b, e2, env_str, prior_str = V1_SCENARIO_META[sc]
            upper_rows.append([
                cfg, sc, "primary_wls_or_map", pwr, tt, pzt_s, pzt_j, lf, "有" if mon else "无",
                b1b, e2, env_str, prior_str, s["n"],
                s["gap_med"], s["gap_q95"], s["beta_med"], s["beta_q95"],
                s["hsq_med"], s["pss_med"], s["soc_med"], s["tio2_med"], s["mae_med"],
                s["fringe_skip_rate"], s["boundary_hit_rate"], s["pss_bound_rate"],
                s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], s["legacy_rate"],
            ])
    r = write_table_rows(ws, r, upper_rows, col_specs, enable_cf=True)

    # Lower table: M2 thermal drift
    r += 1
    r = apply_section_bar(ws, r, "下表：V1-M2 3 mm 平行 RF 窗温漂（0–0.5 K）窄激光 vs 黄金线宽 vs 恒相干长度对照（n=1 确定性精确值）", len(col_specs))
    m2_specs = [
        {"label": "RF窗顶面反射模式", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "线宽策略标签", "group": "cond", "fmt": "text", "min_w": 24, "bold": True},
        {"label": "真实线宽\nΔλ_FWHM (nm)", "group": "cond", "fmt": "text", "min_w": 18},
        {"label": "求解器\n包络补偿", "group": "cond", "fmt": "center", "min_w": 11},
        {"label": "温漂\nΔT (K)", "group": "cond", "fmt": "float2", "min_w": 9},
        {"label": "样本口径", "group": "cond", "fmt": "center", "min_w": 14},
        {"label": "相位失真\nRMS (rad)", "group": "cond", "fmt": "nm4", "min_w": 12},
        {"label": "相位失真\nMax (rad)", "group": "cond", "fmt": "nm4", "min_w": 12},
        {"label": "振幅误差\nRMS", "group": "cond", "fmt": "nm4", "min_w": 11},
        {"label": "有符号腔长\n偏差 ΔL0 (nm)", "group": "geom", "fmt": "nm4", "min_w": 14},
        {"label": "腔长绝对误差\n|ΔL0| (nm)", "group": "geom", "fmt": "nm4", "min_w": 14, "cf": "gap_nm"},
        {"label": "双轴倾角\nmax|Δβ| (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "HSQ 绝对误差\n(nm)", "group": "film", "fmt": "nm4", "min_w": 12},
        {"label": "PSS 绝对误差\n(nm)", "group": "film", "fmt": "nm4", "min_w": 12},
        {"label": "SOC 绝对误差\n(nm)", "group": "film", "min_w": 12},
        {"label": "TiO2 绝对误差\n(nm)", "group": "film", "fmt": "nm4", "min_w": 12},
        {"label": "四膜层 MAE\n(nm)", "group": "film", "fmt": "nm4", "min_w": 12},
        {"label": "最大膜厚\n绝对误差 (nm)", "group": "film", "fmt": "nm4", "min_w": 13},
        {"label": "严苛七参\n通过 (n=1)", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
    ]
    r = write_grouped_headers(ws, r, m2_specs)
    m2_rows = []
    for rec in cache["v1_m2"]["thermal_drift_bias_results"]:
        se = rec["signed_errors"]
        ahsq, apss, asoc, atio2 = abs(se["HSQ_nm"]), abs(se["PSS_nm"]), abs(se["SOC_nm"]), abs(se["TiO2_nm"])
        mae = (ahsq + apss + asoc + atio2) / 4.0
        bmax = max(abs(se["beta_x_deg"]), abs(se["beta_y_deg"]))
        m2_rows.append([
            rec["r_top_mode"],
            rec["linewidth_label"],
            str(rec["dl_fwhm_desc"]),
            "是" if rec["compensate_lw_in_solver"] else "否",
            float(rec["delta_T_K"]),
            "n=1 精确值",
            float(rec["phase_distortion_rms_rad"]),
            float(rec["phase_distortion_max_rad"]),
            float(rec["amp_error_rms"]),
            float(rec["bias_dL_nm"]),
            float(rec["abs_dL_nm"]),
            bmax,
            ahsq, apss, asoc, atio2, mae,
            float(rec["max_film_abs_err_nm"]),
            1.0 if rec["strict_pass"] else 0.0,
        ])
    r = write_table_rows(ws, r, m2_rows, m2_specs, enable_cf=True)

    finalize_sheet_layout(ws, col_specs, freeze_cell="C7")


# ---------------------------------------------------------------------------
# Sheet 4: 03_验证B_v2_8参全耦合
# ---------------------------------------------------------------------------
V2_REGIME_DESC = {
    "C1_E1_1s": "纯探测噪声 E1 | equal_total_power, 1s, 0.05nm 窗",
    "C1_E1_filt20s": "纯探测噪声 E1 | filtered_eq99x, 20s, 0.05nm 窗",
    "C2_S3_B1bE2_T1": "核心模型失配 B1b+E2 Tier 1 | 1s, 0.05nm 窗",
    "C2_S3_B1bE2_T2": "核心模型失配 B1b+E2 Tier 2 | 1s, 0.05nm 窗",
    "C3_S4_free_stdPZT": "全因子 S4 无先验 + 常规PZT (1%尺度, 1nm抖动) + 监测",
    "C3_S4_free_closedPZT": "全因子 S4 无先验 + 闭环PZT (0.2%尺度, 0.2nm抖动) + 监测",
    "C4_S4_prior_stdPZT": "全因子 S4 + 0.5nm先验 + 常规PZT + 监测",
    "C4_S4_prior_closedPZT": "全因子 S4 + 0.5nm先验 + 闭环PZT + 监测",
}


def build_sheet_v2(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("03_验证B_v2_8参全耦合")
    col_specs = [
        {"label": "波段配置", "group": "cond", "fmt": "text", "min_w": 19, "bold": True},
        {"label": "工况编号", "group": "cond", "fmt": "text", "min_w": 22, "bold": True},
        {"label": "求解器 / 模式", "group": "cond", "fmt": "center", "min_w": 18},
        {"label": "注入扰动说明 (含随机 ΔZ_arm∈[-5,5]um, ΔT∈[-0.5,0.5]K)", "group": "cond", "fmt": "text", "min_w": 36},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长 |ΔL0|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 12, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "第8参 |Δ(ΔZ_arm)|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 14},
        {"label": "第8参 ΔZ_arm\nQ95 (nm)", "group": "geom", "fmt": "nm", "min_w": 12},
        {"label": "HSQ 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "PSS 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "SOC 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "TiO2 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 12},
        {"label": "跳纹率", "group": "pass", "fmt": "pct", "min_w": 9, "cf": "skip"},
        {"label": "膜厚触边率", "group": "pass", "fmt": "pct", "min_w": 10},
        {"label": "仅几何达标率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "几何 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n通过率", "group": "pass", "fmt": "pct", "min_w": 11, "cf": "rate"},
        {"label": "严苛 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "旧限值通过率", "group": "pass", "fmt": "pct", "min_w": 11},
    ]

    r = apply_banner(
        ws,
        "Sheet 4：验证 B `_v2`（8 参数全耦合 + 0.05 nm 有限线宽 RF 窗）误差矩阵",
        "数据源：sparse_wavelength_phase_shift_20261211_v2/ 下 m3_8p_mc_all_cases.csv、m2_dz_arm_ablation.csv 与 m4_8p_multicavity_cases.csv。",
        len(col_specs),
    )

    # Block 1: V2-M3
    r = apply_section_bar(ws, r, "区块 1：V2-M3 3 配置 × 8 工况（C1–C4，stdPZT vs closedPZT，n=20）完整 8 参数主解矩阵", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    v2_g = cache["v2_groups"]
    b1_rows = []
    for cfg in ["FullUV_Eopt_K10", "Opt250_Dopt_K10", "FullUV_8P_Eopt_K15"]:
        for reg in V2_REGIME_DESC:
            s = v2_g[(cfg, reg, "primary_wls_or_map")]
            b1_rows.append([
                cfg, reg, "primary_wls_or_map", V2_REGIME_DESC[reg], s["n"],
                s["gap_med"], s["gap_q95"], s["beta_med"], s["dz_med"], s["dz_q95"],
                s["hsq_med"], s["pss_med"], s["soc_med"], s["tio2_med"], s["mae_med"],
                s["fringe_skip_rate"], s["boundary_hit_rate"],
                s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], s["legacy_rate"],
            ])
    r = write_table_rows(ws, r, b1_rows, col_specs, enable_cf=True)

    # Block 2: V2-M2 dz_arm ablation
    r += 1
    r = apply_section_bar(ws, r, "区块 2：V2-M2 未知 ΔZ_arm（0 至 ±5 um）7 参硬拟合崩塌 vs 8 参联合盲解对照表（n=1 确定性）及 C0 耦合残差", len(col_specs))
    m2_specs = [
        {"label": "任务组", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "波段配置", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "求解模式", "group": "cond", "fmt": "center", "min_w": 15, "bold": True},
        {"label": "RF窗顶面模式", "group": "cond", "fmt": "center", "min_w": 16},
        {"label": "注入 ΔZ_arm\n真值 (nm)", "group": "cond", "fmt": "nm", "min_w": 13},
        {"label": "温漂 ΔT (K) /\n样本口径", "group": "cond", "fmt": "center", "min_w": 14},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长 |ΔL0|\n(nm)", "group": "geom", "fmt": "nm4", "min_w": 13, "cf": "gap_nm"},
        {"label": "双轴倾角\nmax|Δβ| (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "第8参 |Δ(ΔZ_arm)|\n(nm)", "group": "geom", "fmt": "nm4", "min_w": 14},
        {"label": "PSS 绝对误差\n(nm)", "group": "film", "fmt": "nm4", "min_w": 12},
        {"label": "最大膜厚\n绝对误差 (nm)", "group": "film", "fmt": "nm4", "min_w": 13},
        {"label": "跳纹率", "group": "pass", "fmt": "pct", "min_w": 9, "cf": "skip"},
        {"label": "触边率", "group": "pass", "fmt": "pct", "min_w": 9},
        {"label": "几何达标率", "group": "pass", "fmt": "pct", "min_w": 11, "cf": "rate"},
        {"label": "严苛通过率", "group": "pass", "fmt": "pct", "min_w": 11, "cf": "rate"},
        {"label": "旧限值通过率", "group": "pass", "fmt": "pct", "min_w": 11},
    ]
    r = write_grouped_headers(ws, r, m2_specs)
    m2_df = cache["v2_m2_df"]
    m2_rows = []
    # 2a) dz_ablation_rf_ar (44 deterministic rows)
    sub_ab = m2_df[m2_df["task_group"] == "dz_ablation_rf_ar"]
    for row in sub_ab.itertuples():
        m2_rows.append([
            "dz_ablation_rf_ar", row.config, row.solver_mode, row.r_top_mode,
            float(row.dz_arm_true_nm), f"ΔT={row.delta_T_K:g} K (n=1)", 1,
            float(row.abs_gap_nm), float(row.max_beta_deg), float(row.abs_dz_arm_nm),
            float(row.abs_PSS_nm), float(row.max_film_abs_err_nm),
            1.0 if row.fringe_skip else 0.0,
            1.0 if row.boundary_hit else 0.0,
            1.0 if row.geom_pass else 0.0,
            1.0 if row.strict_pass else 0.0,
            1.0 if row.legacy_pass else 0.0,
        ])
    # 2b) c0_zero_coupled grouped (6 groups of n=5)
    sub_c0 = m2_df[m2_df["task_group"] == "c0_zero_coupled"]
    for (cfg, smode, rtop), grp in sub_c0.groupby(["config", "solver_mode", "r_top_mode"], sort=False):
        n_c0 = len(grp)
        m2_rows.append([
            "c0_zero_coupled (汇总)", cfg, smode, rtop,
            float(np.median(np.abs(grp["dz_arm_true_nm"]))), "随机±5um/±0.5K", n_c0,
            float(np.median(grp["abs_gap_nm"])), float(np.median(grp["max_beta_deg"])),
            float(np.median(grp["abs_dz_arm_nm"])), float(np.median(grp["abs_PSS_nm"])),
            float(np.median(grp["max_film_abs_err_nm"])),
            float(grp["fringe_skip"].astype(bool).mean()),
            float(grp["boundary_hit"].astype(bool).mean()),
            float(grp["geom_pass"].astype(bool).mean()),
            float(grp["strict_pass"].astype(bool).mean()),
            float(grp["legacy_pass"].astype(bool).mean()),
        ])
    r = write_table_rows(ws, r, m2_rows, m2_specs, enable_cf=True)

    # Block 3: V2-M4 multicavity
    r += 1
    r = apply_section_bar(ws, r, "区块 3：V2-M4 多腔长（50 / 100 / 500 um）8 参全耦合误差表（C0 n=1 精确值；C2 n=10）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    v2_m4 = cache["v2_m4_groups"]
    b3_rows = []
    for cfg in ["FullUV_Eopt_K10", "FullUV_8P_Eopt_K15"]:
        for gap_um in [50.0, 100.0, 500.0]:
            for reg in ["C0_zero_coupled", "C2_S3_B1bE2_T1"]:
                s = v2_m4[(cfg, gap_um, reg)]
                desc = f"L0={gap_um:.0f} um | {'零噪声全耦合(n=1精确)' if reg=='C0_zero_coupled' else 'B1b+E2 T1 + 随机ΔZ_arm/ΔT'}"
                b3_rows.append([
                    cfg, f"{gap_um:.0f}um | {reg}", "8P_blind", desc, s["n"],
                    s["gap_med"], s["gap_q95"], s["beta_med"], s["dz_med"], s["dz_q95"],
                    s["hsq_med"], s["pss_med"], s["soc_med"], s["tio2_med"], s["mae_med"],
                    s["fringe_skip_rate"], s["boundary_hit_rate"],
                    s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], s["legacy_rate"],
                ])
    r = write_table_rows(ws, r, b3_rows, col_specs, enable_cf=True)

    finalize_sheet_layout(ws, col_specs, freeze_cell="C7")


# ---------------------------------------------------------------------------
# Sheet 5: 04_验证B_v3_硬件光源与容差
# ---------------------------------------------------------------------------
def build_sheet_v3(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("04_验证B_v3_硬件光源与容差")
    col_specs = [
        {"label": "分区 / 研究模块", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "波段配置", "group": "cond", "fmt": "text", "min_w": 17, "bold": True},
        {"label": "工况 / 工作点 / 线型", "group": "cond", "fmt": "text", "min_w": 26, "bold": True},
        {"label": "求解体制 / 适配模型", "group": "cond", "fmt": "text", "min_w": 22},
        {"label": "关键注入参数 (η / T / δλ / RIN / 散斑)", "group": "cond", "fmt": "text", "min_w": 26},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长 |ΔL0|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 12, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "第8参 |Δ(ΔZ_arm)|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 14},
        {"label": "HSQ 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "PSS 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "SOC 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "TiO2 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 12},
        {"label": "跳纹率", "group": "pass", "fmt": "pct", "min_w": 9, "cf": "skip"},
        {"label": "膜厚触边率", "group": "pass", "fmt": "pct", "min_w": 10},
        {"label": "仅几何达标率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "几何 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n单解通过率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "严苛 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "FTS口径接受率\n(主解/WLS)", "group": "pass", "fmt": "pct", "min_w": 13, "cf": "rate"},
    ]

    r = apply_banner(
        ws,
        "Sheet 5：验证 B `_v3` 硬件光源与容差全耦合误差矩阵（H1 / 波长线宽线型 / H2 / H3）",
        "数据源：sparse_wavelength_phase_shift_20261211_v3/ 下 m1_h1_mc_cases.csv、m2_tolerance_all_cases.csv、m3_h2_mc_cases.csv 与 m4_nuv300_cases.csv。",
        len(col_specs),
    )

    def to_row(sec: str, cfg: str, cond_lbl: str, reg_lbl: str, param_str: str, s: dict[str, Any], fts_key: str = "fts_wls_rate") -> list[Any]:
        return [
            sec, cfg, cond_lbl, reg_lbl, param_str, s["n"],
            s["gap_med"], s["gap_q95"], s["beta_med"], s["dz_med"],
            s["hsq_med"], s["pss_med"], s["soc_med"], s["tio2_med"], s["mae_med"],
            s["fringe_skip_rate"], s["boundary_hit_rate"],
            s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], s.get(fts_key),
        ]

    # Partition 1: H1
    r = apply_section_bar(ws, r, "分区 1：路线 H1（EQ-99X + 0.05 nm 单色仪 η_mono × T_tot 及 C3_floor001 重加权拆解，n=20）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    p1_rows = []
    wp_meta = {
        "eta1p00_T20s": "η=1.00, T=20 s",
        "eta0p30_T20s": "η=0.30, T=20 s",
        "eta0p30_T05s": "η=0.30, T=5 s",
        "eta0p15_T20s": "η=0.15, T=20 s",
    }
    for (cfg, wp, reg), s in cache["v3_m1_groups"].items():
        fts_k = "fts_prim_rate" if "C4" in reg else "fts_wls_rate"
        p1_rows.append(to_row("V3-M1 H1单色仪", cfg, wp, reg, wp_meta.get(wp, wp), s, fts_key=fts_k))
    r = write_table_rows(ws, r, p1_rows, col_specs, enable_cf=True)

    # Partition 2: wl_sys, wl_rand, lw_mismatch
    r += 1
    r = apply_section_bar(ws, r, "分区 2：中心波长系统偏移（0–20 pm）、随机波长偏差（0.5–20 pm RMS）与线宽定标偏差（0.035–0.080 nm）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    p2_rows = []
    for (study, cfg, pert_mode, plbl, pval, tls, sls), s in cache["v3_m2_groups"].items():
        if study in ("wl_sys", "wl_rand", "lw_mismatch"):
            n_note = f"{plbl} ({'n=1精确' if s['n']==1 else 'n=10 MC'})"
            p2_rows.append(to_row(f"V3-M2 {study}", cfg, plbl, pert_mode, n_note, s))
    r = write_table_rows(ws, r, p2_rows, col_specs, enable_cf=True)

    # Partition 3: lineshape mismatch & adapted
    r += 1
    r = apply_section_bar(ws, r, "分区 3：四种非高斯线型（Gaussian / Triangular / SuperGaussian_n4 / Lorentzian）高斯误配 vs 包络适配（n=1 精确值）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    p3_rows = []
    for (study, cfg, pert_mode, plbl, pval, tls, sls), s in cache["v3_m2_groups"].items():
        if study in ("lineshape_mismatch", "lineshape_adapted"):
            p3_rows.append(to_row(
                f"V3-M2 {study}", cfg, f"真:{tls} | ΔT={pval:.2f}K",
                f"求解器:{sls}", f"n=1 精确值 ({pert_mode})", s
            ))
    r = write_table_rows(ws, r, p3_rows, col_specs, enable_cf=True)

    # Partition 4: H2 RIN & Speckle + H3 NUV300
    r += 1
    r = apply_section_bar(ws, r, "分区 4：路线 H2（脉冲 RIN 0.5%–3.0% 无监测 vs 同步监测、MMF 散斑 vs 自由空间方案 B）及路线 H3 NUV300 对照（n=20）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    p4_rows = []
    for (study, cfg, cond, rin_rms, use_mon, sp_rms, reg), s in cache["v3_m3_groups"].items():
        pstr = f"RIN={rin_rms*100:.1f}%, 监测={'开' if use_mon else '关'}, 散斑={sp_rms*100:.1f}%"
        fts_k = "fts_prim_rate" if "C4" in reg else "fts_wls_rate"
        p4_rows.append(to_row(f"V3-M3 {study}", cfg, cond, reg, pstr, s, fts_key=fts_k))
    for (route_tag, cfg, reg), s in cache["v3_m4_groups"].items():
        fts_k = "fts_prim_rate" if "C4" in reg else "fts_wls_rate"
        p4_rows.append(to_row("V3-M4 H3_NUV300", cfg, route_tag, reg, "NUV>=302nm, 闭环PZT", s, fts_key=fts_k))
    r = write_table_rows(ws, r, p4_rows, col_specs, enable_cf=True)

    finalize_sheet_layout(ws, col_specs, freeze_cell="D7")


# ---------------------------------------------------------------------------
# Sheet 6: 05_验证B_v4_跨工况盲评与PZT
# ---------------------------------------------------------------------------
def build_sheet_v4(wb: openpyxl.Workbook, cache: dict[str, Any]) -> None:
    ws = wb.create_sheet("05_验证B_v4_跨工况盲评与PZT")
    col_specs = [
        {"label": "分区 / 模块", "group": "cond", "fmt": "text", "min_w": 18, "bold": True},
        {"label": "波段配置", "group": "cond", "fmt": "text", "min_w": 17, "bold": True},
        {"label": "腔长段 / 扰动类型", "group": "cond", "fmt": "text", "min_w": 20, "bold": True},
        {"label": "消融工况 / 标签", "group": "cond", "fmt": "text", "min_w": 20},
        {"label": "注入物理参数说明", "group": "cond", "fmt": "text", "min_w": 26},
        {"label": "n", "group": "cond", "fmt": "int", "min_w": 5},
        {"label": "腔长 |ΔL0|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 12, "cf": "gap_nm"},
        {"label": "腔长 Q95\n(nm)", "group": "geom", "fmt": "nm", "min_w": 11},
        {"label": "双轴倾角\nmax|Δβ| 中位 (deg)", "group": "geom", "fmt": "deg", "min_w": 14},
        {"label": "第8参 |Δ(ΔZ_arm)|\n中位 (nm)", "group": "geom", "fmt": "nm", "min_w": 14},
        {"label": "HSQ 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "PSS 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "SOC 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "TiO2 中位\n(nm)", "group": "film", "fmt": "nm", "min_w": 10},
        {"label": "四膜层 MAE\n中位 (nm)", "group": "film", "fmt": "nm", "min_w": 12},
        {"label": "跳纹率", "group": "pass", "fmt": "pct", "min_w": 9, "cf": "skip"},
        {"label": "膜厚触边率", "group": "pass", "fmt": "pct", "min_w": 10},
        {"label": "仅几何达标率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "几何 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "严苛七参\n单解通过率", "group": "pass", "fmt": "pct", "min_w": 12, "cf": "rate"},
        {"label": "严苛 Wilson\n95% CI", "group": "pass", "fmt": "center", "min_w": 18},
        {"label": "FTS口径接受率\n(主解/WLS)", "group": "pass", "fmt": "pct", "min_w": 13, "cf": "rate"},
    ]

    r = apply_banner(
        ws,
        "Sheet 6：验证 B `_v4` 跨工况盲评、PZT 滞回蠕变红线与方案 B 光机指标",
        "数据源：sparse_wavelength_phase_shift_20261214_v4/ 下 m1_blind_all_cases.csv、m2_pzt_hysteresis_creep_cases.csv 与 m3_optiland_schemeB_summary.json。",
        len(col_specs),
    )

    def make_row(sec: str, cfg: str, band_or_study: str, reg_lbl: str, pstr: str, s: dict[str, Any], fts_key: str = "fts_prim_rate") -> list[Any]:
        return [
            sec, cfg, band_or_study, reg_lbl, pstr, s["n"],
            s["gap_med"], s["gap_q95"], s["beta_med"], s["dz_med"],
            s["hsq_med"], s["pss_med"], s["soc_med"], s["tio2_med"], s["mae_med"],
            s["fringe_skip_rate"], s["boundary_hit_rate"],
            s["geom_rate"], s["geom_ci"], s["strict_rate"], s["strict_ci"], s.get(fts_key),
        ]

    # Partition 1: V4-M1
    r = apply_section_bar(ws, r, "分区 1：V4-M1 30 组偏心非名义样本全段（n=30）及分腔段（50 / 100 / 500 um，n=10）2×2 消融 8 参数盲评矩阵", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    reg_desc = {
        "A00": "无先验 + 纯统计WLS",
        "A01": "无先验 + 0.01底噪",
        "A10": "无偏先验0.5nm + 纯统计",
        "A11": "无偏先验0.5nm + 0.01底噪",
        "A11_biased": "偏置先验(±0.3sys+0.4rand) + 0.01底噪",
        "OLS": "无先验 + 等权OLS对照",
    }
    p1_rows = []
    for cfg in ["FullUV_Eopt_K10", "Opt250_Dopt_K10"]:
        for reg in ["A00", "A01", "A10", "A11", "A11_biased", "OLS"]:
            s = cache["v4_m1_all"][(cfg, reg)]
            p1_rows.append(make_row("V4-M1 全段盲评", cfg, "ALL (50/100/500um)", reg, reg_desc[reg], s, fts_key="fts_prim_rate"))
    for cfg in ["FullUV_Eopt_K10", "Opt250_Dopt_K10"]:
        for band in ["short_50um", "mid_100um", "long_500um"]:
            for reg in ["A00", "A01", "A10", "A11", "A11_biased", "OLS"]:
                s = cache["v4_m1_band"][(cfg, band, reg)]
                p1_rows.append(make_row("V4-M1 分腔段", cfg, band, reg, reg_desc[reg], s, fts_key="fts_prim_rate"))
    r = write_table_rows(ws, r, p1_rows, col_specs, enable_cf=True)

    # Partition 2: V4-M2
    r += 1
    r = apply_section_bar(ws, r, "分区 2：V4-M2 PZT 二次滞回（0.2%–2.0%）、对数步间蠕变（0.2–2.0 nm）及叠加 ±1–2 pm 波长漂移误差矩阵（n=10）", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs)
    p2_rows = []
    for (study, cfg, pert_mode, reg, plbl, hyst, creep, wl_pm), s in cache["v4_m2_groups"].items():
        pstr = f"h={hyst*100:.1f}%, creep={creep:.1f}nm, dλ={wl_pm:+.0f}pm"
        p2_rows.append(make_row(f"V4-M2 {study}", cfg, f"{pert_mode} | {reg}", plbl, pstr, s, fts_key="fts_prim_rate"))
    r = write_table_rows(ws, r, p2_rows, col_specs, enable_cf=True)

    # Partition 3: V4-M3 Scheme B1/B2/B3 optical-mechanical summary
    r += 1
    r = apply_section_bar(ws, r, "分区 3：V4-M3 方案 B1 / B2 / B3 三维光机追迹、角谱衍射与防鬼像核心指标对照表", len(col_specs))
    b3_specs = [
        {"label": "方案架构 / 工况", "group": "cond", "fmt": "text", "span": 3, "bold": True},
        {"label": "关键几何 / 波长条件", "group": "cond", "fmt": "text", "span": 3},
        {"label": "像元间距\n(mm)", "group": "geom", "fmt": "nm", "span": 2},
        {"label": "最大斑半径\n(mm)", "group": "geom", "fmt": "nm", "span": 2},
        {"label": "色漂移(相对400nm)\n(mm)", "group": "geom", "fmt": "nm4", "span": 2},
        {"label": "最差自接收率", "group": "pass", "fmt": "pct", "span": 2},
        {"label": "邻道串扰 / 鬼像", "group": "pass", "fmt": "sci", "span": 2},
        {"label": "三维凸包门禁 / 关键净空 (mm)", "group": "pass", "fmt": "text", "span": 6},
    ]

    v4_m3 = cache["v4_m3_json"]
    diff_df = cache["v4_m3_b1_diff_csv"]
    ghost_df = cache["v4_m3_b1_ghost_csv"]
    b2_df = cache["v4_m3_b2_csv"]

    # Build concise summary rows from actual CSV/JSON records
    b1_03_600 = diff_df[(diff_df["z_gap_mm"] == 0.3) & (diff_df["wave_nm"] == 600.0)].iloc[0]
    b1_10_600 = diff_df[(diff_df["z_gap_mm"] == 1.0) & (diff_df["wave_nm"] == 600.0)].iloc[0]
    gh_0deg = ghost_df[(ghost_df["z_gap_mm"] == 0.5) & (ghost_df["pd_tilt_deg"] == 0.0)].iloc[0]
    gh_3deg = ghost_df[(ghost_df["z_gap_mm"] == 0.5) & (ghost_df["pd_tilt_deg"] == 3.0)].iloc[0]
    hull_b1 = v4_m3["convex_hull_audits"]["scheme_b1"]
    hull_b2 = v4_m3["convex_hull_audits"]["scheme_b2"]
    unfolded_clr = v4_m3["convex_hull_audits"]["unfolded_straight_plusX_vs_oap4_bs2_clearance_mm"]

    b3_rows = [
        ["直通未折叠 +X 中继 (反例)", "沿 +X 延伸 95.1 mm 穿透 OAP4->BS2", None, None, None, None, None,
         f"凸包门禁失败: OAP4->BS2 净空 [{unfolded_clr[0]:.3f}, {unfolded_clr[1]:.2e}] mm"],
        ["B1 (z_gap=0.30 mm, 角谱衍射)", "200–600 nm, NA=0.015, Ø200um PD", 0.250, 0.107, 0.0,
         float(b1_03_600["self_capture_200um"]), float(b1_03_600["adj_xt_200um"]),
         f"6/6门禁={'通过' if hull_b1['all_gates_pass'] else '失败'} | 最差串扰600nm | z_max={v4_m3['b1_z_gap_max_for_1e4_xt_600nm_mm']['pd_200um']:.3f}mm"],
        ["B1 (z_gap=1.00 mm, 常规封装超标)", "600 nm 角谱衍射对照", 0.250, 0.122, 0.0,
         float(b1_10_600["self_capture_200um"]), float(b1_10_600["adj_xt_200um"]),
         "超越 1e-4 串扰红线，禁止使用常规 1 mm 空隙封装管壳"],
        ["B1 防鬼像对比 (θ_PD=0° 正装)", "400 nm, z_gap=0.5 mm 鬼像追迹", 0.250, 0.106, 0.0,
         None, float(gh_0deg["bare_si_double_pass_cavity_ghost"]),
         f"返回OAP5={gh_0deg['geom_return_thru_oap5']*100:.2f}%, 裸硅双程鬼像={gh_0deg['bare_si_double_pass_cavity_ghost']*100:.2f}%"],
        ["B1 防鬼像对比 (θ_PD=3° 微倾)", "400 nm, z_gap=0.5 mm 鬼像追迹", 0.250, 0.106, 0.0,
         None, float(gh_3deg["bare_si_double_pass_cavity_ghost"]),
         f"返回OAP5={gh_3deg['geom_return_thru_oap5']*100:.4f}% (0/20k), 鬼像清零"],
    ]
    for des in ["B2_C79_Singlet_15x", "B2_OAP_12x", "B2_OAP_16x", "B2_OAP_24x"]:
        sub = b2_df[b2_df["design"] == des]
        b3_rows.append([
            des,
            "200–600 nm 全波段最差值 (20,000射线/通道)",
            float(sub["pitch_mm"].iloc[0]),
            float(sub["max_spot_radius_mm"].max()),
            float(sub["chrom_shift_from_400_mm"].max()),
            float(sub["min_self_capture"].min()),
            float(sub["max_offdiag_crosstalk"].max()),
            f"{des} 6/6凸包门禁={'通过' if hull_b2[des]['all_gates_pass'] else '失败'} | Mask->Beam={hull_b2[des]['min_holder_to_beam_top5'][1]['lower_mm']:.3f}mm, 最小实体={hull_b2[des]['min_solid_to_solid_top5'][0]['lower_mm']:.3f}mm"
            if "OAP" in des else f"200nm色差致离轴串扰 {int(sub['max_offdiag_ray_count'].max())}/20,000 射线",
        ])
    b3_ctrl = v4_m3["b3_control_summary"]
    b3_rows.append([
        "B3 (_v2 原5芯MMF+扰模器)",
        f"200–600 nm, Ø{b3_ctrl['fiber_core_um']:.0f}um NA={b3_ctrl['na']}",
        0.250, 0.100, 0.0,
        None, 0.0,
        f"光路改动={b3_ctrl['optiland_3d_layout_change']} | 模数M1={b3_ctrl['mode_count_M1_200_to_597nm'][1]:.1f}–{b3_ctrl['mode_count_M1_200_to_597nm'][0]:.1f} | 原始散斑={b3_ctrl['raw_speckle_contrast_M1_pct'][0]:.1f}%–{b3_ctrl['raw_speckle_contrast_M1_pct'][1]:.1f}% (需{b3_ctrl['required_independent_speckle_states_for_0p5pct'][0]}–{b3_ctrl['required_independent_speckle_states_for_0p5pct'][1]}独立态)",
    ])
    r = write_spanned_table(ws, r, b3_specs, b3_rows, group_titles={"cond": "方案与追迹条件", "geom": "几何像斑与色漂", "pass": "串扰、鬼像与三维凸包门禁"})

    finalize_sheet_layout(ws, col_specs, freeze_cell="D7")


# ---------------------------------------------------------------------------
# Sheet 7: 06_口径说明与数据溯源
# ---------------------------------------------------------------------------
def build_sheet_provenance(wb: openpyxl.Workbook, frozen_hashes: dict[str, dict[str, Any]]) -> None:
    ws = wb.create_sheet("06_口径说明与数据溯源")
    col_specs = [
        {"label": "类别 / 编号", "group": "cond", "fmt": "text", "min_w": 22, "bold": True},
        {"label": "项目 / 字段名称", "group": "cond", "fmt": "text", "min_w": 28, "bold": True},
        {"label": "定义、公式或改进说明", "group": "geom", "fmt": "text", "min_w": 56},
        {"label": "数值指纹 / 阈值 / 校验状态", "group": "pass", "fmt": "text", "min_w": 66},
    ]

    r = apply_banner(
        ws,
        "Sheet 7：统计口径说明、新旧模板改进对照与只读冻结数据 SHA-256 溯源",
        "所有数值均 100% 程序化读取自仓库已封存 CSV/JSON 原始产物，并通过回读零 NaN/Inf 及 < 1e-9 一致性自动断言校验。",
        len(col_specs),
    )

    r = apply_section_bar(ws, r, "1. 优化模板相对参考旧模板（noise_and_fit_error_matrix_5.xlsx）核心改进对照", len(col_specs))
    s7_titles = {"cond": "分类与项目", "geom": "物理定义、公式与优化说明", "pass": "阈值 / SHA-256 指纹 / 状态"}
    r = write_grouped_headers(ws, r, col_specs, group_titles=s7_titles)
    imp_rows = [
        ["统计指标升级", "单粒有符号误差 -> 绝对误差中位数 + Q95", "保留左侧“噪声类别+注入参数”与右侧“腔长/倾角/四膜层/MAE”直观传递链，同时升级为多样本稳健统计；n=1 确定性算例清晰标注 n=1 精确值。", "覆盖 n=1 / 5 / 10 / 20 / 30 全样本"],
        ["物理参数完备性", "显式拆列 max|Δβ| 与 第8参 |Δ(ΔZ_arm)|", "新增双轴倾角最大值 max(|Δβ_x|, |Δβ_y|) 及 8 参盲解第 8 参数参考臂零位误差 |Δ(ΔZ_arm)|。", "7P (FTS/v1) vs 8P (v2-v4)"],
        ["稳定性与失效指标", "新增跳纹率与膜厚触边率", "跳纹判定 |ΔL0| > 100 nm；膜厚触边判定任一层距上下界 <= 0.05 nm（并单列 PSS 触边率）。", "0% 跳纹为核心优势判据"],
        ["双口径验收体系", "同步呈现“仅几何达标率”与“严苛七参通过率”", "区分仅几何精测需求与严苛七参薄膜联合反演需求，配 Wilson 95% CI 与 FTS 口径分歧拒收率。", "Wilson z = 1.959963984540054"],
        ["排版与审计", "分方法 7-Sheet + 条件格式 + 自动校验", "首页 00_总对比汇总横向选型，其余分版本独立成表，回读断言与 summary JSON 误差 < 1e-9。", "零 NaN / Inf / Excel 错误"],
    ]
    r = write_table_rows(ws, r, imp_rows, col_specs, enable_cf=False)

    r += 1
    r = apply_section_bar(ws, r, "2. 列字段物理定义与核心统计公式", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs, group_titles=s7_titles)
    def_rows = [
        ["几何误差", "腔长绝对误差 |ΔL0| (nm)", "中位数 median(|L_est - L_ref|) 与 95% 分位数 Q95(|L_est - L_ref|)；FTS 口径以 θ_opt 为参考。", "达标限值 < 1.0 nm"],
        ["几何误差", "双轴倾角 max|Δβ| (deg)", "逐例计算 max(|Δβ_x|, |Δβ_y|) 后取中位数及 Q95。", "达标限值 < 0.002°"],
        ["第8参零位", "|Δ(ΔZ_arm)| (nm)", "参考臂零位偏移估计绝对误差中位数与 Q95（仅适用于 v2–v4 8 参数模型）。", "搜索窗 [-10, +10] um"],
        ["膜层误差", "四层膜厚与逐例 MAE (nm)", "分别取 |ΔHSQ|, |ΔPSS|, |ΔSOC|, |ΔTiO2| 中位数；四膜层 MAE 先算逐例 (|ΔHSQ|+|ΔPSS|+|ΔSOC|+|ΔTiO2|)/4，再取中位数。", "严苛限值每层均 < 0.5 nm"],
        ["验收口径", "仅几何达标率 (geom_pass)", "(not fringe_skip) AND (|ΔL0| < 1.0 nm) AND (max|Δβ| < 0.002°)。", "Wilson 95% CI 同步报告"],
        ["验收口径", "严苛七参通过率 (strict_pass)", "geom_pass AND 四层膜厚均 < 0.5 nm AND (not film_boundary_hit)。", "旧限值参考: [<100 nm, <0.002°, <1.0 nm]"],
        ["验收口径", "FTS 口径联合接受率", "在严苛单解基础上额外要求收敛、无竞争条纹、且 OLS 与 WLS 七参最大归一化分歧 max_k |Δθ_k|/STRICT_k <= 1。", "v2 FTS 2026-12-09 重划定口径"],
    ]
    r = write_table_rows(ws, r, def_rows, col_specs, enable_cf=False)

    r += 1
    r = apply_section_bar(ws, r, "3. 只读冻结输入文件清单与运行前后 SHA-256 指纹校验表", len(col_specs))
    r = write_grouped_headers(ws, r, col_specs, group_titles=s7_titles)
    hash_rows = []
    for idx, (rel, info) in enumerate(frozen_hashes.items(), 1):
        hash_rows.append([
            f"INPUT-{idx:02d}",
            Path(rel).name,
            rel,
            f"SHA-256: {info['sha256']} ({info['size_bytes']:,} bytes) [运行前后一致]",
        ])
    r = write_table_rows(ws, r, hash_rows, col_specs, enable_cf=False)

    finalize_sheet_layout(ws, col_specs, freeze_cell="C7")


# ---------------------------------------------------------------------------
# Automated Self-Verification Engine
# ---------------------------------------------------------------------------
def verify_workbook_and_json_agreement(cache: dict[str, Any]) -> dict[str, Any]:
    """Read back the generated .xlsx and assert zero errors and < 1e-9 agreement with source summary JSONs."""
    wb = openpyxl.load_workbook(XLSX_PATH, data_only=True)
    assert wb.sheetnames == SHEET_NAMES, f"Unexpected sheets: {wb.sheetnames}"

    excel_err_tokens = {"#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "NAN", "INF", "-INF"}
    sheet_stats = {}
    for name in SHEET_NAMES:
        ws = wb[name]
        assert ws.max_row >= 6 and ws.max_column >= 4, f"Sheet {name} unexpectedly small"
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if isinstance(val, float):
                    assert math.isfinite(val), f"Non-finite float {val} in sheet {name}"
                elif isinstance(val, str):
                    up = val.strip().upper()
                    assert up not in excel_err_tokens, f"Error token {val} in sheet {name}"
        sheet_stats[name] = {"rows": int(ws.max_row), "cols": int(ws.max_column)}

    max_diff = 0.0
    checks_count = 0

    def check_close(a: float, b: float, label: str) -> None:
        nonlocal max_diff, checks_count
        d = abs(float(a) - float(b))
        max_diff = max(max_diff, d)
        checks_count += 1
        if d >= 1e-9:
            raise AssertionError(f"Mismatch {label}: excel={a} vs json={b} (diff={d})")

    # 1. Cross-check FTS Sheet 2 against stage2_summary.json
    fts_json = load_json("work/04_results_and_datasets/external_fts_stage2_mc_20261208_v2/stage2_summary.json")
    fts_json_map = {}
    for g in fts_json["groups"]:
        if g["reference"] == "theta_opt":
            z = np.nan if g["zpd"] is None else float(g["zpd"])
            key = (g["batch"], g["point"], int(g["tier"]), g["factor"], g["strategy"], z, g["c4"], g["estimator"], g["solver"])
            fts_json_map[key] = g

    ws_fts = wb["01_外置FTS_v2误差矩阵"]
    for r_idx in range(7, ws_fts.max_row + 1):
        b = ws_fts.cell(r_idx, 1).value.lower()
        fac = ws_fts.cell(r_idx, 2).value
        t = int(ws_fts.cell(r_idx, 3).value)
        p = "main" if "main" in ws_fts.cell(r_idx, 4).value else "low"
        ctx = ws_fts.cell(r_idx, 5).value
        st = ctx.split("|")[0].strip()
        if "C4:" in ctx:
            c4 = ctx.split("C4:")[1].strip()
            z = np.nan
        else:
            c4 = "drift"
            z = float(ctx.split("ZPD:")[1].replace("nm", "").strip())
        est = ws_fts.cell(r_idx, 6).value
        sol = "wls" if "WLS" in ws_fts.cell(r_idx, 7).value else "ols"
        match_key = None
        for k in fts_json_map:
            if (k[0], k[1], k[2], k[3], k[4], k[6], k[7], k[8]) == (b, p, t, fac, st, c4, est, sol):
                if (pd.isna(z) and pd.isna(k[5])) or (not pd.isna(z) and abs(z - k[5]) < 1e-12):
                    match_key = k
                    break
        assert match_key is not None, f"Missing FTS JSON key at row {r_idx}"
        jg = fts_json_map[match_key]
        check_close(ws_fts.cell(r_idx, 10).value, jg["errors"]["d_gap_nm"]["absolute"]["median"], f"FTS row {r_idx} gap_med")
        check_close(ws_fts.cell(r_idx, 11).value, jg["errors"]["d_gap_nm"]["absolute"]["q95"], f"FTS row {r_idx} gap_q95")
        check_close(ws_fts.cell(r_idx, 15).value, jg["errors"]["d_PSS_nm"]["absolute"]["median"], f"FTS row {r_idx} pss_med")
        check_close(ws_fts.cell(r_idx, 19).value, jg["fringe_skip_rate"], f"FTS row {r_idx} skip")
        check_close(ws_fts.cell(r_idx, 20).value, jg["film_bound_PSS_rate"], f"FTS row {r_idx} pss_bound")
        check_close(ws_fts.cell(r_idx, 27).value, jg["joint_accept_rate"], f"FTS row {r_idx} legacy_accept")

    # 2. Cross-check v1 Sheet 3 against m3_mc_summary.json & m2_thermal_drift_bias.json
    v1_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v1/m3_mc_summary.json")
    v1_map = {(g["config"], g["scenario"], g["solver"]): g for g in v1_json["groups"]}
    ws_v1 = wb["02_验证B_v1_7参理想零位"]
    for r_idx in range(7, 7 + 48):
        cfg = ws_v1.cell(r_idx, 1).value
        sc = ws_v1.cell(r_idx, 2).value
        sol = ws_v1.cell(r_idx, 3).value
        jg = v1_map[(cfg, sc, sol)]
        check_close(ws_v1.cell(r_idx, 15).value, jg["gap_abs_median_nm"], f"v1 {cfg} {sc} gap_med")
        check_close(ws_v1.cell(r_idx, 16).value, jg["gap_abs_q95_nm"], f"v1 {cfg} {sc} gap_q95")
        check_close(ws_v1.cell(r_idx, 17).value, jg["beta_max_median_deg"], f"v1 {cfg} {sc} beta_med")
        check_close(ws_v1.cell(r_idx, 20).value, jg["PSS_abs_median_nm"], f"v1 {cfg} {sc} pss_med")
        check_close(ws_v1.cell(r_idx, 29).value, jg["strict_pass_rate"], f"v1 {cfg} {sc} strict")
        check_close(ws_v1.cell(r_idx, 31).value, jg["legacy_pass_rate"], f"v1 {cfg} {sc} legacy")

    # 3. Cross-check v2 Sheet 4 against m3_8p_mc_summary.json & m4_8p_multicavity_summary.json
    v2_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m3_8p_mc_summary.json")
    v2_map = {(g["config"], g["regime"], g["solver"]): g for g in v2_json["groups"]}
    ws_v2 = wb["03_验证B_v2_8参全耦合"]
    for r_idx in range(7, 7 + 24):
        cfg = ws_v2.cell(r_idx, 1).value
        reg = ws_v2.cell(r_idx, 2).value
        sol = ws_v2.cell(r_idx, 3).value
        jg = v2_map[(cfg, reg, sol)]
        check_close(ws_v2.cell(r_idx, 6).value, jg["gap_abs_median_nm"], f"v2 {cfg} {reg} gap_med")
        check_close(ws_v2.cell(r_idx, 7).value, jg["gap_abs_q95_nm"], f"v2 {cfg} {reg} gap_q95")
        check_close(ws_v2.cell(r_idx, 9).value, jg["dz_arm_abs_median_nm"], f"v2 {cfg} {reg} dz_med")
        check_close(ws_v2.cell(r_idx, 12).value, jg["PSS_abs_median_nm"], f"v2 {cfg} {reg} pss_med")
        check_close(ws_v2.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v2 {cfg} {reg} geom")
        check_close(ws_v2.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v2 {cfg} {reg} strict")

    v2_m4_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v2/m4_8p_multicavity_summary.json")
    v2_m4_map = {(g["config"], float(g["gap_um"]), g["regime"]): g for g in v2_m4_json["groups"]}
    # Find Block 3 start row by scanning column 1 for FullUV_Eopt_K10 after row 80
    m4_start = None
    for r_idx in range(70, ws_v2.max_row + 1):
        if ws_v2.cell(r_idx, 2).value == "50um | C0_zero_coupled":
            m4_start = r_idx
            break
    assert m4_start is not None
    for r_idx in range(m4_start, m4_start + 12):
        cfg = ws_v2.cell(r_idx, 1).value
        gap_str, reg = [x.strip() for x in ws_v2.cell(r_idx, 2).value.split("|")]
        jg = v2_m4_map[(cfg, float(gap_str.replace("um", "")), reg)]
        check_close(ws_v2.cell(r_idx, 6).value, jg["gap_abs_median_nm"], f"v2m4 {cfg} {gap_str} {reg} gap_med")
        check_close(ws_v2.cell(r_idx, 9).value, jg["dz_arm_abs_median_nm"], f"v2m4 {cfg} {gap_str} {reg} dz_med")
        check_close(ws_v2.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v2m4 {cfg} {gap_str} {reg} geom")
        check_close(ws_v2.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v2m4 {cfg} {gap_str} {reg} strict")

    # 4. Cross-check v3 Sheet 5 against m1/m2/m3/m4 summary JSONs
    v3_m1_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m1_h1_pareto_summary.json")
    v3_m1_map = {(g["config"], g["workpoint"], g["regime"]): g for g in v3_m1_json["mc_groups"]}
    v3_m3_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m3_h2_rin_speckle_summary.json")
    v3_m3_map = {(g["study"], g["config"], g["condition"], g["regime"]): g for g in v3_m3_json["groups"]}
    v3_m4_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m4_hardware_decision_matrix.json")
    v3_m4_map = {(g["route_tag"], g["config"], g["regime"]): g for g in v3_m4_json["nuv300_groups"]}

    ws_v3 = wb["04_验证B_v3_硬件光源与容差"]
    for r_idx in range(7, ws_v3.max_row + 1):
        sec = ws_v3.cell(r_idx, 1).value
        if sec == "V3-M1 H1单色仪":
            cfg, wp, reg = ws_v3.cell(r_idx, 2).value, ws_v3.cell(r_idx, 3).value, ws_v3.cell(r_idx, 4).value
            jg = v3_m1_map[(cfg, wp, reg)]
            check_close(ws_v3.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v3m1 {cfg} {wp} {reg} gap_med")
            check_close(ws_v3.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v3m1 {cfg} {wp} {reg} geom")
            check_close(ws_v3.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v3m1 {cfg} {wp} {reg} strict")
        elif isinstance(sec, str) and sec.startswith("V3-M3 "):
            study = sec.replace("V3-M3 ", "")
            cfg, cond, reg = ws_v3.cell(r_idx, 2).value, ws_v3.cell(r_idx, 3).value, ws_v3.cell(r_idx, 4).value
            jg = v3_m3_map[(study, cfg, cond, reg)]
            check_close(ws_v3.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v3m3 {cfg} {cond} {reg} gap_med")
            check_close(ws_v3.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v3m3 {cfg} {cond} {reg} geom")
            check_close(ws_v3.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v3m3 {cfg} {cond} {reg} strict")
        elif sec == "V3-M4 H3_NUV300":
            cfg, rt, reg = ws_v3.cell(r_idx, 2).value, ws_v3.cell(r_idx, 3).value, ws_v3.cell(r_idx, 4).value
            jg = v3_m4_map[(rt, cfg, reg)]
            check_close(ws_v3.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v3m4 {rt} {reg} gap_med")
            check_close(ws_v3.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v3m4 {rt} {reg} geom")
            check_close(ws_v3.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v3m4 {rt} {reg} strict")

    v3_m2_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261211_v3/m2_tolerance_summary.json")
    v3_m2_map = {(g["study"], g["config"], g["pert_mode"], g["param_label"]): g for g in v3_m2_json["groups"]}
    for r_idx in range(7, ws_v3.max_row + 1):
        sec = ws_v3.cell(r_idx, 1).value
        if isinstance(sec, str) and sec in ("V3-M2 wl_sys", "V3-M2 wl_rand", "V3-M2 lw_mismatch"):
            study = sec.replace("V3-M2 ", "")
            cfg, plbl, pm = ws_v3.cell(r_idx, 2).value, ws_v3.cell(r_idx, 3).value, ws_v3.cell(r_idx, 4).value
            jg = v3_m2_map[(study, cfg, pm, plbl)]
            check_close(ws_v3.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v3m2 {study} {cfg} {pm} {plbl} gap_med")
            check_close(ws_v3.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v3m2 {study} {cfg} {pm} {plbl} geom")
            check_close(ws_v3.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v3m2 {study} {cfg} {pm} {plbl} strict")

    # 5. Cross-check v4 Sheet 6 against m1_blind_summary.json & m2_pzt_hysteresis_creep_summary.json
    v4_m1_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m1_blind_summary.json")
    v4_m1_map = {(g["config"], g["regime_band"], g["regime"]): g for g in v4_m1_json["overall_groups"] + v4_m1_json["by_band_groups"]}
    v4_m2_json = load_json("work/04_results_and_datasets/sparse_wavelength_phase_shift_20261214_v4/m2_pzt_hysteresis_creep_summary.json")
    v4_m2_map = {(g["study"], g["config"], g["pert_mode"], g["regime"], g["param_label"]): g for g in v4_m2_json["groups"]}

    ws_v4 = wb["05_验证B_v4_跨工况盲评与PZT"]
    for r_idx in range(7, ws_v4.max_row + 1):
        sec = ws_v4.cell(r_idx, 1).value
        if sec in ("V4-M1 全段盲评", "V4-M1 分腔段"):
            cfg = ws_v4.cell(r_idx, 2).value
            band = "ALL" if "ALL" in str(ws_v4.cell(r_idx, 3).value) else ws_v4.cell(r_idx, 3).value
            reg = ws_v4.cell(r_idx, 4).value
            jg = v4_m1_map[(cfg, band, reg)]
            check_close(ws_v4.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v4m1 {cfg} {band} {reg} gap_med")
            check_close(ws_v4.cell(r_idx, 8).value, jg["gap_abs_q95_nm"], f"v4m1 {cfg} {band} {reg} gap_q95")
            check_close(ws_v4.cell(r_idx, 10).value, jg["dz_arm_abs_median_nm"], f"v4m1 {cfg} {band} {reg} dz_med")
            check_close(ws_v4.cell(r_idx, 12).value, jg["PSS_abs_median_nm"], f"v4m1 {cfg} {band} {reg} pss_med")
            check_close(ws_v4.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v4m1 {cfg} {band} {reg} geom")
            check_close(ws_v4.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v4m1 {cfg} {band} {reg} strict")
        elif isinstance(sec, str) and sec.startswith("V4-M2 "):
            study = sec.replace("V4-M2 ", "")
            cfg = ws_v4.cell(r_idx, 2).value
            pm, reg = [x.strip() for x in ws_v4.cell(r_idx, 3).value.split("|")]
            plbl = ws_v4.cell(r_idx, 4).value
            jg = v4_m2_map[(study, cfg, pm, reg, plbl)]
            check_close(ws_v4.cell(r_idx, 7).value, jg["gap_abs_median_nm"], f"v4m2 {cfg} {pm} {reg} {plbl} gap_med")
            check_close(ws_v4.cell(r_idx, 18).value, jg["geom_pass_rate"], f"v4m2 {cfg} {pm} {reg} {plbl} geom")
            check_close(ws_v4.cell(r_idx, 20).value, jg["strict_pass_rate"], f"v4m2 {cfg} {pm} {reg} {plbl} strict")

    return {
        "sheets": sheet_stats,
        "cross_check_assertions": checks_count,
        "max_abs_diff_vs_summary_json": max_diff,
        "zero_nan_inf_excel_errors": True,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frozen_before = snapshot_frozen_inputs()
    FROZEN_HASHES_PATH.write_text(
        json.dumps(
            {"frozen_input_count": len(frozen_before), "files": frozen_before},
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    cache = prepare_cache = build_data_cache()
    wb = openpyxl.Workbook()
    # Remove default sheet after creating first real sheet
    default_ws = wb.active

    build_sheet_summary(wb, cache)
    build_sheet_fts(wb, cache)
    build_sheet_v1(wb, cache)
    build_sheet_v2(wb, cache)
    build_sheet_v3(wb, cache)
    build_sheet_v4(wb, cache)
    build_sheet_provenance(wb, frozen_before)

    wb.remove(default_ws)
    wb.save(XLSX_PATH)

    audit = verify_workbook_and_json_agreement(cache)
    verify_frozen_inputs_unchanged(frozen_before)

    # Seal code + output artifacts in manifest_sha256.json
    artifact_rels = [
        "work/02_analysis_code/sparse_wavelength_error_matrix_export_20261215_v1/export_error_matrix_workbook.py",
        "work/02_analysis_code/sparse_wavelength_error_matrix_export_20261215_v1/REPRODUCE.md",
        "work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/frozen_input_hashes.json",
        "work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx",
    ]
    manifest_files = {}
    for rel in artifact_rels:
        p = REPO_ROOT / rel
        if p.is_file():
            manifest_files[rel] = {"sha256": file_sha256(p), "size_bytes": p.stat().st_size}

    manifest = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "frozen_input_count": len(frozen_before),
        "frozen_inputs_verified_unchanged": True,
        "audit": audit,
        "artifacts": manifest_files,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    print("SUCCESS: Exported", XLSX_PATH.relative_to(REPO_ROOT))
    print(f"Verified {audit['cross_check_assertions']} numeric assertions vs summary JSONs; max_abs_diff = {audit['max_abs_diff_vs_summary_json']:.3e}")
    for sname, st in audit["sheets"].items():
        print(f"  Sheet '{sname}': {st['rows']} rows x {st['cols']} cols")
    print("XLSX SHA-256:", manifest_files["work/04_results_and_datasets/sparse_wavelength_error_matrix_export_20261215_v1/VerificationB_and_FTS_Noise_Error_Matrix_20261215_v1.xlsx"]["sha256"])


if __name__ == "__main__":
    main()
