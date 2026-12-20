"""Re-read every computed display value of the AMENDMENT-1 claims (C24 to C32) from its JSON pointer.

Usage: python3 validate/check_amendment_claims.py
Each value must be in the claim's display_values and its text, and must equal the pointer's value as formatted here.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "results/extension/amend-1-main/summary.json"
V = "results/amendment-1-validation.json"
R = "results/amendment-1-rerun.json"
CT = "/cohort_thresholds/by_seed/0"
D = "/development_slice_D"


def pct(x):
    return f"{100 * x:.1f}%"


def count(x):
    return f"{x:,}"


SPEC = [
    ("C24", "22.1%", A, CT + "/0.10/mean", pct), ("C24", "15.1%", A, CT + "/0.10/ci95/0", pct), ("C24", "32.2%", A, CT + "/0.10/ci95/1", pct),
    ("C24", "10,000", A, "/draws_per_seed", count),
    ("C25", "10.8%", A, CT + "/0.15/mean", pct), ("C25", "4.5%", A, CT + "/0.15/ci95/0", pct), ("C25", "19.4%", A, CT + "/0.15/ci95/1", pct),
    ("C25", "inconclusive", A, "/cohort_thresholds/verdict_first_seed/0.15", str),
    ("C26", "856,141", A, "/cohort_thresholds/changed_pairs_first_seed/n", count),
    ("C26", "73.1%", A, "/cohort_thresholds/changed_pairs_first_seed/share_rel_latency_above/0.05", pct),
    ("C26", "46.5%", A, "/cohort_thresholds/changed_pairs_first_seed/share_rel_latency_above/0.10", pct),
    ("C26", "22.7%", A, "/cohort_thresholds/changed_pairs_first_seed/share_rel_latency_above/0.15", pct),
    ("C26", "9.1%", A, "/cohort_thresholds/changed_pairs_first_seed/quantiles/50", pct),
    ("C27", "1.4%", A, "/cohort_dose_response_independent/0.10/0.02/mean", pct), ("C27", "3.9%", A, "/cohort_dose_response_independent/0.10/0.05/mean", pct),
    ("C27", "11.5%", A, "/cohort_dose_response_independent/0.10/0.1/mean", pct), ("C27", "22.2%", A, "/cohort_dose_response_independent/0.10/0.15/mean", pct),
    ("C27", "0.6%", A, "/cohort_dose_response_independent/0.15/0.02/mean", pct), ("C27", "2.3%", A, "/cohort_dose_response_independent/0.15/0.05/mean", pct),
    ("C27", "5.7%", A, "/cohort_dose_response_independent/0.15/0.1/mean", pct), ("C27", "10.9%", A, "/cohort_dose_response_independent/0.15/0.15/mean", pct),
    ("C28", "13.1%", A, "/cohort_regional_2026/0.10/mean", pct), ("C28", "11.0%", A, "/cohort_regional_2026/0.10/ci95/0", pct),
    ("C28", "14.9%", A, "/cohort_regional_2026/0.10/ci95/1", pct), ("C28", "5.9%", A, "/cohort_regional_2026/0.15/mean", pct),
    ("C28", "3.7%", A, "/cohort_regional_2026/0.15/ci95/0", pct), ("C28", "8.3%", A, "/cohort_regional_2026/0.15/ci95/1", pct),
    ("C28", "14.0%", A, "/cohort_regional_2026/0.05/mean", pct),
    ("C29", "60.9%", A, D + "/by_seed/0/material_0.05/mean", pct), ("C29", "54.9%", A, D + "/by_seed/0/material_0.10/mean", pct),
    ("C29", "47.1%", A, D + "/by_seed/0/material_0.15/mean", pct),
    ("C29", "48.8%", A, D + "/by_seed/0/material_0.05/ci95_budget_resampling/0", pct), ("C29", "71.4%", A, D + "/by_seed/0/material_0.05/ci95_budget_resampling/1", pct),
    ("C29", "42.8%", A, D + "/by_seed/0/material_0.10/ci95_budget_resampling/0", pct), ("C29", "66.7%", A, D + "/by_seed/0/material_0.10/ci95_budget_resampling/1", pct),
    ("C29", "33.2%", A, D + "/by_seed/0/material_0.15/ci95_budget_resampling/0", pct), ("C29", "60.3%", A, D + "/by_seed/0/material_0.15/ci95_budget_resampling/1", pct),
    ("C29", "10,000", A, "/draws_per_seed", count),
    ("C30", "3.5%", A, D + "/by_seed/0/class_switch/mean", pct), ("C30", "38.3%", A, D + "/by_seed/0/overrun/mean", pct),
    ("C30", "10.6%", A, D + "/dose_response_independent/0.02/0.05/mean", pct),
    ("C31", "212", V, "/checks", lambda x: str(sum(1 for c in x if c["ok"])) if len(x) == sum(1 for c in x if c["ok"]) else "not all ok"),
    ("C31", "15", V, "/corruption_tests", lambda x: str(sum(1 for c in x if c["rejected"])) if all(c["rejected"] for c in x) else "not all rejected"),
    ("C31", "5%", A, "/cohort_thresholds/five_percent_equals_main_1_primary", lambda x: "5%" if x is True else "identity failed"),
    ("C32", "0", R, "/differences", lambda x: str(len(x))), ("C32", "62", R, "/compared", lambda x: str(len(x))),
]


def resolve(path, pointer):
    with open(os.path.join(PKG, path)) as f:
        o = json.load(f)
    for k in pointer.strip("/").split("/"):
        o = o[int(k)] if isinstance(o, list) else o[k]
    return o


def main():
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = {c["id"]: c for c in json.load(f)["claims"]}
    bad = []
    for cid, shown, path, pointer, fmt in SPEC:
        c = claims.get(cid)
        got = fmt(resolve(path, pointer))
        if c is None or got != shown or shown not in c["text"] or (shown not in c["display_values"] and not shown.isalpha()):
            bad.append(f"{cid}: shown {shown!r}, pointer gives {got!r}")
    print("PASS amendment claims" if not bad else "FAIL amendment claims", f"({len(SPEC)} values)")
    for b in bad:
        print(" ", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
