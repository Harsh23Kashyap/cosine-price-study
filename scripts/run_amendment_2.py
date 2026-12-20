"""Amendment 2 run: slack-margin selector sweep, cap-forced versus feasible-regret split, equal-spend regret,
a single global price multiplier control, leave-one-workload-out and exclusion summaries, and an N sensitivity check.

Usage: private/.venv/bin/python -B scripts/run_amendment_2.py <run-id> [--draws 10000] [--seeds 0,1,2,3,4] [--resume]
Checks all three seals before starting. Re-prices the sealed dumps of main-1 (cohort) and amend-1-main (slice D);
only the N sensitivity check calls the binary. Each finished part is written once to parts/<name>.json, so a
stopped run continues with --resume and never recomputes or overwrites a finished part.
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
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import cosine_run  # noqa: E402
import reprice as rp  # noqa: E402
from prt import integrity  # noqa: E402

SEALS = (os.path.join("results", "freeze.json"), os.path.join("results", "freeze-amendment-1.json"),
         os.path.join("results", "freeze-amendment-2.json"))
COHORT = ("A", "B", "C", "E", "F", "G", "H", "I", "J")
MIXES = {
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
DUMPS = {**{w: os.path.join("results", "extension", "main-1", "continua", f"workload-{w}", "configs.tsv") for w in COHORT},
         "D": os.path.join("results", "extension", "amend-1-main", "continua", "workload-D", "configs.tsv")}
SLACKS = (0.0, 0.02, 0.05, 0.10, 1.0 - 1.0 / 1.15)
THRESHOLDS = (0.05, 0.10, 0.15)
SPREAD = 0.15
N_VALUES = (5 * 10 ** 11, 2 * 10 ** 12)
BOOT = 10000
BOOT_SEED = 20261218
GLOBAL_STREAM = 3015


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def seal_problems():
    out = []
    for rel in SEALS:
        if not os.path.exists(os.path.join(PKG, rel)):
            out.append(f"no seal ({rel})")
        else:
            out += [f"{rel}: {p}" for p in integrity.check_seal(PKG, rel)]
    return out


def skey(m):
    return f"{m:.4f}"


def outcomes(c, multipliers, slack=0.0):
    """Per (draw, budget) indicators for the slack-m selector: the 2021 and the re-run choice both use cost <= (1 - m) x budget."""
    caps = rp.BUDGETS * (1.0 - slack)
    cost0 = c.costs(rp.BASE_RATES)
    base = c.select(cost0, caps)
    shape = (len(multipliers), len(rp.BUDGETS))
    o = {k: np.zeros(shape, dtype=bool) for k in ("valid", "no_feasible_new", "changed", "cap_exceeded", "hard_overrun", "equal_spend_regret")}
    o["rel"] = np.zeros(shape)
    o["equal_spend_gain"] = np.zeros(shape)
    b = np.where(base >= 0, base, 0)
    lat0 = c.latency[b]
    for d, m in enumerate(multipliers):
        cost1 = c.costs(rp.BASE_RATES * m)
        new = c.select(cost1, caps)
        has_base = base >= 0
        valid = has_base & (new >= 0)
        n = np.where(valid, new, 0)
        lat1 = c.latency[n]
        o["valid"][d] = valid
        o["no_feasible_new"][d] = has_base & (new < 0)
        o["changed"][d] = valid & (n != b)
        o["rel"][d] = np.where(valid, np.abs(lat1 - lat0) / lat0, 0.0)
        o["cap_exceeded"][d] = has_base & (cost1[b] > caps)
        o["hard_overrun"][d] = has_base & (cost1[b] > rp.BUDGETS)
        es = c.select(cost1, np.where(has_base, cost1[b], -1.0))
        gain = np.where(has_base & (es >= 0), 1.0 - c.latency[np.where(es >= 0, es, 0)] / lat0, 0.0)
        o["equal_spend_gain"][d] = gain
        o["equal_spend_regret"][d] = has_base & (gain > rp.MATERIAL)
    return base, o


def split(o, threshold=rp.MATERIAL):
    material = o["changed"] & (o["rel"] > threshold)
    return {"material": material, "cap_forced": material & o["cap_exceeded"], "feasible_regret": material & ~o["cap_exceeded"]}


def boot_mean(values, rng):
    x = np.asarray(values, dtype=float)
    idx = rng.integers(0, len(x), size=(BOOT, len(x)))
    means = x[idx].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def verdict(mean, lo, hi):
    if mean >= 0.10 and lo > 0.05:
        return "meets the frozen practical-sensitivity criterion"
    if mean <= 0.02 and hi < 0.05:
        return "meets the frozen stability criterion"
    return "inconclusive"


def summarize(per_workload, rng, with_verdict=True):
    ws = sorted(per_workload)
    vals = [per_workload[w] for w in ws]
    lo, hi = boot_mean(vals, rng)
    out = {"mean": float(np.mean(vals)), "workload_resampling_ci95": [lo, hi], "per_workload": per_workload, "n_workloads": len(ws)}
    if with_verdict:
        out["verdict"] = verdict(out["mean"], lo, hi)
    loo = {w: float(np.mean([per_workload[v] for v in ws if v != w])) for w in ws}
    out["leave_one_workload_out"] = {"means": loo, "min": min(loo.values()), "max": max(loo.values())}
    return out


def independent(seed, w, draws):
    return rp.uniform_multipliers(np.random.Generator(np.random.PCG64([seed, ord(w)])), draws, SPREAD)


def global_multiplier(w, draws):
    rng = np.random.Generator(np.random.PCG64([GLOBAL_STREAM, ord(w)]))
    g = rng.uniform(1.0 - SPREAD, 1.0 + SPREAD, size=(draws, 1))
    return np.repeat(g, len(rp.VM_KEYS), axis=1)


class Parts:
    def __init__(self, out_dir, progress):
        self.dir = os.path.join(out_dir, "parts")
        os.makedirs(self.dir, exist_ok=True)
        self.progress = progress

    def get(self, name, fn):
        path = os.path.join(self.dir, f"{name}.json")
        if os.path.exists(path):
            with open(path) as f:
                integrity.append_progress(self.progress, {"part": name, "status": "reused from an earlier attempt"})
                return json.load(f)
        t = time.time()
        value = fn()
        rp.write_json_new(path, value)
        integrity.append_progress(self.progress, {"part": name, "status": "done", "seconds": round(time.time() - t, 1)})
        return value


def rates_by_workload(conts, make_mult, slack, keys):
    per = {k: {} for k in keys}
    extra = {}
    for w, c in conts.items():
        _, o = outcomes(c, make_mult(w), slack)
        s = split(o)
        flags = {**s, "hard_overrun": o["hard_overrun"], "no_feasible_new": o["no_feasible_new"], "equal_spend_regret": o["equal_spend_regret"],
                 "changed": o["changed"], "cap_exceeded": o["cap_exceeded"]}
        for t in THRESHOLDS:
            flags[f"material_{t:.2f}"] = split(o, t)["material"]
            flags[f"feasible_regret_{t:.2f}"] = split(o, t)["feasible_regret"]
            flags[f"cap_forced_{t:.2f}"] = split(o, t)["cap_forced"]
        for k in keys:
            per[k][w] = float(flags[k].mean())
        g = o["equal_spend_gain"][o["equal_spend_regret"]]
        extra[w] = {"pairs": int(o["valid"].size), "no_feasible_new_count": int(o["no_feasible_new"].sum()),
                    "material_count": int(s["material"].sum()), "cap_forced_count": int(s["cap_forced"].sum()),
                    "feasible_regret_count": int(s["feasible_regret"].sum()), "changed_count": int(o["changed"].sum()),
                    "changed_cap_exceeded_count": int((o["changed"] & o["cap_exceeded"]).sum()),
                    "changed_within_cap_count": int((o["changed"] & ~o["cap_exceeded"]).sum()),
                    "equal_spend_regret_count": int(o["equal_spend_regret"].sum()),
                    "equal_spend_gain_median_when_regret": float(np.median(g)) if g.size else None,
                    "feasible_regret_gain_median": float(np.median(o["rel"][s["feasible_regret"]])) if s["feasible_regret"].any() else None}
    return per, extra


KEYS = ("material", "cap_forced", "feasible_regret", "hard_overrun", "no_feasible_new", "equal_spend_regret", "changed", "cap_exceeded",
        "material_0.05", "material_0.10", "material_0.15", "feasible_regret_0.05", "feasible_regret_0.10", "feasible_regret_0.15",
        "cap_forced_0.05", "cap_forced_0.10", "cap_forced_0.15")
HEADLINE = ("material", "cap_forced", "feasible_regret", "hard_overrun", "no_feasible_new", "equal_spend_regret")


def summarize_all(per, seed_offset):
    rng = np.random.Generator(np.random.PCG64([BOOT_SEED, seed_offset]))
    out = {k: summarize(per[k], rng) for k in per}
    rng7 = np.random.Generator(np.random.PCG64([BOOT_SEED, seed_offset, 7]))
    out["without_G_and_H"] = {k: summarize({w: v for w, v in per[k].items() if w not in ("G", "H")}, rng7) for k in per}
    return out


def latency_cost_of_slack(conts):
    """At 2021 prices: latency of the slack-m choice relative to the m = 0 choice, over cells where both exist."""
    out = {}
    for m in SLACKS:
        per_w, ratios = {}, []
        for w, c in conts.items():
            cost0 = c.costs(rp.BASE_RATES)
            b0 = c.select(cost0, rp.BUDGETS)
            bm = c.select(cost0, rp.BUDGETS * (1 - m))
            ok = (b0 >= 0) & (bm >= 0)
            r = c.latency[bm[ok]] / c.latency[b0[ok]] - 1.0
            per_w[w] = {"cells": int(ok.sum()), "cells_without_slack_choice": int(((b0 >= 0) & (bm < 0)).sum()),
                        "mean_rel_latency_increase": float(r.mean()) if r.size else None, "cells_with_increase_above_5pct": int((r > 0.05).sum())}
            ratios.append(r)
        allr = np.concatenate(ratios)
        out[skey(m)] = {"per_workload": per_w, "median_rel_latency_increase": float(np.median(allr)), "p90_rel_latency_increase": float(np.percentile(allr, 90)),
                        "cells": int(allr.size), "cells_with_increase_above_5pct": int((allr > 0.05).sum())}
    return out


def n_sensitivity(out_dir, draws, progress):
    res = {}
    for n_entries in N_VALUES:
        conts, runs = {}, {}
        for w in COHORT:
            root = os.path.join(out_dir, "continua", f"N-{n_entries}")
            run_dir = os.path.join(root, f"workload-{w}")
            if os.path.exists(run_dir) and not os.path.exists(os.path.join(run_dir, "stdout.txt")):
                k = 1
                while os.path.exists(f"{run_dir}.partial-{k}"):
                    k += 1
                os.replace(run_dir, f"{run_dir}.partial-{k}")
            if not os.path.exists(run_dir):
                r = cosine_run.run(f"workload-{w}", dict(MIXES[w], N=n_entries), root)
                integrity.append_progress(progress, {"N": n_entries, "workload": w, "returncode": r["returncode"], "seconds": r["seconds"]})
                if r["returncode"] != 0:
                    raise SystemExit(4)
            c = rp.load_dump(os.path.join(run_dir, "configs.tsv"))
            err = rp.check_dump_costs(c)
            if err > 1e-6:
                raise SystemExit(5)
            conts[w] = c
            runs[w] = {"configs": c.n, "cost_rebuild_rel_err": err, "dump_sha256": sha256(os.path.join(run_dir, "configs.tsv")),
                       "valid_2021_cells": int((c.select(c.costs(rp.BASE_RATES)) >= 0).sum())}
        per, extra = rates_by_workload(conts, lambda w: independent(0, w, draws), 0.0, HEADLINE)
        valid_total = sum(v["valid_2021_cells"] for v in runs.values())
        summ = summarize_all(per, n_entries % 1000003)
        res[str(n_entries)] = {"runs": runs, "valid_2021_cells_total": valid_total, "floor_met": valid_total >= 100,
                               "rates": {k: summ[k] for k in HEADLINE}, "counts": extra}
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_id")
    ap.add_argument("--draws", type=int, default=10000)
    ap.add_argument("--seeds", default="0,1,2,3,4")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--out-root", default=os.path.join(PKG, "results", "extension"))
    a = ap.parse_args(argv)
    problems = seal_problems()
    if problems:
        print("seal check failed:", problems)
        return 3
    out_dir = os.path.join(a.out_root, a.run_id)
    os.makedirs(out_dir, exist_ok=a.resume)
    progress = os.path.join(out_dir, "progress.jsonl")
    seeds = [int(s) for s in a.seeds.split(",")]
    started = time.time()
    integrity.append_progress(progress, {"stage": "start", "resume": a.resume, "draws": a.draws, "seeds": seeds,
                                         "seal_amendment_2": sha256(os.path.join(PKG, SEALS[2]))})
    with open(os.path.join(PKG, "results", "extension", "amend-1-main", "summary.json")) as f:
        a1 = json.load(f)
    with open(os.path.join(PKG, "results", "extension", "main-1", "summary.json")) as f:
        m1 = json.load(f)
    dump_hash = {w: sha256(os.path.join(PKG, p)) for w, p in DUMPS.items()}
    expected = {w: a1["dump_sha256"][w]["this_run"] for w in DUMPS}
    if dump_hash != expected:
        print("input dumps differ from the sealed runs")
        return 6
    conts = {w: rp.load_dump(os.path.join(PKG, DUMPS[w])) for w in COHORT}
    dev = rp.load_dump(os.path.join(PKG, DUMPS["D"]))
    parts = Parts(out_dir, progress)

    result = {"run_id": a.run_id, "draws_per_seed": a.draws, "seeds": seeds, "spread": SPREAD, "slacks": list(SLACKS),
              "thresholds": list(THRESHOLDS), "input_dump_sha256": dump_hash, "interval": "workload-resampling interval: percentile 95% of 10,000 resamples of the workloads"}

    sweep = {}
    for m in SLACKS:
        for seed in seeds:
            name = f"slack-{skey(m)}-seed-{seed}"

            def job(m=m, seed=seed):
                per, extra = rates_by_workload(conts, lambda w: independent(seed, w, a.draws), m, KEYS)
                return {"per_workload": per, "counts": extra}
            sweep[(m, seed)] = parts.get(name, job)
    slack_out = {}
    for i, m in enumerate(SLACKS):
        first = sweep[(m, seeds[0])]
        summ = summarize_all(first["per_workload"], i)
        by_seed = {k: [float(np.mean(list(sweep[(m, s)]["per_workload"][k].values()))) for s in seeds] for k in HEADLINE}
        spread = {k: 100 * (max(v) - min(v)) for k, v in by_seed.items()}
        totals = {k: sum(v[k] for v in first["counts"].values()) for k in next(iter(first["counts"].values())) if k.endswith("_count") or k == "pairs"}
        slack_out[skey(m)] = {"slack": m, "first_seed": summ, "stream_spread_pp": spread, "totals_first_seed": totals,
                              "means_by_seed": {k: dict(zip(map(str, seeds), v)) for k, v in by_seed.items()}}
    result["slack_sweep"] = slack_out
    m0 = sweep[(0.0, seeds[0])]["per_workload"]["material"]
    result["identity_slack_0_equals_main_1_primary"] = all(
        sweep[(0.0, s)]["per_workload"]["material"] == m1["primary"]["by_seed"][str(s)]["per_workload"] for s in seeds if str(s) in m1["primary"]["by_seed"])
    result["identity_thresholds_equal_amendment_1"] = all(
        sweep[(0.0, s)]["per_workload"][f"material_{t:.2f}"] == a1["cohort_thresholds"]["by_seed"][str(s)][f"{t:.2f}"]["per_workload"]
        for s in seeds for t in THRESHOLDS if str(s) in a1["cohort_thresholds"]["by_seed"])
    result["primary_split_check"] = {"material_mean": float(np.mean(list(m0.values()))),
                                     "cap_forced_plus_feasible_regret": float(np.mean([sweep[(0.0, seeds[0])]["per_workload"]["cap_forced"][w]
                                                                                       + sweep[(0.0, seeds[0])]["per_workload"]["feasible_regret"][w] for w in COHORT]))}

    def global_job():
        per, extra = rates_by_workload(conts, lambda w: global_multiplier(w, a.draws), 0.0, KEYS)
        return {"per_workload": per, "counts": extra}
    g = parts.get("global-multiplier", global_job)
    gsum = summarize_all(g["per_workload"], 101)
    ind = sweep[(0.0, seeds[0])]["per_workload"]
    drng = np.random.Generator(np.random.PCG64([BOOT_SEED, 202]))
    diff = {k: summarize({w: ind[k][w] - g["per_workload"][k][w] for w in COHORT}, drng, with_verdict=False) for k in HEADLINE}
    result["global_multiplier_control"] = {"stream": GLOBAL_STREAM, "first_seed": {k: gsum[k] for k in HEADLINE}, "without_G_and_H": {k: gsum["without_G_and_H"][k] for k in HEADLINE},
                                           "totals": {k: sum(v[k] for v in g["counts"].values()) for k in next(iter(g["counts"].values())) if k.endswith("_count") or k == "pairs"},
                                           "independent_minus_global": diff,
                                           "note": "same dumps, same selector; one multiplier drawn per draw for all 20 VM types, storage unchanged"}

    result["latency_cost_of_slack_2021_prices"] = parts.get("latency-cost-of-slack", lambda: latency_cost_of_slack(conts))

    def dev_job():
        out = {}
        for m in SLACKS:
            per, extra = rates_by_workload({"D": dev}, lambda w: independent(0, w, a.draws), m, KEYS)
            out[skey(m)] = {"rates": {k: v["D"] for k, v in per.items()}, "counts": extra["D"]}
        return out
    result["development_slice_D_descriptive"] = parts.get("slice-D", dev_job)

    result["n_sensitivity"] = parts.get("n-sensitivity", lambda: n_sensitivity(out_dir, a.draws, progress))
    result["seconds_this_attempt"] = round(time.time() - started, 1)
    path = os.path.join(out_dir, "summary.json")
    rp.write_json_new(path, result)
    integrity.append_progress(progress, {"stage": "done", "seconds": result["seconds_this_attempt"]})
    s0 = slack_out[skey(0.0)]["first_seed"]
    print(json.dumps({"slack_0": {k: [s0[k]["mean"], s0[k]["workload_resampling_ci95"], s0[k]["verdict"]] for k in HEADLINE},
                      "identity_main_1": result["identity_slack_0_equals_main_1_primary"],
                      "identity_amendment_1": result["identity_thresholds_equal_amendment_1"]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
