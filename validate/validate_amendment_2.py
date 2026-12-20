"""Second implementation for AMENDMENT-2: slack sweep, cap-forced versus feasible-regret split, equal-spend regret,
the global price multiplier control, leave-one-workload-out and exclusion summaries, the N check and slice D.

Usage: python validate/validate_amendment_2.py <run-id> <output-json>
Written from AMENDMENT-2.md, PROTOCOL.md and the raw run outputs. It reuses the dump parser, rate parser and price
model of validate/validate_extension.py (free of producer imports) and imports nothing from src/ or scripts/.
Selection here uses a running minimum of cost along the latency order, a different algorithm from the
first validator's per-budget scan: the fastest configuration under a cap is the first position whose running
minimum cost is at most the cap.
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v1  # noqa: E402

PKG = v1.PKG
COHORT = tuple(v1.COHORT)
SLACK_KEYS = ("0.0000", "0.0200", "0.0500", "0.1000", "0.1304")
SLACKS = (0.0, 0.02, 0.05, 0.10, 1.0 - 1.0 / 1.15)
THRESH = ("0.05", "0.10", "0.15")
SEALS = ("results/freeze.json", "results/freeze-amendment-1.json", "results/freeze-amendment-2.json")
RATE_KEYS = ("cap_exceeded", "cap_forced", "changed", "equal_spend_regret", "feasible_regret", "hard_overrun",
             "material", "no_feasible_new") + tuple(f"{a}_{t}" for a in ("material", "cap_forced", "feasible_regret") for t in THRESH)
COUNT_KEYS = ("cap_forced_count", "changed_cap_exceeded_count", "changed_count", "changed_within_cap_count",
              "equal_spend_regret_count", "feasible_regret_count", "material_count", "no_feasible_new_count", "pairs")
SEED_KEYS = ("cap_forced", "equal_spend_regret", "feasible_regret", "hard_overrun", "material", "no_feasible_new")
# The producer's resampling generator index per measure family is not stated, so intervals get a 1 pp tolerance.
CI_TOL = 0.01


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def prep(dump_bytes, stdout_bytes):
    names, rates = v1.parse_rates(stdout_bytes.decode())
    d = v1.parse_dump(dump_bytes, names)
    order = v1.order_of(d)
    rebuilt = d["storage"] + d["count"] * v1.HOURS * rates[d["vm"]]
    return {"d": d, "rates": rates, "order": order, "lat_o": d["latency"][order], "names": names,
            "rebuild_err": float(np.max(np.abs(rebuilt - d["cost"]) / d["cost"]))}


def first_under(cost_rows_ordered, caps):
    """Positions in latency order of the fastest configuration with cost <= cap; n where nothing fits.
    cost_rows_ordered: (k, n); caps: (c,) shared or (k, c) per row."""
    cm = np.minimum.accumulate(cost_rows_ordered, axis=1)
    c = caps[None, None, :] if caps.ndim == 1 else caps[:, None, :]
    return (cm[:, :, None] > c).sum(axis=1)


def base_positions(p, cap_vec):
    co = p["d"]["cost"][p["order"]][None, :]
    return first_under(co, cap_vec)[0]


def run_workload(p, mult, slacks=SLACKS, chunk=2500, want_gains=False):
    """Counts per slack over all (draw, budget) pairs for one workload and one multiplier matrix."""
    n = p["d"]["n"]
    lat = p["lat_o"]
    out = {}
    bases = {}
    for m in slacks:
        caps = (1.0 - m) * v1.BUDGETS
        bases[m] = (base_positions(p, caps), caps)
    acc = {m: {k: 0 for k in COUNT_KEYS + RATE_KEYS} for m in slacks}
    gains = {m: {"feasible": [], "equal": []} for m in slacks}
    for i in range(0, mult.shape[0], chunk):
        costs = v1.costs_at(p["d"], p["rates"], mult[i:i + chunk])[:, p["order"]]
        k = costs.shape[0]
        for m in slacks:
            bpos, caps = bases[m]
            bval = np.broadcast_to(bpos < n, (k, bpos.size))
            bp = np.where(bpos < n, bpos, 0)
            npos = first_under(costs, caps)
            nval = npos < n
            np_ = np.where(nval, npos, 0)
            valid = bval & nval
            lb, ln = lat[bp][None, :], lat[np_]
            changed = valid & (bp[None, :] != np_)
            rel = np.abs(ln - lb) / lb
            bcost = costs[:, bp]
            exceeded = bval & (bcost > caps[None, :])
            hard = bval & (bcost > v1.BUDGETS[None, :])
            es_pos = first_under(costs, bcost)
            es_gain = (lb - lat[np.minimum(es_pos, n - 1)]) / lb
            es_regret = bval & (es_gain > v1.MATERIAL)
            a = acc[m]
            a["pairs"] += changed.size
            a["changed_count"] += int(changed.sum())
            a["changed_cap_exceeded_count"] += int((changed & exceeded).sum())
            a["changed_within_cap_count"] += int((changed & ~exceeded).sum())
            a["cap_exceeded"] += int(exceeded.sum())
            a["hard_overrun"] += int(hard.sum())
            a["no_feasible_new"] += int((bval & ~nval).sum())
            a["equal_spend_regret"] += int(es_regret.sum())
            for t in THRESH:
                mat = changed & (rel > float(t))
                a[f"material_{t}"] += int(mat.sum())
                a[f"cap_forced_{t}"] += int((mat & exceeded).sum())
                a[f"feasible_regret_{t}"] += int((mat & ~exceeded).sum())
            if want_gains:
                fr = changed & (rel > v1.MATERIAL) & ~exceeded
                gains[m]["feasible"].append(((lb - ln) / lb)[fr])
                gains[m]["equal"].append(es_gain[es_regret])
    for m in slacks:
        a = acc[m]
        a["material"], a["cap_forced"], a["feasible_regret"] = a["material_0.05"], a["cap_forced_0.05"], a["feasible_regret_0.05"]
        a["changed"] = a["changed_count"]
        a["material_count"], a["cap_forced_count"], a["feasible_regret_count"] = a["material"], a["cap_forced"], a["feasible_regret"]
        a["equal_spend_regret_count"], a["no_feasible_new_count"] = a["equal_spend_regret"], a["no_feasible_new"]
        out[m] = {"counts": {k: a[k] for k in COUNT_KEYS}, "rates": {k: a[k] / a["pairs"] for k in RATE_KEYS}}
        if want_gains:
            fg = np.concatenate(gains[m]["feasible"]) if gains[m]["feasible"] else np.array([])
            eg = np.concatenate(gains[m]["equal"]) if gains[m]["equal"] else np.array([])
            out[m]["counts"]["feasible_regret_gain_median"] = float(np.median(fg)) if fg.size else None
            out[m]["counts"]["equal_spend_gain_median_when_regret"] = float(np.median(eg)) if eg.size else None
    return out


def stream(seed, w):
    return v1.uniform_mult(np.random.Generator(np.random.PCG64([seed, ord(w)])), v1.DRAWS, 0.15)


def global_stream(w):
    g = np.random.Generator(np.random.PCG64([3015, ord(w)])).uniform(0.85, 1.15, size=v1.DRAWS)
    return np.repeat(g[:, None], 20, axis=1)


def own_ci(vals, seed):
    rng = np.random.Generator(np.random.PCG64([20261219, seed]))
    v = np.asarray(vals)
    means = v[rng.integers(0, v.size, size=(10000, v.size))].mean(axis=1)
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def verdict(mean, lo, hi):
    if mean >= 0.10 and lo > 0.05:
        return "meets the frozen practical-sensitivity criterion"
    if mean <= 0.02 and hi < 0.05:
        return "meets the frozen stability criterion"
    return "inconclusive"


class Ck(v1.Checks):
    pass


def near(a, b, tol=1e-12):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def check_block(ck, label, block, per_wl, ci_seed):
    """per_wl: recomputed {workload: rate}. Checks per-workload values, mean, leave-one-out, interval and verdict."""
    ws = sorted(per_wl)
    vals = [per_wl[w] for w in ws]
    mean = float(np.mean(vals))
    ok = isinstance(block, dict) and sorted(block.get("per_workload", {})) == ws
    ck.add(f"{label}: workload membership", ok, ws)
    if not ok:
        return
    ck.add(f"{label}: per-workload rates exact", all(block["per_workload"][w] == per_wl[w] for w in ws))
    ck.add(f"{label}: mean", near(block["mean"], mean), f"{block['mean']} vs {mean}")
    ck.add(f"{label}: n_workloads", block.get("n_workloads") == len(ws))
    loo = {w: float(np.mean([per_wl[x] for x in ws if x != w])) for w in ws}
    lb = block.get("leave_one_workload_out", {})
    ck.add(f"{label}: leave-one-out means", sorted(lb.get("means", {})) == ws and all(near(lb["means"][w], loo[w]) for w in ws)
           and near(lb.get("min"), min(loo.values())) and near(lb.get("max"), max(loo.values())))
    lo, hi = block["workload_resampling_ci95"]
    mine = own_ci(vals, ci_seed)
    ck.add(f"{label}: interval within {CI_TOL} of a second resampling stream and contains the mean",
           abs(lo - mine[0]) <= CI_TOL and abs(hi - mine[1]) <= CI_TOL and lo <= mean <= hi, f"{[lo, hi]} vs {mine}")
    if "verdict" in block:
        ck.add(f"{label}: verdict follows the frozen rule", block["verdict"] == verdict(mean, lo, hi), block["verdict"])


def recompute(parsed):
    """Every stream and control recomputed from the dumps. Returns nested results keyed like the summary."""
    rec = {"slack": {m: {} for m in SLACKS}, "seed_means": {m: {s: {} for s in v1.SEEDS} for m in SLACKS}, "global": {}, "D": None}
    for w in COHORT:
        p = parsed[w]
        for s in v1.SEEDS:
            r = run_workload(p, stream(s, w))
            for m in SLACKS:
                rec["seed_means"][m][s][w] = r[m]["rates"]
                if s == 0:
                    rec["slack"][m][w] = r[m]
        rec["global"][w] = run_workload(p, global_stream(w), slacks=(0.0,))[0.0]
    rec["D"] = run_workload(parsed["D"], stream(0, "D"), want_gains=True)
    lat = {}
    for m in SLACKS:
        cells = []
        per = {}
        for w in COHORT:
            p = parsed[w]
            n = p["d"]["n"]
            b0 = base_positions(p, v1.BUDGETS)
            bm = base_positions(p, (1.0 - m) * v1.BUDGETS)
            both = (b0 < n) & (bm < n)
            inc = p["lat_o"][np.where(bm < n, bm, 0)] / p["lat_o"][np.where(b0 < n, b0, 0)] - 1.0
            cells.append(inc[both])
            per[w] = {"cells": int(both.sum()), "cells_with_increase_above_5pct": int((inc[both] > 0.05).sum()),
                      "cells_without_slack_choice": int((bm >= n).sum()), "mean_rel_latency_increase": float(inc[both].mean())}
        c = np.concatenate(cells)
        lat[m] = {"cells": int(c.size), "cells_with_increase_above_5pct": int((c > 0.05).sum()),
                  "median_rel_latency_increase": float(np.median(c)), "p90_rel_latency_increase": float(np.percentile(c, 90)),
                  "per_workload": per}
    rec["latency"] = lat
    return rec


def recompute_n(run_dir):
    out = {}
    for nd in sorted(os.listdir(os.path.join(run_dir, "continua"))):
        n_entries = nd.split("-", 1)[1]
        per = {}
        for w in COHORT:
            wd = os.path.join(run_dir, "continua", nd, f"workload-{w}")
            with open(os.path.join(wd, "configs.tsv"), "rb") as f:
                db = f.read()
            with open(os.path.join(wd, "stdout.txt"), "rb") as f:
                sb = f.read()
            p = prep(db, sb)
            valid = int((base_positions(p, v1.BUDGETS) < p["d"]["n"]).sum())
            r = run_workload(p, stream(0, w), slacks=(0.0,))[0.0]
            per[w] = {"configs": p["d"]["n"], "rebuild_err": p["rebuild_err"], "sha": sha(db), "valid": valid, "r": r}
        out[n_entries] = per
    return out


def validate(summary, files, parsed, rec, nrec, main1, amend1, seal_bytes):
    ck = Ck()
    # Seals: every sealed file hashes to its recorded value.
    for s in SEALS:
        fr = json.loads(seal_bytes[s])
        bad = [rel for rel, want in fr["files"].items() if sha(files.get(rel) if rel in files else read(rel)) != want]
        ck.add(f"seal {s} intact", not bad, bad)
    # Inputs: the sealed dumps, by hash against amend-1-main's record and this run's own record.
    a1h = {w: amend1["dump_sha256"][w]["this_run"] for w in amend1["dump_sha256"]}
    for w in COHORT + ("D",):
        h = sha(parsed[w]["bytes"])
        ck.add(f"input dump {w}: hash equals amend-1-main record and this run's record",
               h == a1h.get(w) and h == summary["input_dump_sha256"].get(w), h)
        ck.add(f"input dump {w}: cost rebuild error under 1e-6", parsed[w]["rebuild_err"] < 1e-6, parsed[w]["rebuild_err"])
        ck.add(f"input dump {w}: (provider, VM, count) unique", len(set(zip(parsed[w]["d"]["provider"], parsed[w]["d"]["vm"], parsed[w]["d"]["count"]))) == parsed[w]["d"]["n"])
    ck.add("run settings: draws, streams, spread, slacks, thresholds",
           summary["draws_per_seed"] == v1.DRAWS and summary["seeds"] == list(v1.SEEDS) and summary["spread"] == 0.15
           and all(near(a, b) for a, b in zip(summary["slacks"], SLACKS)) and summary["thresholds"] == [0.05, 0.1, 0.15])
    # Slack sweep.
    fam = 0
    for m, mk in zip(SLACKS, SLACK_KEYS):
        sw = summary["slack_sweep"].get(mk)
        if not ck.add(f"slack {mk}: block present", isinstance(sw, dict)):
            continue
        ck.add(f"slack {mk}: slack value", near(sw["slack"], m))
        for key in RATE_KEYS:
            fam += 1
            check_block(ck, f"slack {mk} {key}", sw["first_seed"].get(key), {w: rec["slack"][m][w]["rates"][key] for w in COHORT}, fam)
        gh = sw["first_seed"].get("without_G_and_H", {})
        for key in SEED_KEYS:
            fam += 1
            check_block(ck, f"slack {mk} {key} without G and H", gh.get(key),
                        {w: rec["slack"][m][w]["rates"][key] for w in COHORT if w not in ("G", "H")}, fam)
        tot = {k: sum(rec["slack"][m][w]["counts"][k] for w in COHORT) for k in COUNT_KEYS}
        ck.add(f"slack {mk}: pooled counts exact", sw["totals_first_seed"] == tot, {k: (sw["totals_first_seed"].get(k), tot[k]) for k in tot if sw["totals_first_seed"].get(k) != tot[k]})
        ck.add(f"slack {mk}: changed = changed over cap + changed within cap", tot["changed_count"] == tot["changed_cap_exceeded_count"] + tot["changed_within_cap_count"])
        ck.add(f"slack {mk}: material = cap-forced + feasible regret (counts)", tot["material_count"] == tot["cap_forced_count"] + tot["feasible_regret_count"])
        sm = {key: {str(s): float(np.mean([rec["seed_means"][m][s][w][key] for w in COHORT])) for s in v1.SEEDS} for key in SEED_KEYS}
        ck.add(f"slack {mk}: means for all 5 streams", all(sorted(sw["means_by_seed"][k]) == sorted(sm[k]) and all(near(sw["means_by_seed"][k][s], sm[k][s]) for s in sm[k]) for k in SEED_KEYS))
        spread = {k: (max(sm[k].values()) - min(sm[k].values())) * 100 for k in SEED_KEYS}
        ck.add(f"slack {mk}: stream spread in pp", all(near(sw["stream_spread_pp"][k], spread[k], 1e-9) for k in SEED_KEYS))
        # Latency cost of slack at the 2021 prices.
        lc, mine = summary["latency_cost_of_slack_2021_prices"].get(mk, {}), rec["latency"][m]
        ck.add(f"latency cost {mk}: cells, count above 5%, median, 90th percentile",
               lc.get("cells") == mine["cells"] and lc.get("cells_with_increase_above_5pct") == mine["cells_with_increase_above_5pct"]
               and near(lc.get("median_rel_latency_increase"), mine["median_rel_latency_increase"], 1e-12)
               and near(lc.get("p90_rel_latency_increase"), mine["p90_rel_latency_increase"], 1e-12),
               f"{lc.get('median_rel_latency_increase')} vs {mine['median_rel_latency_increase']}")
        ck.add(f"latency cost {mk}: per workload", all(
            lc["per_workload"][w]["cells"] == mine["per_workload"][w]["cells"]
            and lc["per_workload"][w]["cells_with_increase_above_5pct"] == mine["per_workload"][w]["cells_with_increase_above_5pct"]
            and lc["per_workload"][w]["cells_without_slack_choice"] == mine["per_workload"][w]["cells_without_slack_choice"]
            and near(lc["per_workload"][w]["mean_rel_latency_increase"], mine["per_workload"][w]["mean_rel_latency_increase"], 1e-12)
            for w in COHORT))
    # Identities with the sealed runs.
    sw0 = summary["slack_sweep"]["0.0000"]
    prim = main1["primary"]["by_seed"]
    ck.add("identity: slack 0 material equals the main-1 primary at all 5 streams",
           all(near(sw0["means_by_seed"]["material"][str(s)], prim[str(s)]["mean"]) for s in v1.SEEDS)
           and all(rec["slack"][0.0][w]["rates"]["material"] == prim["0"]["per_workload"][w] for w in COHORT)
           and summary["identity_slack_0_equals_main_1_primary"] is True)
    th = amend1["cohort_thresholds"]["by_seed"]["0"]
    ck.add("identity: slack 0 thresholds 10% and 15% equal amend-1-main",
           all(rec["slack"][0.0][w]["rates"][f"material_{t}"] == th[t]["per_workload"][w] for t in ("0.10", "0.15") for w in COHORT)
           and summary["identity_thresholds_equal_amendment_1"] is True)
    ps = summary["primary_split_check"]
    ck.add("identity: cap-forced + feasible regret = material at slack 0 (cohort mean)",
           near(ps["cap_forced_plus_feasible_regret"], sw0["first_seed"]["cap_forced"]["mean"] + sw0["first_seed"]["feasible_regret"]["mean"])
           and near(ps["material_mean"], sw0["first_seed"]["material"]["mean"]) and near(ps["material_mean"], ps["cap_forced_plus_feasible_regret"], 1e-12))
    # Global multiplier control.
    g = summary["global_multiplier_control"]
    ck.add("global control: stream 3015", g.get("stream") == 3015)
    for key in SEED_KEYS:
        fam += 1
        check_block(ck, f"global {key}", g["first_seed"].get(key), {w: rec["global"][w]["rates"][key] for w in COHORT}, fam)
        fam += 1
        check_block(ck, f"global {key} without G and H", g["without_G_and_H"].get(key),
                    {w: rec["global"][w]["rates"][key] for w in COHORT if w not in ("G", "H")}, fam)
        fam += 1
        check_block(ck, f"independent minus global {key}", g["independent_minus_global"].get(key),
                    {w: rec["slack"][0.0][w]["rates"][key] - rec["global"][w]["rates"][key] for w in COHORT}, fam)
    gt = {k: sum(rec["global"][w]["counts"][k] for w in COHORT) for k in COUNT_KEYS}
    ck.add("global control: pooled counts exact", g["totals"] == gt, {k: (g["totals"].get(k), gt[k]) for k in gt if g["totals"].get(k) != gt[k]})
    # Slice D, descriptive.
    for m, mk in zip(SLACKS, SLACK_KEYS):
        blk = summary["development_slice_D_descriptive"].get(mk, {})
        mine = rec["D"][m]
        ck.add(f"slice D {mk}: counts exact", all(blk.get("counts", {}).get(k) == mine["counts"][k] for k in COUNT_KEYS))
        ck.add(f"slice D {mk}: gain medians", near(blk["counts"].get("feasible_regret_gain_median"), mine["counts"]["feasible_regret_gain_median"])
               and near(blk["counts"].get("equal_spend_gain_median_when_regret"), mine["counts"]["equal_spend_gain_median_when_regret"]))
        ck.add(f"slice D {mk}: rates exact", sorted(blk.get("rates", {})) == sorted(RATE_KEYS) and all(blk["rates"][k] == mine["rates"][k] for k in RATE_KEYS))
    # N sensitivity.
    ns = summary["n_sensitivity"]
    ck.add("N check: the two tested N", sorted(ns) == sorted(nrec), sorted(nrec))
    for nk, per in nrec.items():
        blk = ns.get(nk, {})
        ck.add(f"N {nk}: dumps, sizes and cost rebuild", all(blk["runs"][w]["dump_sha256"] == per[w]["sha"] and blk["runs"][w]["configs"] == per[w]["configs"]
                                                             and per[w]["rebuild_err"] < 1e-6 and near(blk["runs"][w]["cost_rebuild_rel_err"], per[w]["rebuild_err"], 1e-15) for w in COHORT))
        total = sum(per[w]["valid"] for w in COHORT)
        ck.add(f"N {nk}: valid 2021 cells and floor", blk.get("valid_2021_cells_total") == total and all(blk["runs"][w]["valid_2021_cells"] == per[w]["valid"] for w in COHORT)
               and blk.get("floor_met") is (total >= 100), total)
        ck.add(f"N {nk}: per-workload counts", all(blk["counts"][w] == per[w]["r"]["counts"] or
                                                   all(blk["counts"][w].get(k) == per[w]["r"]["counts"][k] for k in COUNT_KEYS) for w in COHORT))
        for key in SEED_KEYS:
            fam += 1
            check_block(ck, f"N {nk} {key}", blk["rates"].get(key), {w: per[w]["r"]["rates"][key] for w in COHORT}, fam)
    return ck


def load_inputs(run_id):
    run_dir = os.path.join(PKG, "results", "extension", run_id)
    summary_bytes = read(f"results/extension/{run_id}/summary.json")
    parsed = {}
    for w in COHORT:
        base = f"results/extension/main-1/continua/workload-{w}"
        db, sb = read(f"{base}/configs.tsv"), read(f"{base}/stdout.txt")
        parsed[w] = {**prep(db, sb), "bytes": db, "stdout": sb}
    base = "results/extension/amend-1-main/continua/workload-D"
    db, sb = read(f"{base}/configs.tsv"), read(f"{base}/stdout.txt")
    parsed["D"] = {**prep(db, sb), "bytes": db, "stdout": sb}
    main1 = json.loads(read("results/extension/main-1/summary.json"))
    amend1 = json.loads(read("results/extension/amend-1-main/summary.json"))
    seal_bytes = {s: read(s) for s in SEALS}
    return run_dir, summary_bytes, parsed, main1, amend1, seal_bytes


def corruption_tests(summary, parsed, rec, nrec, main1, amend1, seal_bytes):
    tests = []

    def attempt(name, kind, s=None, p=None, r=None, files=None, sb=None, nr=None):
        ck = validate(s if s is not None else summary, files or {}, p if p is not None else parsed, r if r is not None else rec,
                      nr if nr is not None else nrec, main1, amend1, sb if sb is not None else seal_bytes)
        item = {"name": name, "kind": kind, "rejected": not ck.ok, "failed_checks": ck.failed()[:5]}
        if r is not None:
            # dump edits: say whether the recomputed rates also move, beyond the hash check
            item["recomputed_rates_differ"] = [c for c in ck.failed() if "per-workload rates exact" in c][:5]
        tests.append(item)

    def S():
        return copy.deepcopy(summary)

    def dump_variant(w, edit):
        rows = parsed[w]["bytes"].decode().splitlines()
        rows = edit(rows)
        db = ("\n".join(rows) + "\n").encode()
        p = dict(parsed)
        p[w] = {**prep(db, parsed[w]["stdout"]), "bytes": db, "stdout": parsed[w]["stdout"]}
        r = copy.deepcopy(rec)
        one = run_workload(p[w], stream(0, w), slacks=(0.0,))[0.0]
        r["slack"][0.0][w] = one
        return p, r

    def latency_edit(rows):
        # the configuration chosen at the 2021 prices for the $50K budget, made 30% slower
        i = int(base_positions(parsed["B"], v1.BUDGETS)[9])
        j = int(parsed["B"]["order"][i])
        f = rows[j].split("\t")
        f[5] = repr(float(f[5]) * 1.3)
        return rows[:j] + ["\t".join(f)] + rows[j + 1:]

    def label_edit(rows):
        f = rows[0].split("\t")
        f[7] = "LSH" if f[7] != "LSH" else "B-Tree"
        return [("\t".join(f))] + rows[1:]

    # reorder
    p, r = dump_variant("A", lambda rows: rows[::-1])
    attempt("reorder: rows of the workload A dump reversed", "reorder", p=p, r=r)
    s = S()
    pw = s["slack_sweep"]["0.0000"]["first_seed"]["feasible_regret"]["per_workload"]
    pw["A"], pw["B"] = pw["B"], pw["A"]
    attempt("reorder: feasible-regret rates of workloads A and B swapped", "reorder", s=s)
    s = S()
    mb = s["slack_sweep"]["0.0000"]["means_by_seed"]["material"]
    mb["0"], mb["4"] = mb["4"], mb["0"]
    attempt("reorder: stream 0 and stream 4 material means swapped", "reorder", s=s)
    # score change
    p, r = dump_variant("B", latency_edit)
    attempt("score change: latency of the workload B $50K choice raised by 30% in the dump", "score change", p=p, r=r)
    s = S()
    s["slack_sweep"]["0.0000"]["first_seed"]["cap_forced"]["mean"] += 0.001
    attempt("score change: cap-forced cohort mean raised by 0.1 pp", "score change", s=s)
    s = S()
    s["slack_sweep"]["0.0000"]["first_seed"]["equal_spend_regret"]["workload_resampling_ci95"][0] += 0.02
    attempt("score change: equal-spend regret lower bound raised by 2 pp", "score change", s=s)
    s = S()
    s["slack_sweep"]["0.1304"]["first_seed"]["hard_overrun"]["per_workload"]["C"] = 0.01
    attempt("score change: hard overrun at m 13.04% set to 1% for workload C", "score change", s=s)
    s = S()
    s["global_multiplier_control"]["first_seed"]["material"]["mean"] *= 0.5
    attempt("score change: global-control material rate halved", "score change", s=s)
    s = S()
    s["latency_cost_of_slack_2021_prices"]["0.1000"]["median_rel_latency_increase"] = 0.05
    attempt("score change: latency cost of slack at m 10% set to 5%", "score change", s=s)
    s = S()
    s["slack_sweep"]["0.0000"]["totals_first_seed"]["feasible_regret_count"] += 1
    attempt("score change: one feasible-regret pair added to the pooled count (split no longer sums)", "score change", s=s)
    # membership change
    s = S()
    del s["slack_sweep"]["0.0000"]["first_seed"]["material"]["per_workload"]["E"]
    attempt("membership change: workload E dropped from the material rate", "membership change", s=s)
    s = S()
    gh = s["slack_sweep"]["0.0000"]["first_seed"]["without_G_and_H"]["material"]
    gh["per_workload"]["G"] = summary["slack_sweep"]["0.0000"]["first_seed"]["material"]["per_workload"]["G"]
    attempt("membership change: G put back into the without-G-and-H rate", "membership change", s=s)
    p, r = dump_variant("C", lambda rows: rows[:-1])
    attempt("membership change: last configuration of the workload C dump removed", "membership change", p=p, r=r)
    s = S()
    nk = sorted(s["n_sensitivity"])[0]
    s["n_sensitivity"][nk]["runs"]["J"]["valid_2021_cells"] -= 1
    attempt("membership change: one valid 2021 cell removed from the N check", "membership change", s=s)
    nr = copy.deepcopy(nrec)
    nr[nk]["A"]["sha"] = "0" * 64
    attempt("membership change: an N-check dump replaced", "membership change", nr=nr)
    # label flip
    s = S()
    s["slack_sweep"]["0.0000"]["first_seed"]["equal_spend_regret"]["verdict"] = "meets the frozen stability criterion"
    attempt("label flip: equal-spend regret verdict set to stability", "label flip", s=s)
    s = S()
    fs = s["slack_sweep"]["0.0000"]["first_seed"]
    fs["cap_forced"], fs["feasible_regret"] = fs["feasible_regret"], fs["cap_forced"]
    attempt("label flip: cap-forced and feasible-regret blocks exchanged", "label flip", s=s)
    p, r = dump_variant("F", label_edit)
    attempt("label flip: design class of one configuration in the workload F dump flipped", "label flip", p=p, r=r)
    s = S()
    s["identity_slack_0_equals_main_1_primary"] = False
    attempt("label flip: identity flag with main-1 set to false", "label flip", s=s)
    sb = dict(seal_bytes)
    fr = json.loads(sb[SEALS[2]])
    fr["files"]["AMENDMENT-2.md"] = "f" * 64
    sb[SEALS[2]] = json.dumps(fr).encode()
    attempt("seal: AMENDMENT-2.md hash altered in the amendment-2 seal", "label flip", sb=sb)
    return tests


def main(argv):
    run_id, out = argv[1], argv[2]
    run_dir, summary_bytes, parsed, main1, amend1, seal_bytes = load_inputs(run_id)
    summary = json.loads(summary_bytes)
    rec = recompute(parsed)
    nrec = recompute_n(run_dir)
    ck = validate(summary, {}, parsed, rec, nrec, main1, amend1, seal_bytes)
    tests = corruption_tests(summary, parsed, rec, nrec, main1, amend1, seal_bytes)
    s0 = rec["slack"][0.0]
    head = {k: float(np.mean([s0[w]["rates"][k] for w in COHORT])) for k in ("material", "cap_forced", "feasible_regret", "equal_spend_regret", "no_feasible_new")}
    record = {
        "label": "second implementation",
        "amendment": "AMENDMENT-2.md",
        "run": f"results/extension/{run_id}",
        "summary_sha256": sha(summary_bytes),
        "method": "own selector (running minimum of cost along the latency order), reused dump and rate parser of validate/validate_extension.py, no producer import",
        "checks": ck.items,
        "checks_passed": sum(i["ok"] for i in ck.items),
        "checks_total": len(ck.items),
        "corruption_tests": tests,
        "recomputed_slack_0_cohort_stream_0": head,
        "recomputed_pooled_counts_slack_0": {k: sum(s0[w]["counts"][k] for w in COHORT) for k in COUNT_KEYS},
        "interval_tolerance": f"workload-resampling intervals compared within {CI_TOL} of a second resampling stream (PCG64([20261219, k])); the producer's k per measure family is not stated",
        "passed": ck.ok and all(t["rejected"] for t in tests),
    }
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "checks": f"{record['checks_passed']} of {record['checks_total']}",
                      "failed": ck.failed()[:20], "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": head}, indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
