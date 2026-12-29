"""Write public/data.json from validated results only.

Fails if a validation did not pass, if a validated input changed, or if this file's own re-selection
disagrees with the sealed run. The site's explorer repeats the same re-selection in the browser.
"""
import csv
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = os.path.join(PKG, "results", "extension", "main-1")
PROVIDERS = ["AWS", "GCP", "Azure"]
VM_NAMES = [
    ["r5d.large", "r5d.xlarge", "r5d.2xlarge", "r5d.4xlarge", "r5d.12xlarge", "r5d.24xlarge"],
    ["n1-highmem-2", "n1-highmem-4", "n1-highmem-8", "n1-highmem-16", "n1-highmem-32", "n1-highmem-64", "n1-highmem-96"],
    ["E2 v3", "E4 v3", "E8 v3", "E16 v3", "E20 v3", "E32 v3", "E64 v3"],
]
WORKLOADS = "ABCEFGHIJ"
BUDGETS = [5000.0 * k for k in range(1, 21)]
HOURS = 720
MATERIAL = 0.05
CLASS = {"B-Tree": "B-tree", "LSM": "LSM", "LSH": "LSH"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def check_input_hash(rel, expected, validation):
    path = os.path.join(PKG, rel)
    actual = sha256(path) if os.path.isfile(path) else None
    if actual == expected:
        return
    provenance = os.path.join(PKG, "RELEASE_COPY_PROVENANCE.json")
    if os.path.isfile(provenance):
        with open(provenance) as stream:
            record = json.load(stream)
        assert record.get("schema") == 1 and record.get("scope") == "publication-path-redaction", "unexpected release provenance"
        entry = record.get("files", {}).get(rel, {})
        if actual is not None and entry.get("original_sha256") == expected and entry.get("release_sha256") == actual:
            print(f"Verified path-redacted release copy: {rel}; original execution seal not revalidated")
            return
        withheld = record.get("withheld_inputs", {}).get(rel, {})
        if actual is None and rel.startswith("results/extension/") and rel.endswith("/receipt.json.gz"):
            if withheld.get("original_sha256") == expected and withheld.get("reason") == "execution-receipt-workstation-paths":
                print(f"Withheld original execution receipt: {rel}; original execution not revalidated")
                return
    raise AssertionError(f"{rel} changed or is missing after {validation}")


def read_dump(path):
    """configs.tsv: provider, one-hot VM counts, memory, storage cost, cost, latency, ..., design."""
    offsets = [0, 6, 13]
    rows = []
    for line in open(path):
        p = line.rstrip("\n").split("\t")
        prov = int(p[0])
        counts = [int(x) for x in p[1].split(",")]
        hot = [i for i, x in enumerate(counts) if x]
        assert len(hot) == 1, "expected one VM type per configuration"
        rows.append({"p": prov, "v": offsets[prov] + hot[0], "n": counts[hot[0]], "s": float(p[3]),
                     "c": float(p[4]), "l": float(p[5]), "d": CLASS.get(p[7], p[7])})
    return rows


def rates_from(rows):
    """Hourly rate per VM type, recovered from cost = storage + count x 720 x rate."""
    rates = {}
    for r in rows:
        rate = (r["c"] - r["s"]) / (r["n"] * HOURS)
        if r["v"] in rates:
            assert abs(rates[r["v"]] - rate) <= 1e-9 * max(1.0, rate), "inconsistent rate in a dump"
        rates[r["v"]] = rate
    return rates


def select(rows, rates, mult, budget):
    """Fastest configuration that fits; ties go to the lower 2021 cost, then the lower VM index and count."""
    best = None
    for i, r in enumerate(rows):
        cost = r["s"] + r["n"] * HOURS * rates[r["v"]] * mult[r["v"]]
        if cost <= budget:
            key = (r["l"], r["c"], r["v"], r["n"])
            if best is None or key < best[0]:
                best = (key, i)
    return None if best is None else best[1]


def material(rows, base, new):
    if base is None or new is None or base == new:
        return False
    l0, l1 = rows[base]["l"], rows[new]["l"]
    return abs(l1 - l0) / l0 > MATERIAL if l0 > 0 else l1 > 0


def regional_multipliers():
    table = {}
    for row in csv.DictReader(open(os.path.join(PKG, "data", "prices-2026.csv"))):
        table.setdefault(row["scenario"], {})[(row["provider"].upper(), row["vm"])] = float(row["hourly_usd"])
    keys = [(PROVIDERS[p].upper(), n) for p in range(3) for n in VM_NAMES[p]]
    ref = {**table["aws-us-east-1"], **table["azure-eastus"]}
    out = {}
    for a in sorted(k for k in table if k.startswith("aws-")):
        for z in sorted(k for k in table if k.startswith("azure-")):
            region = {**table[a], **table[z]}
            out[f"{a}+{z}"] = [region[k] / ref[k] if k in region and k in ref else 1.0 for k in keys]
    return out


def main():
    validations = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        # older records list every input; the AMENDMENT-2 records pin the run's summary instead
        pinned = rec.get("inputs") or {os.path.join(rec["run"], "summary.json"): rec["summary_sha256"]}
        for rel, digest in pinned.items():
            check_input_hash(rel, digest, name)
    summary = json.load(open(os.path.join(RUN, "summary.json")))
    assert summary["budgets"] == BUDGETS

    workloads, all_rates = {}, {}
    for w in WORKLOADS:
        base = os.path.join(RUN, "continua", f"workload-{w}")
        rows = read_dump(os.path.join(base, "configs.tsv"))
        all_rates.update(rates_from(rows))
        mix = json.load(open(os.path.join(base, "workload.json")))["workload"]
        workloads[w] = {"mix": {k: mix[k] for k in ("lookup", "insert", "rmw", "blind_update", "range", "empty_range", "skew")},
                        "rate_s15": summary["primary"]["by_seed"]["0"]["per_workload"][w],
                        "configs": [[r["p"], r["v"], r["n"], r["s"], r["c"], r["l"], r["d"]] for r in rows]}
    rates = [all_rates[i] for i in range(20)]

    scen = regional_multipliers()
    assert list(scen) == summary["regional_2026"]["scenarios"]
    ones = [1.0] * 20
    per_scen = {}
    for name, mult in scen.items():
        hits = 0
        for w in WORKLOADS:
            rows = [{"v": c[1], "n": c[2], "s": c[3], "c": c[4], "l": c[5]} for c in workloads[w]["configs"]]
            for b in BUDGETS:
                hits += material(rows, select(rows, rates, ones, b), select(rows, rates, mult, b))
        per_scen[name] = round(hits / (len(WORKLOADS) * len(BUDGETS)), 6)
        assert abs(per_scen[name] - summary["regional_2026"]["per_scenario_mean"][name]) < 1e-6, f"{name}: re-selection differs from the sealed run"

    dev_rows = read_dump(os.path.join(PKG, "results", "baseline", "B3-devD-N1e12", "configs.tsv"))
    dev_rates = rates_from(dev_rows)
    dev = []
    for b in BUDGETS:
        i = select(dev_rows, dev_rates, ones, b)
        r = dev_rows[i]
        dev.append({"budget": b, "provider": PROVIDERS[r["p"]], "vm": r["v"], "count": r["n"], "design": r["d"]})

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "providers": PROVIDERS, "vm_names": [n for names in VM_NAMES for n in names],
            "vm_provider": [p for p in range(3) for _ in VM_NAMES[p]], "rates_2021": rates,
            "hours_per_month": HOURS, "material_threshold": MATERIAL, "budgets": BUDGETS,
            "workloads": workloads, "regional": {"multipliers": scen, "per_scenario_mean": per_scen},
            "dev_d": dev,
            "source": {"run_id": summary["run_id"], "summary_sha256": sha256(os.path.join(RUN, "summary.json")),
                       "prices_sha256": sha256(os.path.join(PKG, "data", "prices-2026.csv"))}}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), f"({len(per_scen)} regional scenarios match the sealed run)")


if __name__ == "__main__":
    main()
