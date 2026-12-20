"""Accept an exported comparison only if the bundled data reproduces every field in it.

Usage: python3 website/tools/check_export.py <export.json>   (from the package folder, or give any path)
It re-reads website/dist/data.json (else website/public/data.json), checks the data hash, re-runs the
released search for the exported case at the code's 2021 rates and at the region pair's 2026 rates,
and compares the picks, costs, flags and counts. Exit 0 on a match, 1 with the first differences.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
PKG = os.path.dirname(SITE)


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no data.json in website/dist or website/public")


def cost(d, c, mult):
    return c[3] + c[2] * d["hours_per_month"] * d["rates_2021"][c[1]] * (mult[c[1]] if mult else 1.0)


def select(d, rows, mult, budget):
    best = None
    for i, c in enumerate(rows):
        if cost(d, c, mult) <= budget:
            key = (c[5], c[4], c[1], c[2])
            if best is None or key < best[0]:
                best = (key, i)
    return None if best is None else best[1]


def material(d, rows, a, b):
    if a is None or b is None or a == b:
        return False
    l0, l1 = rows[a][5], rows[b][5]
    return abs(l1 - l0) / l0 > d["material_threshold"] if l0 > 0 else l1 > 0


def describe(d, rows, i, mult):
    if i is None:
        return None
    c = rows[i]
    return {"provider": d["providers"][c[0]], "vm": d["vm_names"][c[1]], "count": c[2], "design": c[6],
            "monthly_cost_usd": cost(d, c, mult), "modelled_latency": c[5]}


def close(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and abs(a - b) <= 1e-6 * max(1.0, abs(b))
    return a == b


def main(path):
    exp = json.load(open(path))
    d = load_data()
    problems = []
    body = {k: v for k, v in d.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != d["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp.get("data_sha256") != d["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != d["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    case = exp.get("case", {})
    w, budget, scen = case.get("workload"), case.get("budget_usd"), case.get("scenario")
    if w not in d["workloads"] or budget not in d["budgets"] or scen not in d["regional"]["multipliers"]:
        problems.append(f"unknown case {case}")
    else:
        mult = d["regional"]["multipliers"][scen]
        if exp.get("multipliers") != mult:
            problems.append("multipliers differ from the region pair's")
        rows = d["workloads"][w]["configs"]
        a, b = select(d, rows, None, budget), select(d, rows, mult, budget)
        want = {"pick_2021": describe(d, rows, a, None), "pick_2026": describe(d, rows, b, mult),
                "pick_2021_cost_at_2026_usd": None if a is None else cost(d, rows[a], mult),
                "material_change": material(d, rows, a, b), "same_configuration": a is not None and a == b,
                "workload_material_steps": sum(material(d, rows, select(d, rows, None, x), select(d, rows, mult, x)) for x in d["budgets"])}
        hits = sum(material(d, r, select(d, r, None, x), select(d, r, mult, x))
                   for r in (v["configs"] for v in d["workloads"].values()) for x in d["budgets"])
        want["scenario_pooled_rate"] = round(hits / (len(d["workloads"]) * len(d["budgets"])), 6)
        if abs(want["scenario_pooled_rate"] - d["regional"]["per_scenario_mean"][scen]) > 1e-6:
            problems.append("bundled per-pair rate differs from the recomputation")
        for key, value in want.items():
            got = exp.get(key)
            if isinstance(value, dict):
                if not isinstance(got, dict) or set(got) != set(value) or not all(close(got[k], value[k]) for k in value):
                    problems.append(f"{key}: export {got} != recomputed {value}")
            elif not close(got, value):
                problems.append(f"{key}: export {got} != recomputed {value}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({w}, {budget}, {scen})")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
