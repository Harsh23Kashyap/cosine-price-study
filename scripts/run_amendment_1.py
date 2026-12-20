"""Amendment 1 run: development slice D with the sealed measures, and the material-change rate at 10% and 15% latency thresholds.

Usage: private/.venv/bin/python scripts/run_amendment_1.py <run-id> [--draws 10000] [--seeds 0,1,2,3,4]
Checks both seals (results/freeze.json and results/freeze-amendment-1.json) before starting and never writes into an existing run directory.
The price draws use the same generator streams as the sealed runner, so the 5% column must equal the sealed run main-1 exactly.
"""
import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import cosine_run  # noqa: E402
import reprice as rp  # noqa: E402
import run_extension as ext  # noqa: E402
from prt import integrity  # noqa: E402

AMENDMENT_SEAL = os.path.join("results", "freeze-amendment-1.json")
SEALED_RUN = os.path.join(PKG, "results", "extension", "main-1")
DEV = {"D": {"lookup": 25, "insert": 25, "rmw": 25, "blind_update": 25}}
THRESHOLDS = (0.05, 0.10, 0.15)
OUTCOME_KEYS = ("valid", "changed", "provider_switch", "class_switch", "overrun")
BOOT = 10000


def seal_problems(pkg=PKG):
    problems = []
    for rel in (os.path.join("results", "freeze.json"), AMENDMENT_SEAL):
        if not os.path.exists(os.path.join(pkg, rel)):
            problems.append(f"no seal ({rel})")
        else:
            problems += [f"{rel}: {p}" for p in integrity.check_seal(pkg, rel)]
    return problems


def outcomes(c, multipliers):
    """Per (draw, budget) outcome arrays, with the relative latency difference kept so any threshold can be applied."""
    base = c.select(c.costs(rp.BASE_RATES))
    shape = (len(multipliers), len(rp.BUDGETS))
    out = {k: np.zeros(shape, dtype=bool) for k in OUTCOME_KEYS}
    out["rel"] = np.zeros(shape)
    out["overrun_frac"] = np.zeros(shape)
    out["rerun_gain"] = np.zeros(shape)
    for d, m in enumerate(multipliers):
        costs = c.costs(rp.BASE_RATES * m)
        r = rp.compare(c, base, c.select(costs), costs)
        for k in OUTCOME_KEYS:
            out[k][d] = r[k]
        out["rel"][d] = r["rel_latency_diff"]
        out["overrun_frac"][d] = r["overrun_frac"]
        out["rerun_gain"][d] = r["rerun_gain"]
    return base, out


def material(o, threshold):
    return o["changed"] & (o["rel"] > threshold)


def tkey(t):
    return f"{t:.2f}"


