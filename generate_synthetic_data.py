"""Generate the synthetic example data set in data/synthetic/.

The plans are INVENTED. They contain no patient data and are not derived from any patient
plan. Response curves follow a smooth parametric model,

    f(x) = -a·|x|·tanh(|x| / 2) - s·x        (% change of HR-CTV D90 for a shift x in mm),

which is quadratic near zero, linear beyond ~2 mm, and asymmetric through s. The steepness a
of each group is drawn so that the gradient index g spans a range typical of hybrid
intracavitary/interstitial implants (whole applicator steepest, single needle shallowest).

    python examples/generate_synthetic_data.py            # writes data/synthetic/*.csv
"""
from pathlib import Path

import numpy as np

from tolerance_budget import AXES, margin_to_aim, write_rows

N_PLANS = 20
SEED = 20261206
SHIFTS = [-10, -7, -5, -3, -2, -1, 1, 2, 3, 5, 7, 10]
# typical gradient index (%/mm): (median, multiplicative spread) per group
GROUPS = {"whole_applicator": (2.2, 1.15), "tandem": (0.65, 1.35), "ring": (0.75, 1.35),
          "needles": (0.55, 1.4), "dominant_needle": (0.22, 1.35)}


def response(x, a, s):
    x = np.asarray(x, float)
    return -(a * np.abs(x) * np.tanh(np.abs(x) / 2.0) + s * x)


def main(out=Path(__file__).resolve().parents[1] / "data" / "synthetic"):
    rng = np.random.default_rng(SEED)
    out.mkdir(parents=True, exist_ok=True)
    curves, plans = [], []
    for p in range(1, N_PLANS + 1):
        pid = f"SYN{p:02d}"
        d0 = float(np.clip(rng.normal(7.85, 0.22), 7.2, 8.4))       # nominal HR-CTV D90 per fraction (Gy)
        plans.append({"plan_id": pid, "d90_nominal_gy": round(d0, 3), "ebrt_eqd2_gy": 44.25,
                      "margin_gy": round(float(margin_to_aim(d0)), 3)})
        for group, (gmed, spread) in GROUPS.items():
            g_target = gmed * spread ** rng.normal(0, 1)
            a0 = g_target / np.tanh(1.0)                             # g ≈ a·tanh(1) for symmetric curves
            axis_scale = rng.uniform(0.6, 1.4, 3)
            axis_scale /= np.sqrt((axis_scale ** 2).mean())
            for ax, k in zip(AXES, axis_scale):
                a = a0 * k
                s = rng.normal(0, 0.25) * a                          # asymmetry
                for x, y in zip(SHIFTS, response(SHIFTS, a, s)):
                    curves.append({"plan_id": pid, "group": group, "axis": ax, "shift_mm": x,
                                   "d90_pct": round(float(y), 4)})
    write_rows(curves, out / "response_curves_synthetic.csv")
    write_rows(plans, out / "plans_synthetic.csv")
    print(f"wrote {len(plans)} synthetic plans and {len(curves)} curve points to {out}")


if __name__ == "__main__":
    main()
