"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    import hashlib
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data")
    run = os.path.join(PKG, "results", "extension", data["source"]["run_id"])
    summary_path = os.path.join(run, "summary.json")
    if hashlib.sha256(open(summary_path, "rb").read()).hexdigest() != data["source"]["summary_sha256"]:
        problems.append("summary.json changed since the projection")
    prices = os.path.join(PKG, "data", "prices-2026.csv")
    if hashlib.sha256(open(prices, "rb").read()).hexdigest() != data["source"]["prices_sha256"]:
        problems.append("prices-2026.csv changed since the projection")
    summary = json.load(open(summary_path))
    if data["budgets"] != summary["budgets"]:
        problems.append("budgets differ from the sealed run")
    for w, v in data["workloads"].items():
        if abs(v["rate_s15"] - summary["primary"]["by_seed"]["0"]["per_workload"][w]) > 1e-12:
            problems.append(f"workload {w} rate differs from the sealed run")
        if len(v["configs"]) != sum(1 for _ in open(os.path.join(run, "continua", f"workload-{w}", "configs.tsv"))):
            problems.append(f"workload {w} configuration count differs from its dump")
    for name, rate in data["regional"]["per_scenario_mean"].items():
        if abs(rate - summary["regional_2026"]["per_scenario_mean"][name]) > 1e-6:
            problems.append(f"region pair {name} rate differs from the sealed run")
    if sorted(data["regional"]["multipliers"]) != sorted(summary["regional_2026"]["scenarios"]):
        problems.append("region pairs differ from the sealed run")
    public = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
    if json.load(open(public)) != data:
        problems.append("dist/data.json differs from public/data.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
