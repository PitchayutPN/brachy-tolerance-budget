# tolerance-budget

Plan-specific geometric tolerance budgets for HDR brachytherapy, from directional dose–response curves.

This repository accompanies the article *Plan-specific geometric tolerance budgets for hybrid intracavitary/interstitial cervical brachytherapy: a directional dose–response surrogate validated against Monte Carlo error simulation* (P. Nakkrasae, S. Ongwattanakul, P. Dankulchai, J. Arnin; submitted to Zeitschrift für Medizinische Physik).

**It contains code and synthetic example data only. No patient data are included or derivable from it.**

## What it does

A tolerance budget is the largest per-axis error SD that a plan can absorb before the 95th-percentile dose change over the treatment course exceeds an allowance, such as 2 Gy EQD2 or the plan's margin to the EMBRACE II HR-CTV aim. From a few rigid-shift dose calculations per plan, the code:

| Step | Function | Paper |
|---|---|---|
| Build response curves from shift calculations | `make_curves`, `read_curves_csv` | Section 2.2 |
| Directional surrogate for any 3D displacement | `directional_delta` | eq. (1) |
| Additive surrogate (conservative bound) | `additive_delta` | eq. (2) |
| Four-fraction EQD2 change under systematic + random errors | `sample_errors`, `course_change` | eq. (3) |
| Tolerance budget by inversion | `tolerance_budget` | eq. (4) |
| Gradient index from the ±2-mm shifts | `gradient_index` | eq. (5) |
| Closed-form approximation 0.66·(M/g)^0.79 | `formula_budget` | eq. (6) |

## Install

```bash
python -m pip install .            # NumPy only
python -m pip install ".[test]"    # + pytest
```

Python 3.8 or later.

## Synthetic example (runs without any clinical data)

```bash
pytest -q                                   # 12 tests, about 1 s
python examples/generate_synthetic_data.py  # regenerates data/synthetic/
python examples/run_example.py              # budgets for 20 synthetic plans × 5 groups, about 25 s
```

The 20 synthetic plans are invented. Their curves follow a smooth parametric model whose steepness spans the range typical of hybrid implants (whole applicator steepest, a single needle shallowest). They illustrate the workflow and are not clinical results. Reference output is in `examples/expected_output/budgets_synthetic.csv`.

## Using it on your own plans

1. Calculate HR-CTV D90 after rigid shifts of each dwell group (see `docs/data_format.md`); the paper used ±1, 2, 3, 5, 7 and 10 mm along three axes.
2. Write the curves and nominal doses in the CSV format of `docs/data_format.md`.
3. Run `python examples/run_example.py --curves your_curves.csv --plans your_plans.csv --out your_budgets.csv`.

```python
import tolerance_budget as tb
curves = tb.read_curves_csv("your_curves.csv")[("PLAN01", "whole_applicator")]
M = tb.margin_to_aim(7.9)                         # Gy above the 90-Gy aim
b = tb.tolerance_budget(curves, 7.9, M)           # mm, combined per-axis SD
b_quick = tb.formula_budget(M, tb.gradient_index(curves), conservative=True)
```

## Defaults and limitations

- **Defaults:** four fractions, systematic:random SD ratio 1:1.5, 95th-percentile criterion, errors clipped at ±15 mm, 10,000 courses, α/β = 10 Gy (target) and 3 Gy (organs).
- **Error model:** isotropic by default; unequal axes via `axis_weights`. Rigid groups, fixed dwell times and fixed anatomy.
- **Accuracy:** the directional surrogate slightly overestimates budgets compared with dose-engine Monte Carlo (median +4.9% in the paper). Use the additive bound or `conservative=True` where that matters.
- **Status:** for research use only. Not a medical device and not for clinical decisions.

## Citation and licence

Cite the article and this software (`CITATION.cff`). MIT licence.

## Contact

Jetsada Arnin (corresponding author), Department of Biomedical Engineering, Faculty of Engineering, Mahidol University — Jetsada.arn@mahidol.ac.th
