#!/usr/bin/env python3
"""Audit same-ray adjacent-order union for one checkpoint-bound adaptive wavelength."""
import argparse
import hashlib
import json
from pathlib import Path

ROLES = ("child_interior", "child_rho1", "holdout_interior", "holdout_rho1", "legacy_16")

def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", type=Path, required=True)
    ap.add_argument("--checkpoint", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--fiber", type=int, default=3)
    ap.add_argument("--wavelength-nm", type=float, default=274.1875)
    ap.add_argument("--orders", type=int, nargs="+", default=[79, 80, 81])
    args = ap.parse_args()

    raw = args.groups.read_bytes()
    cp_raw = args.checkpoint.read_bytes()
    cp = json.loads(cp_raw)
    groups_hash = sha256(raw)
    if cp.get("groups_sha256", "").upper() != groups_hash:
        raise SystemExit("checkpoint groups_sha256 does not bind current groups.jsonl")
    rows = {}
    for line_no, line in enumerate(raw.splitlines(), 1):
        if not line.strip():
            continue
        d = json.loads(line)
        if d.get("fiber") == args.fiber and abs(float(d.get("wavelength_nm", -1)) - args.wavelength_nm) < 1e-10 and d.get("order") in args.orders:
            order = int(d["order"])
            if order in rows:
                raise SystemExit(f"duplicate target order {order}")
            rows[order] = d
    if sorted(rows) != sorted(args.orders):
        raise SystemExit(f"missing order rows: found {sorted(rows)}, expected {sorted(args.orders)}")
    for role in ROLES:
        counts = {int(r["angular_counts"][role]) for r in rows.values()}
        if len(counts) != 1:
            raise SystemExit(f"inconsistent angular sampling schema for {role}: {counts}")
    node_counts = {int(r["node_count"]) for r in rows.values()}
    if node_counts != {37}:
        raise SystemExit(f"unexpected source core node counts: {node_counts}")

    detail = {}
    for role in ROLES:
        totals = {m: 0 for m in rows}
        accepted = {m: 0 for m in rows}
        margins = {m: float("inf") for m in rows}
        union_acc = union_total = 0
        for i in range(37):
            masks = []
            total = None
            for m, row in rows.items():
                node = row["nodes"][i]
                a = node["angular"][role]
                total = int(a["total"])
                if total != int(row["angular_counts"][role]):
                    raise SystemExit(f"angular count mismatch: order={m} role={role}")
                mask = int(a["mask_hex"], 16)
                if mask.bit_count() != int(a["accepted"]):
                    raise SystemExit(f"mask/count mismatch: order={m} role={role} node={i+1}")
                accepted[m] += int(a["accepted"])
                totals[m] += total
                masks.append(mask)
                margins[m] = min(margins[m], float(node["correct_min_detector_margin_px"]))
            union_acc += __import__("functools").reduce(int.__or__, masks, 0).bit_count()
            union_total += total
        detail[role] = {
            "order_fraction": {str(m): accepted[m] / totals[m] for m in sorted(rows)},
            "same_ray_union_fraction": union_acc / union_total,
            "order_min_detector_margin_px": {str(m): margins[m] for m in sorted(rows)},
        }

    result = {
        "status": "FINITE_GEOMETRIC_SAME_RAY_UNION_DIAGNOSTIC_ONLY",
        "identity": {"fiber": args.fiber, "wavelength_nm": args.wavelength_nm, "orders": sorted(rows), "source_core_nodes": 37},
        "checkpoint": {"completed_groups": cp.get("completed_groups"), "selected_total": cp.get("selected_total"), "sha256": sha256(cp_raw)},
        "groups_jsonl_sha256": groups_hash,
        "role_results": detail,
        "limitations": [
            "Finite sampled ray geometry only; no continuous wavelength or NA/angular error bound.",
            "Does not establish order efficiency, detector-body/mechanical obstruction, optical throughput, or extracted FWHM.",
            "The union is valid only for the listed same-wavelength/orders and sampled source/angular rays."
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
