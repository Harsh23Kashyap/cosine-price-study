"""Sealed extension run: price-perturbation stability of Cosine's choice on the evaluation cohort.

Usage: environment/.venv/bin/python scripts/run_extension.py <run-id> [--draws 10000] [--seeds 0,1,2,3,4]
Refuses to start if the seal in results/freeze.json no longer matches, and never writes into an existing run directory.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import cosine_run  # noqa: E402
import reprice as rp  # noqa: E402
from prt import integrity  # noqa: E402

N_ENTRIES = 10 ** 12  # fixed by the development-slice rule in BASELINE_FIDELITY.md
COHORT = {
    "A": {"lookup": 10, "rmw": 20, "blind_update": 70},
    "B": {"lookup": 70, "insert": 25, "blind_update": 5},
    "C": {"insert": 70, "blind_update": 30},
    "E": {"lookup": 10, "insert": 25, "rmw": 5, "blind_update": 30, "range": 10, "empty_range": 20},
    "F": {"lookup": 10, "rmw": 70, "blind_update": 20},
    "G": {"blind_update": 30, "range": 70},
    "H": {"blind_update": 30, "range": 20, "empty_range": 50},
    "I": {"lookup": 25, "insert": 25, "rmw": 25, "blind_update": 25, "skew": 1},
    "J": {"lookup": 10, "insert": 25, "rmw": 5, "blind_update": 30, "range": 10, "empty_range": 20, "skew": 1},
}
SPREADS = (0.02, 0.05, 0.10, 0.15)
BOOT = 10000


def seal_problems(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal (results/freeze.json)"]
    return integrity.check_seal(pkg)


def rates(flags):
    return float(np.mean(flags))


def summarize(per_workload, rng):
    vals = [per_workload[w] for w in sorted(per_workload)]
    lo, hi = rp.cluster_bootstrap(vals, rng, BOOT)
    return {"mean": float(np.mean(vals)), "ci95": [lo, hi], "per_workload": per_workload}


def provider_level_multipliers(rng, draws, spread):
    sizes = [len(n) for n in rp.VM_NAMES]
    m = rng.uniform(1 - spread, 1 + spread, size=(draws, len(sizes)))
    return np.repeat(m, sizes, axis=1)


def regional_scenarios():
    table = rp.load_price_table(os.path.join(PKG, "data", "prices-2026.csv"))
    aws = sorted(k for k in table if k.startswith("aws-"))
    azure = sorted(k for k in table if k.startswith("azure-"))
    ref = {**table["aws-us-east-1"], **table["azure-eastus"]}
    out = {}
    for a in aws:
        for z in azure:
            out[f"{a}+{z}"] = rp.relative_multipliers({**table[a], **table[z]}, ref)
    return out, table


def verdict(mean, lo, hi):
    if mean <= 0.02 and hi < 0.05:
        return "supports the report sentence"
    if mean >= 0.10 and lo > 0.05:
        return "contradicts the report sentence"
    return "inconclusive"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--seeds", default="0,1,2,3,4")
    a = ap.parse_args(argv)
    problems = seal_problems()
    if problems:
        print("seal check failed:", problems)
        return 3
    out_dir = os.path.join(PKG, "results", "extension", a.run_id)
    os.makedirs(out_dir, exist_ok=False)
    progress = os.path.join(out_dir, "progress.jsonl")
    seeds = [int(s) for s in a.seeds.split(",")]
    started = time.time()

    conts = {}
    for w, mix in COHORT.items():
        r = cosine_run.run(f"workload-{w}", dict(mix, N=N_ENTRIES), os.path.join(out_dir, "continua"))
        if r["returncode"] != 0:
            integrity.append_progress(progress, {"workload": w, "status": "binary failed", **r})
            return 4
        c = rp.load_dump(r["dump"])
        err = rp.check_dump_costs(c)
        integrity.append_progress(progress, {"workload": w, "status": "dumped", "configs": c.n, "seconds": r["seconds"], "cost_rebuild_rel_err": err})
        if err > 1e-6:
            return 5
        conts[w] = c

    valid = {w: int((c.select(c.costs(rp.BASE_RATES)) >= 0).sum()) for w, c in conts.items()}
    result = {"valid_2021_cells": valid, "valid_2021_cells_total": sum(valid.values()), "run_id": a.run_id, "draws_per_seed": a.draws, "seeds": seeds, "budgets": rp.BUDGETS.tolist(), "material_threshold": rp.MATERIAL}
    boot_rng = np.random.Generator(np.random.PCG64(20261209))

    primary_by_seed = {}
    secondary = {k: {} for k in ("changed", "provider_switch", "class_switch", "overrun")}
    overrun_sizes, gains = [], []
    for seed in seeds:
        per_w, sec_w = {}, {k: {} for k in secondary}
        for w, c in conts.items():
            rng = np.random.Generator(np.random.PCG64([seed, ord(w)]))
            _, o = rp.monte_carlo(c, rp.uniform_multipliers(rng, a.draws, 0.15))
            per_w[w] = rates(o["material"])
            for k in secondary:
                sec_w[k][w] = rates(o[k])
            if seed == seeds[0]:
                overrun_sizes.append(o["overrun_frac"][o["overrun"]])
                gains.append(o["rerun_gain"][o["changed"] & ~o["overrun"]])
        primary_by_seed[seed] = summarize(per_w, boot_rng)
        for k in secondary:
            secondary[k][seed] = summarize(sec_w[k], boot_rng)
        integrity.append_progress(progress, {"seed": seed, "primary_mean": primary_by_seed[seed]["mean"]})
    s0 = primary_by_seed[seeds[0]]
    result["primary"] = {"by_seed": primary_by_seed, "seed_spread_pp": 100 * (max(v["mean"] for v in primary_by_seed.values()) - min(v["mean"] for v in primary_by_seed.values())),
                         "verdict_first_seed": verdict(s0["mean"], *s0["ci95"])}
    result["secondary"] = secondary
    ov = np.concatenate(overrun_sizes) if overrun_sizes else np.array([])
    g = np.concatenate(gains) if gains else np.array([])
    result["overrun_size_when_over"] = {"n": int(ov.size), "median": float(np.median(ov)) if ov.size else None, "max": float(ov.max()) if ov.size else None}
    result["rerun_gain_when_changed_and_feasible"] = {"n": int(g.size), "median": float(np.median(g)) if g.size else None, "p95": float(np.percentile(g, 95)) if g.size else None}

    dose = {}
    for spread in SPREADS:
        per_w = {w: rates(rp.monte_carlo(c, rp.uniform_multipliers(np.random.Generator(np.random.PCG64([1000 + int(spread * 100), ord(w)])), a.draws, spread))[1]["material"]) for w, c in conts.items()}
        dose[str(spread)] = summarize(per_w, boot_rng)
    result["dose_response_independent"] = dose
    prov = {}
    for spread in SPREADS:
        per_w = {w: rates(rp.monte_carlo(c, provider_level_multipliers(np.random.Generator(np.random.PCG64([2000 + int(spread * 100), ord(w)])), a.draws, spread))[1]["material"]) for w, c in conts.items()}
        prov[str(spread)] = summarize(per_w, boot_rng)
    result["dose_response_provider_level"] = prov
    integrity.append_progress(progress, {"stage": "dose-response done"})

    scen, table = regional_scenarios()
    mult = np.array(list(scen.values()))
    per_w = {}
    per_scen = np.zeros((len(scen), len(conts)))
    for j, (w, c) in enumerate(conts.items()):
        _, o = rp.monte_carlo(c, mult)
        per_w[w] = rates(o["material"])
        per_scen[:, j] = o["material"].mean(axis=1)
    result["regional_2026"] = {"scenarios": list(scen), "pooled": summarize(per_w, boot_rng),
                               "per_scenario_mean": dict(zip(scen, per_scen.mean(axis=1).round(6).tolist())),
                               "note": "AWS and Azure regional on-demand prices relative to us-east-1 and eastus; GCP held at the code rates (no public GCP source without a key)"}

    od = rp.BASE_RATES.copy()
    ref = {**table["aws-us-east-1"], **table["azure-eastus"]}
    for i, key in enumerate(rp.VM_KEYS):
        if key in ref:
            od[i] = ref[key]
    gcp = np.array([p == "GCP" for p, _ in rp.VM_KEYS])
    per_w = {}
    for w, c in conts.items():
        excl = gcp[c.vm]
        sub = rp.Continuum(c.provider[~excl], c.vm[~excl], c.count[~excl], c.storage_cost[~excl], c.cost[~excl], c.latency[~excl], [d for d, e in zip(c.design, excl) if not e])
        base = sub.select(sub.costs(rp.BASE_RATES))
        costs = sub.costs(od)
        r = rp.compare(sub, base, sub.select(costs), costs)
        per_w[w] = rates(r["material"])
    result["ondemand_2026_basis_aws_azure"] = summarize(per_w, boot_rng)

    result["seconds"] = round(time.time() - started, 1)
    rp.write_json_new(os.path.join(out_dir, "summary.json"), result)
    integrity.append_progress(progress, {"stage": "done", "seconds": result["seconds"]})
    print(json.dumps({"primary_first_seed": s0, "verdict": result["primary"]["verdict_first_seed"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
