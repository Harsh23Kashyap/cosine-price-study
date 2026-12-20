"""Re-read every computed display value of the fix-round claims (C33 to C52) from its JSON pointer.

Usage: python3 validate/check_amendment_2_claims.py
Each value must be in the claim's display_values and its text, and must equal the pointer's value as formatted here.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = "results/extension/amend-2-main/summary.json"
B = "results/build-equivalence/summary.json"
PB = "results/price-basis-2026.json"
V = "results/amendment-2-validation.json"
R = "results/amendment-2-rerun.json"
R2 = "results/rerun-2.json"
S0 = "/slack_sweep/0.0000/first_seed"
T0 = "/slack_sweep/0.0000/totals_first_seed"
G = "/global_multiplier_control"
L = "/latency_cost_of_slack_2021_prices"
N5, N2 = "/n_sensitivity/500000000000", "/n_sensitivity/2000000000000"
DD = "/development_slice_D_descriptive"


def pct(x):
    return f"{100 * x:.1f}%"


def count(x):
    return f"{x:,}"


def pp(x):
    return f"{100 * x:.1f}"


def lo(x):
    return pct(x[0])


def hi(x):
    return pct(x[1])


def ss(m, k):
    return f"/slack_sweep/{m}/first_seed/{k}"


def printed_over(cells_by_workload, mode):
    r = [c["printed_cost_over_dump_cost"] for w in cells_by_workload for c in w["cells"]]
    if mode == "count":
        return str(sum(1 for x in r if x > 1 + 1e-9))
    if mode == "total":
        return str(len(r))
    return f"{max(r):.3f}"


CI = "/workload_resampling_ci95"
SPEC = [
    ("C33", "17.3%", A, S0 + "/cap_forced/mean", pct), ("C33", "13.4%", A, S0 + "/cap_forced" + CI, lo), ("C33", "22.1%", A, S0 + "/cap_forced" + CI, hi),
    ("C33", "17.4%", A, S0 + "/feasible_regret/mean", pct), ("C33", "13.9%", A, S0 + "/feasible_regret" + CI, lo), ("C33", "21.8%", A, S0 + "/feasible_regret" + CI, hi),
    ("C33", "312,083", A, T0 + "/cap_forced_count", count), ("C33", "313,481", A, T0 + "/feasible_regret_count", count),
    ("C33", "1,800,000", A, T0 + "/pairs", count), ("C33", "34.8%", A, "/primary_split_check/material_mean", pct),
    ("C34", "0", A, T0 + "/no_feasible_new_count", count), ("C34", "1,800,000", A, T0 + "/pairs", count),
    ("C35", "2.9%", A, S0 + "/equal_spend_regret/mean", pct), ("C35", "1.2%", A, S0 + "/equal_spend_regret" + CI, lo),
    ("C35", "5.1%", A, S0 + "/equal_spend_regret" + CI, hi), ("C35", "52,361", A, T0 + "/equal_spend_regret_count", count),
    ("C36", "34.8%", A, ss("0.0000", "material/mean"), pct), ("C36", "34.3%", A, ss("0.0200", "material/mean"), pct),
    ("C36", "32.8%", A, ss("0.0500", "material/mean"), pct), ("C36", "32.4%", A, ss("0.1000", "material/mean"), pct),
    ("C36", "25.0%", A, ss("0.1000", "material" + CI), lo), ("C36", "41.0%", A, ss("0.1000", "material" + CI), hi),
    ("C36", "32.4%", A, ss("0.1304", "material/mean"), pct), ("C36", "25.3%", A, ss("0.1304", "material" + CI), lo),
    ("C36", "40.7%", A, ss("0.1304", "material" + CI), hi), ("C36", "13.04%", A, "/slacks/4", lambda x: f"{100 * x:.2f}%"),
    ("C37", "24.2%", A, ss("0.0000", "hard_overrun/mean"), pct), ("C37", "16.3%", A, ss("0.0200", "hard_overrun/mean"), pct),
    ("C37", "7.0%", A, ss("0.0500", "hard_overrun/mean"), pct), ("C37", "0.3%", A, ss("0.1000", "hard_overrun/mean"), pct),
    ("C37", "0.0%", A, ss("0.1304", "hard_overrun/mean"), pct), ("C37", "17.4%", A, ss("0.0000", "feasible_regret/mean"), pct),
    ("C37", "19.3%", A, ss("0.0500", "feasible_regret/mean"), pct),
    ("C38", "2.7%", A, L + "/0.0500/median_rel_latency_increase", pct), ("C38", "7.2%", A, L + "/0.1000/median_rel_latency_increase", pct),
    ("C38", "11.5%", A, L + "/0.1304/median_rel_latency_increase", pct), ("C38", "105", A, L + "/0.1304/cells_with_increase_above_5pct", str),
    ("C38", "180", A, L + "/0.1304/cells", str),
    ("C39", "34.3%", A, G + "/first_seed/material/mean", pct), ("C39", "26.5%", A, G + "/first_seed/material" + CI, lo),
    ("C39", "44.1%", A, G + "/first_seed/material" + CI, hi), ("C39", "0.5", A, G + "/independent_minus_global/material/mean", pp),
    ("C39", "-0.2", A, G + "/independent_minus_global/material" + CI + "/0", pp), ("C39", "1.2", A, G + "/independent_minus_global/material" + CI + "/1", pp),
    ("C40", "0.0%", A, G + "/first_seed/equal_spend_regret/mean", pct), ("C40", "0", A, G + "/totals/equal_spend_regret_count", count),
    ("C41", "30.9%", A, S0 + "/material_0.05/leave_one_workload_out/min", pct), ("C41", "36.8%", A, S0 + "/material_0.05/leave_one_workload_out/max", pct),
    ("C41", "17.7%", A, S0 + "/material_0.10/leave_one_workload_out/min", pct), ("C41", "23.6%", A, S0 + "/material_0.10/leave_one_workload_out/max", pct),
    ("C41", "7.0%", A, S0 + "/material_0.15/leave_one_workload_out/min", pct), ("C41", "12.0%", A, S0 + "/material_0.15/leave_one_workload_out/max", pct),
    ("C41", "7.0%", A, S0 + "/material_0.15/leave_one_workload_out/means/B", pct), ("C41", "30.9%", A, S0 + "/material_0.05/leave_one_workload_out/means/B", pct),
    ("C41", "17.7%", A, S0 + "/material_0.10/leave_one_workload_out/means/B", pct),
    ("C42", "34.8%", A, S0 + "/without_G_and_H/material_0.05/mean", pct), ("C42", "25.3%", A, S0 + "/without_G_and_H/material_0.05" + CI, lo),
    ("C42", "46.3%", A, S0 + "/without_G_and_H/material_0.05" + CI, hi), ("C42", "23.7%", A, S0 + "/without_G_and_H/material_0.10/mean", pct),
    ("C42", "14.6%", A, S0 + "/without_G_and_H/material_0.10" + CI, lo), ("C42", "36.3%", A, S0 + "/without_G_and_H/material_0.10" + CI, hi),
    ("C42", "13.2%", A, S0 + "/without_G_and_H/material_0.15/mean", pct), ("C42", "5.5%", A, S0 + "/without_G_and_H/material_0.15" + CI, lo),
    ("C42", "23.7%", A, S0 + "/without_G_and_H/material_0.15" + CI, hi), ("C42", "7", A, S0 + "/without_G_and_H/material_0.05/n_workloads", str),
    ("C43", "10.6%", A, S0 + "/feasible_regret_0.10/mean", pct), ("C43", "7.0%", A, S0 + "/feasible_regret_0.10" + CI, lo),
    ("C43", "15.7%", A, S0 + "/feasible_regret_0.10" + CI, hi), ("C43", "4.5%", A, S0 + "/feasible_regret_0.15/mean", pct),
    ("C43", "1.6%", A, S0 + "/feasible_regret_0.15" + CI, lo), ("C43", "8.8%", A, S0 + "/feasible_regret_0.15" + CI, hi),
    ("C43", "inconclusive", A, S0 + "/feasible_regret_0.15/verdict", str),
    ("C44", "32.5%", A, N5 + "/rates/material/mean", pct), ("C44", "26.9%", A, N5 + "/rates/material" + CI, lo), ("C44", "39.3%", A, N5 + "/rates/material" + CI, hi),
    ("C44", "30.9%", A, N2 + "/rates/material/mean", pct), ("C44", "26.9%", A, N2 + "/rates/material" + CI, lo), ("C44", "34.6%", A, N2 + "/rates/material" + CI, hi),
    ("C44", "180", A, N5 + "/valid_2021_cells_total", str), ("C44", "180", A, N2 + "/valid_2021_cells_total", str),
    ("C45", "60.9%", A, DD + "/0.0000/rates/material", pct), ("C45", "31.4%", A, DD + "/0.0000/rates/cap_forced", pct),
    ("C45", "29.5%", A, DD + "/0.0000/rates/feasible_regret", pct), ("C45", "2.5%", A, DD + "/0.0000/rates/equal_spend_regret", pct),
    ("C45", "55.7%", A, DD + "/0.1304/rates/material", pct),
    ("C46", "200", B, "/reselect_cells_compared", str), ("C46", "10", B, "/comparisons", lambda x: str(len(x))),
    ("C47", "134", B, "/reselect", lambda x: printed_over(x, "count")), ("C47", "200", B, "/reselect", lambda x: printed_over(x, "total")),
    ("C47", "1.796", B, "/reselect", lambda x: printed_over(x, "max")),
    ("C48", "6", PB, "/summary/aws_vm_types", str), ("C48", "0.5%", PB, "/summary/aws_max_abs_change", pct),
    ("C48", "$0.091", PB, "/aws_us_east_1/0/reserved_1yr_standard_no_upfront", lambda x: f"${x:.3f}"),
    ("C48", "$0.091", PB, "/aws_us_east_1/0/code_rate", lambda x: f"${x:.3f}"),
    ("C49", "7", PB, "/summary/azure_vm_types", str), ("C49", "0", PB, "/summary/azure_vm_types_with_reservation_rows", str),
    ("C49", "0.1%", PB, "/summary/azure_savings_plan_over_code_min", lambda x: pct(x - 1)),
    ("C49", "17.3%", PB, "/summary/azure_savings_plan_over_code_max", lambda x: pct(x - 1)),
    ("C50", "1,115", V, "/checks", lambda x: count(sum(1 for c in x if c["ok"])) if all(c["ok"] for c in x) else "not all ok"),
    ("C50", "20", V, "/corruption_tests", lambda x: str(sum(1 for c in x if c["rejected"])) if all(c["rejected"] for c in x) else "not all rejected"),
    ("C51", "0", R, "/differences", lambda x: str(len(x))), ("C51", "157", R, "/compared", lambda x: str(len(x))),
    ("C52", "0", R2, "/differences", lambda x: str(len(x))), ("C52", "56", R2, "/compared", lambda x: str(len(x))),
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
    for cid, c in claims.items():
        if int(cid[1:]) >= 33:
            for v in c["display_values"]:
                if v not in c["text"]:
                    bad.append(f"{cid}: display value {v!r} not in text")
    print("PASS fix-round claims" if not bad else "FAIL fix-round claims", f"({len(SPEC)} values)")
    for b in bad:
        print(" ", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