def budget_bootstrap(flags, rng, resamples=BOOT):
    """Descriptive interval for one workload: resample the 20 budget columns with replacement."""
    per_budget = flags.mean(axis=0)
    idx = rng.integers(0, len(per_budget), size=(resamples, len(per_budget)))
    means = per_budget[idx].mean(axis=1)
    return {"mean": float(flags.mean()), "ci95_budget_resampling": [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))],
            "per_budget": per_budget.round(6).tolist()}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ondemand_subset(c, table):
    od = rp.BASE_RATES.copy()
    ref = {**table["aws-us-east-1"], **table["azure-eastus"]}
    for i, key in enumerate(rp.VM_KEYS):
        if key in ref:
            od[i] = ref[key]
    gcp = np.array([p == "GCP" for p, _ in rp.VM_KEYS])
    excl = gcp[c.vm]
    sub = rp.Continuum(c.provider[~excl], c.vm[~excl], c.count[~excl], c.storage_cost[~excl], c.cost[~excl], c.latency[~excl],
                       [d for d, e in zip(c.design, excl) if not e])
    base = sub.select(sub.costs(rp.BASE_RATES))
    costs = sub.costs(od)
    r = rp.compare(sub, base, sub.select(costs), costs)
    return r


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

    conts, dump_hashes = {}, {}
    for w, mix in {**DEV, **ext.COHORT}.items():
        r = cosine_run.run(f"workload-{w}", dict(mix, N=ext.N_ENTRIES), os.path.join(out_dir, "continua"))
        if r["returncode"] != 0:
            integrity.append_progress(progress, {"workload": w, "status": "binary failed", **r})
            return 4
        c = rp.load_dump(r["dump"])
        err = rp.check_dump_costs(c)
        integrity.append_progress(progress, {"workload": w, "status": "dumped", "configs": c.n, "seconds": r["seconds"], "cost_rebuild_rel_err": err})
        if err > 1e-6:
            return 5
        conts[w] = c
        sealed_dump = os.path.join(SEALED_RUN, "continua", f"workload-{w}", "configs.tsv")
        dump_hashes[w] = {"this_run": sha256(r["dump"]), "main_1": sha256(sealed_dump) if os.path.exists(sealed_dump) else None}
    cohort = {w: conts[w] for w in ext.COHORT}
    with open(os.path.join(SEALED_RUN, "summary.json")) as f:
        sealed = json.load(f)

    result = {"run_id": a.run_id, "draws_per_seed": a.draws, "seeds": seeds, "budgets": rp.BUDGETS.tolist(), "thresholds": list(THRESHOLDS),
              "price_spread_primary": 0.15, "dump_sha256": dump_hashes,
              "cohort_dumps_equal_main_1": all(dump_hashes[w]["this_run"] == dump_hashes[w]["main_1"] for w in ext.COHORT)}

    # Part B: latency thresholds on the evaluation cohort.
    boot = np.random.Generator(np.random.PCG64(20261215))
    by_seed = {}
    pooled_rel = []
    for seed in seeds:
        per_t = {tkey(t): {} for t in THRESHOLDS}
        for w, c in cohort.items():
            rng = np.random.Generator(np.random.PCG64([seed, ord(w)]))
            _, o = outcomes(c, rp.uniform_multipliers(rng, a.draws, 0.15))
            for t in THRESHOLDS:
                per_t[tkey(t)][w] = float(material(o, t).mean())
            if seed == seeds[0]:
                pooled_rel.append(o["rel"][o["changed"]])
        by_seed[seed] = {k: ext.summarize(v, boot) for k, v in per_t.items()}
        integrity.append_progress(progress, {"part": "thresholds", "seed": seed, "means": {k: v["mean"] for k, v in by_seed[seed].items()}})
    first = by_seed[seeds[0]]
    spread = {k: 100 * (max(by_seed[s][k]["mean"] for s in seeds) - min(by_seed[s][k]["mean"] for s in seeds)) for k in first}
    identity = all(by_seed[s][tkey(0.05)]["per_workload"] == sealed["primary"]["by_seed"][str(s)]["per_workload"] for s in seeds if str(s) in sealed["primary"]["by_seed"])
    rel = np.concatenate(pooled_rel)
    result["cohort_thresholds"] = {
        "by_seed": by_seed, "seed_spread_pp": spread,
        "verdict_first_seed": {k: ext.verdict(v["mean"], *v["ci95"]) for k, v in first.items()},
        "five_percent_equals_main_1_primary": identity,
        "changed_pairs_first_seed": {"n": int(rel.size), "share_rel_latency_above": {tkey(t): float((rel > t).mean()) for t in THRESHOLDS},
                                     "quantiles": {q: float(np.percentile(rel, float(q))) for q in ("25", "50", "75", "90")}},
    }

    dose = {tkey(t): {} for t in THRESHOLDS}
    for spread_s in ext.SPREADS:
        per_t = {tkey(t): {} for t in THRESHOLDS}
        for w, c in cohort.items():
            rng = np.random.Generator(np.random.PCG64([1000 + int(spread_s * 100), ord(w)]))
            _, o = outcomes(c, rp.uniform_multipliers(rng, a.draws, spread_s))
            for t in THRESHOLDS:
                per_t[tkey(t)][w] = float(material(o, t).mean())
        for t in THRESHOLDS:
            dose[tkey(t)][str(spread_s)] = ext.summarize(per_t[tkey(t)], boot)
    result["cohort_dose_response_independent"] = dose
    result["cohort_dose_five_percent_equals_main_1"] = all(
        dose[tkey(0.05)][str(s)]["per_workload"] == sealed["dose_response_independent"][str(s)]["per_workload"] for s in ext.SPREADS)
    integrity.append_progress(progress, {"part": "thresholds dose-response done"})

    scen, table = ext.regional_scenarios()
    mult = np.array(list(scen.values()))
    per_t = {tkey(t): {} for t in THRESHOLDS}
    od_t = {tkey(t): {} for t in THRESHOLDS}
    for w, c in cohort.items():
        _, o = outcomes(c, mult)
        r = ondemand_subset(c, table)
        for t in THRESHOLDS:
            per_t[tkey(t)][w] = float(material(o, t).mean())
            od_t[tkey(t)][w] = float((r["changed"] & (r["rel_latency_diff"] > t)).mean())
    result["cohort_regional_2026"] = {k: ext.summarize(v, boot) for k, v in per_t.items()}
    result["cohort_ondemand_2026_basis"] = {k: ext.summarize(v, boot) for k, v in od_t.items()}
    integrity.append_progress(progress, {"part": "thresholds regional and on-demand done"})

    # Part A: development slice D, reported apart from the cohort.
    d = conts["D"]
    dboot = np.random.Generator(np.random.PCG64(20261216))
    base_d = d.select(d.costs(rp.BASE_RATES))
    dev = {"workload": "D", "mix": DEV["D"], "valid_2021_cells": int((base_d >= 0).sum()),
           "choice_2021": [{"budget": float(b), "provider": rp.PROVIDERS[int(d.provider[i])], "vm": rp.VM_KEYS[int(d.vm[i])][1], "count": int(d.count[i]),
                            "design": d.design[i], "latency_h": float(d.latency[i])} if i >= 0 else None for b, i in zip(rp.BUDGETS, base_d)],
           "by_seed": {}}
    for seed in seeds:
        rng = np.random.Generator(np.random.PCG64([seed, ord("D")]))
        _, o = outcomes(d, rp.uniform_multipliers(rng, a.draws, 0.15))
        entry = {f"material_{tkey(t)}": budget_bootstrap(material(o, t), dboot) for t in THRESHOLDS}
        for k in ("changed", "provider_switch", "class_switch", "overrun"):
            entry[k] = budget_bootstrap(o[k], dboot)
        per_draw = material(o, 0.05).mean(axis=1)
        entry["material_0.05_per_draw_percentiles"] = {q: float(np.percentile(per_draw, float(q))) for q in ("2.5", "50", "97.5")}
        if seed == seeds[0]:
            ov = o["overrun_frac"][o["overrun"]]
            g = o["rerun_gain"][o["changed"] & ~o["overrun"]]
            dev["overrun_size_when_over"] = {"n": int(ov.size), "median": float(np.median(ov)) if ov.size else None, "max": float(ov.max()) if ov.size else None}
            dev["rerun_gain_when_changed_and_feasible"] = {"n": int(g.size), "median": float(np.median(g)) if g.size else None,
                                                           "p95": float(np.percentile(g, 95)) if g.size else None}
        dev["by_seed"][seed] = entry
    dev["seed_spread_pp"] = {f"material_{tkey(t)}": 100 * (max(dev["by_seed"][s][f"material_{tkey(t)}"]["mean"] for s in seeds)
                                                           - min(dev["by_seed"][s][f"material_{tkey(t)}"]["mean"] for s in seeds)) for t in THRESHOLDS}
    for name, stream, gen in (("dose_response_independent", 1000, rp.uniform_multipliers), ("dose_response_provider_level", 2000, ext.provider_level_multipliers)):
        dev[name] = {}
        for spread_s in ext.SPREADS:
            rng = np.random.Generator(np.random.PCG64([stream + int(spread_s * 100), ord("D")]))
            _, o = outcomes(d, gen(rng, a.draws, spread_s))
            dev[name][str(spread_s)] = {tkey(t): budget_bootstrap(material(o, t), dboot) for t in THRESHOLDS}
    _, o = outcomes(d, mult)
    dev["regional_2026"] = {tkey(t): budget_bootstrap(material(o, t), dboot) for t in THRESHOLDS}
    dev["regional_2026_per_scenario_material_0.05"] = dict(zip(scen, material(o, 0.05).mean(axis=1).round(6).tolist()))
    r = ondemand_subset(d, table)
    dev["ondemand_2026_basis"] = {tkey(t): float((r["changed"] & (r["rel_latency_diff"] > t)).mean()) for t in THRESHOLDS}
    dev["interval_note"] = "one workload: the interval resamples its 20 budgets, which are not independent units, so it is descriptive"
    result["development_slice_D"] = dev
    integrity.append_progress(progress, {"part": "development slice D done"})

    result["seconds"] = round(time.time() - started, 1)
    rp.write_json_new(os.path.join(out_dir, "summary.json"), result)
    integrity.append_progress(progress, {"stage": "done", "seconds": result["seconds"]})
    print(json.dumps({"cohort_first_seed": {k: [v["mean"], v["ci95"]] for k, v in first.items()},
                      "verdicts": result["cohort_thresholds"]["verdict_first_seed"], "identity_main_1": identity,
                      "D_first_seed": {k: v["mean"] for k, v in dev["by_seed"][seeds[0]].items() if isinstance(v, dict) and "mean" in v}}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
