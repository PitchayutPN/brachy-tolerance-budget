"""Compute tolerance budgets for every synthetic plan and group.

    python examples/run_example.py
    python examples/run_example.py --curves my_curves.csv --plans my_plans.csv --out my_budgets.csv

Writes one row per plan and group: gradient index g, budgets for a 2-Gy allowance and for the
plan's margin to the 90-Gy EMBRACE II aim (directional surrogate and conservative additive
bound), and the closed-form approximations. Budgets are combined per-axis SDs in mm
(systematic:random 1:1.5, four fractions, 95th-percentile criterion).
"""
import argparse
import csv
import time
from pathlib import Path

import numpy as np

from tolerance_budget import formula_budget, gradient_index, read_curves_csv, tolerance_budget, write_rows

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--curves", default=ROOT / "data/synthetic/response_curves_synthetic.csv")
    ap.add_argument("--plans", default=ROOT / "data/synthetic/plans_synthetic.csv")
    ap.add_argument("--out", default=ROOT / "examples/expected_output/budgets_synthetic.csv")
    ap.add_argument("--courses", type=int, default=10000)
    a = ap.parse_args()

    curves = read_curves_csv(a.curves)
    plans = {r["plan_id"]: r for r in csv.DictReader(open(a.plans))}
    rows, t0 = [], time.time()
    for (pid, group), cur in sorted(curves.items()):
        d0, m = float(plans[pid]["d90_nominal_gy"]), float(plans[pid]["margin_gy"])
        g = gradient_index(cur)
        row = {"plan_id": pid, "group": group, "d90_nominal_gy": d0, "margin_gy": m, "g_pct_per_mm": round(g, 4)}
        for name, M in (("2gy", 2.0), ("margin", m)):
            row[f"budget_{name}_mm"] = round(tolerance_budget(cur, d0, M, n_courses=a.courses), 4)
            row[f"budget_{name}_additive_mm"] = round(tolerance_budget(cur, d0, M, n_courses=a.courses, surrogate="additive"), 4)
            row[f"formula_{name}_mm"] = round(formula_budget(M, g), 4) if M > 0 else np.nan
            row[f"formula_{name}_conservative_mm"] = round(formula_budget(M, g, conservative=True), 4) if M > 0 else np.nan
        rows.append(row)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    write_rows(rows, a.out)
    w = [r for r in rows if r["group"] == "whole_applicator"]
    print(f"{len(rows)} plan-group budgets in {time.time() - t0:.1f} s -> {a.out}")
    print("median whole-applicator budget, 2 Gy: %.2f mm" % np.median([r["budget_2gy_mm"] for r in w]))


if __name__ == "__main__":
    main()
