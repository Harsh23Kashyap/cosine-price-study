"""Second implementation for AMENDMENT-1: development slice D and the 10% and 15% latency thresholds.

Usage: python validate/validate_amendment_1.py <run-id> <output-json>
Written from AMENDMENT-1.md, PROTOCOL.md and the raw run outputs. It reuses the parsing and selection code of
validate/validate_extension.py (itself free of producer imports) and imports no project module from src/ or scripts/.
"""
import copy
import gzip
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v1  # noqa: E402

PKG = v1.PKG
THRESHOLDS = ("0.05", "0.10", "0.15")
SPREADS = {"0.02": 2, "0.05": 5, "0.1": 10, "0.15": 15}
DEV_MIX = dict(lookup=25, insert=25, rmw=25, blind_update=25)
ALL = {**v1.COHORT, "D": DEV_MIX}
SEALS = ("results/freeze.json", "results/freeze-amendment-1.json")
# BASELINE_FIDELITY.md: the two readable Figure 5(D) labels matched before the seal.
D_LABELS = {20000.0: ("AWS", "r5d.2xlarge", 30, "B-Tree"), 45000.0: ("AZURE", "E64 v3", 24, "LSH")}


def outcome(d, rates, base, order, mult, chunk=2500):
    """changed, relative latency difference and the secondary indicators per (draw, budget)."""
    parts = []
    for i in range(0, mult.shape[0], chunk):
        costs = v1.costs_at(d, rates, mult[i:i + chunk])
        new = v1.select(d, costs, order)
        b = np.broadcast_to(base, new.shape)
        valid = (b >= 0) & (new >= 0)
        bs, ns = np.where(b >= 0, b, 0), np.where(new >= 0, new, 0)
        lb, ln = d["latency"][bs], d["latency"][ns]
        changed = valid & (bs != ns)
        base_cost = np.take_along_axis(costs, bs, axis=1)
        overrun = valid & (base_cost > v1.BUDGETS[None, :])
        parts.append({"changed": changed, "rel": np.abs(ln - lb) / lb,
                      "provider_switch": changed & (d["provider"][bs] != d["provider"][ns]),
                      "class_switch": changed & (d["design"][bs] != d["design"][ns]),
                      "overrun": overrun, "overrun_frac": base_cost / v1.BUDGETS[None, :] - 1.0, "gain": 1.0 - ln / lb})
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def mat(o, t):
    return o["changed"] & (o["rel"] > float(t))


def boot_budgets(flags, seed=4242, n=10000):
    pb = flags.mean(axis=0)
    rng = np.random.Generator(np.random.PCG64(seed))
    means = pb[rng.integers(0, pb.size, size=(n, pb.size))].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def scenarios(table, names):
    out = {}
    for a in sorted(k for k in table if k.startswith("aws-")):
        for z in sorted(k for k in table if k.startswith("azure-")):
            m = np.ones(len(names))
            for i, key in enumerate(names):
                if key[0] == "AWS":
                    m[i] = table[a][key] / table["aws-us-east-1"][key]
                elif key[0] == "AZURE":
                    m[i] = table[z][key] / table["azure-eastus"][key]
            out[f"{a}+{z}"] = m
    return out


def ondemand(p, table):
    names = p["names"]
    od = p["rates"].copy()
    for i, key in enumerate(names):
        if key[0] == "AWS":
            od[i] = table["aws-us-east-1"][key]
        elif key[0] == "AZURE":
            od[i] = table["azure-eastus"][key]
    keep = p["d"]["provider"] != 1
    sub = {k: (x[keep] if isinstance(x, np.ndarray) else x) for k, x in p["d"].items()}
    order = v1.order_of(sub)
    one = np.ones((1, len(names)))
    base = v1.select(sub, v1.costs_at(sub, p["rates"], one), order)[0]
    return outcome(sub, od, base, order, one)


CACHE = {}


def recompute_workload(w, p, table, raw):
    key = (w, v1.sha256_bytes(raw))
    if key in CACHE:
        return CACHE[key]
    args = (p["d"], p["rates"], p["base"], p["order"])
    r = {"seed": {}, "dose": {}, "prov": {}}
    for seed in v1.SEEDS:
        o = outcome(*args, v1.uniform_mult(np.random.Generator(np.random.PCG64([seed, ord(w)])), v1.DRAWS, 0.15))
        r["seed"][seed] = {**{f"m{t}": mat(o, t) for t in THRESHOLDS}, **{k: o[k] for k in ("changed", "provider_switch", "class_switch", "overrun")}}
        if seed == 0:
            r["rel_changed"] = o["rel"][o["changed"]]
            r["overrun_sizes"] = o["overrun_frac"][o["overrun"]]
            r["gains"] = o["gain"][o["changed"] & ~o["overrun"]]
    for sp, h in SPREADS.items():
        o = outcome(*args, v1.uniform_mult(np.random.Generator(np.random.PCG64([1000 + h, ord(w)])), v1.DRAWS, float(sp)))
        r["dose"][sp] = {t: mat(o, t) for t in THRESHOLDS}
        if w == "D":
            o = outcome(*args, v1.provider_mult(np.random.Generator(np.random.PCG64([2000 + h, ord(w)])), v1.DRAWS, float(sp)))
            r["prov"][sp] = {t: mat(o, t) for t in THRESHOLDS}
    o = outcome(*args, np.array(list(scenarios(table, p["names"]).values())))
    r["regional"] = {t: mat(o, t) for t in THRESHOLDS}
    o = ondemand(p, table)
    r["ondemand"] = {t: float(mat(o, t).mean()) for t in THRESHOLDS}
    CACHE[key] = r
    return r


def check_workloads(ck, run, binary, main1):
    ws = sorted(run["workloads"])
    ck.add("membership: cohort plus development slice D", ws == sorted(ALL), f"{ws}")
    parsed = {}
    for w in ws:
        item = run["workloads"][w]
        names, rates = v1.parse_rates(item["stdout.txt"].decode())
        wj = json.loads(item["workload.json"])
        rec = json.loads(gzip.decompress(item["receipt.json.gz"]))
        ck.add(f"{w}: binary hash in workload.json and receipt", wj.get("binary_sha256") == binary and list(rec.get("input_sha256", {}).values()) == [binary], "")
        ck.add(f"{w}: receipt return code 0 and stdout kept", rec.get("returncode") == 0 and rec.get("stdout") == item["stdout.txt"].decode(), "")
        spec = {**{k: 0 for k in v1.MIX_KEYS}, "skew": 0, **ALL.get(w, {})}
        wl = wj.get("workload", {})
        ck.add(f"{w}: workload settings", all(wl.get(k) == spec[k] for k in spec) and wl.get("N") == 10 ** 12 and wl.get("queries") == 10 ** 10,
               f"mix {[wl.get(k) for k in v1.MIX_KEYS]}")
        d = v1.parse_dump(item["configs.tsv"], names)
        ok = d["n"] == 600 and set(d["nonzero"]) == {1} and np.unique(d["latency"]).size == d["n"]
        ck.add(f"{w}: 600 homogeneous rows, no latency ties", ok, f"rows {d['n']}")
        err = float(np.max(np.abs(d["storage"] + d["count"] * v1.HOURS * rates[d["vm"]] - d["cost"]) / d["cost"])) if d["n"] else 1.0
        ck.add(f"{w}: cost rebuild (rel err <= 1e-6)", err <= 1e-6, f"{err:.3g}")
        order = v1.order_of(d)
        base = v1.select(d, d["cost"][None, :], order)[0]
        printed = {round(x["budget"]): x for x in v1.parse_printed_choices(item["stdout.txt"].decode())}
        bad = []
        for j, b in enumerate(v1.BUDGETS):
            x, i = printed.get(round(b)), base[j]
            if x is None or i < 0 or (x["provider"], x["vm"], x["count"], x["design"]) != (names[d["vm"][i]][0], names[d["vm"][i]][1], int(d["count"][i]), d["design"][i]) \
                    or abs(x["latency_h"] - d["latency"][i] / 3600) > 5e-7 + 1e-6 * x["latency_h"]:
                bad.append(float(b))
        ck.add(f"{w}: 2021 re-selection equals the C code's printed choice at 20 budgets", not bad, f"mismatches {bad[:3]}")
        if w in v1.COHORT:
            ck.add(f"{w}: dump byte-identical to the sealed run main-1", main1.get(w) == v1.sha256_bytes(item["configs.tsv"]), "")
        parsed[w] = {"d": d, "rates": rates, "names": names, "order": order, "base": base}
    return parsed


def near(a, b, tol=1e-12):
    return a is not None and b is not None and abs(a - b) <= tol


def check_summary(ck, s, parsed, run, table, main1_summary):
    ck.add("settings: thresholds 0.05, 0.10, 0.15; 10,000 draws; seeds 0 to 4; s = 0.15", s.get("thresholds") == [0.05, 0.10, 0.15]
           and s.get("draws_per_seed") == v1.DRAWS and s.get("seeds") == list(v1.SEEDS) and s.get("price_spread_primary") == 0.15, "")
    rc = {w: recompute_workload(w, p, table, run["workloads"][w]["configs.tsv"]) for w, p in parsed.items()}
    coh = sorted(v1.COHORT)
    ct = s["cohort_thresholds"]
    for seed in v1.SEEDS:
        for t in THRESHOLDS:
            blk = ct["by_seed"][str(seed)][t]
            pw = blk["per_workload"]
            ours = {w: float(rc[w]["seed"][seed][f"m{t}"].mean()) for w in coh if w in rc}
            ck.add(f"cohort seed {seed} threshold {t}: per-workload rates recomputed exactly", sorted(pw) == coh and all(near(pw[w], ours.get(w)) for w in coh),
                   f"max diff {max(abs(pw.get(w, 9) - ours.get(w, 0)) for w in coh):.3g}")
            ck.add(f"cohort seed {seed} threshold {t}: mean is the 9-workload average", near(blk["mean"], float(np.mean([pw[w] for w in sorted(pw)]))), "")
            if seed == 0:
                lo, hi = v1.cluster_boot([ours[w] for w in coh], seed=909)
                ck.add(f"cohort threshold {t}: cluster bootstrap recomputed (abs tol 0.01)", abs(lo - blk["ci95"][0]) <= 0.01 and abs(hi - blk["ci95"][1]) <= 0.01,
                       f"ours {lo:.4f} to {hi:.4f}; reported {blk['ci95']}")
                ck.add(f"cohort threshold {t}: verdict follows the sealed rule", ct["verdict_first_seed"][t] == v1.protocol_verdict(blk["mean"], *blk["ci95"]),
                       ct["verdict_first_seed"][t])
                ck.add(f"cohort threshold {t}: our verdict agrees", v1.protocol_verdict(float(np.mean(list(ours.values()))), lo, hi) == ct["verdict_first_seed"][t], "")
        sealed_pw = main1_summary["primary"]["by_seed"][str(seed)]["per_workload"]
        ck.add(f"cohort seed {seed}: 5% column equals the sealed main-1 primary", ct["by_seed"][str(seed)]["0.05"]["per_workload"] == sealed_pw, "")
    means = {t: [ct["by_seed"][str(sd)][t]["mean"] for sd in v1.SEEDS] for t in THRESHOLDS}
    ck.add("cohort seed spread recomputed and at most 1 percentage point", all(near(ct["seed_spread_pp"][t], 100 * (max(m) - min(m)), 1e-9) and 100 * (max(m) - min(m)) <= 1 for t, m in means.items()), "")
    rel = np.concatenate([rc[w]["rel_changed"] for w in coh])
    cp = ct["changed_pairs_first_seed"]
    ck.add("changed pairs at seed 0: count and share above each threshold", cp["n"] == rel.size and all(near(cp["share_rel_latency_above"][t], float((rel > float(t)).mean())) for t in THRESHOLDS), f"n {rel.size}")
    ck.add("changed pairs at seed 0: quartiles", all(near(cp["quantiles"][q], float(np.percentile(rel, float(q))), 1e-12) for q in ("25", "50", "75", "90")), "")
    for t in THRESHOLDS:
        for sp in SPREADS:
            pw = s["cohort_dose_response_independent"][t][sp]["per_workload"]
            ck.add(f"cohort dose s = {sp}, threshold {t}: recomputed exactly", sorted(pw) == coh and all(near(pw[w], float(rc[w]["dose"][sp][t].mean())) for w in coh), "")
        for name, key in (("cohort_regional_2026", "regional"), ("cohort_ondemand_2026_basis", "ondemand")):
            pw = s[name][t]["per_workload"]
            ours = {w: (float(rc[w][key][t].mean()) if key == "regional" else rc[w][key][t]) for w in coh}
            ck.add(f"{name} threshold {t}: recomputed exactly", sorted(pw) == coh and all(near(pw[w], ours[w]) for w in coh), "")
        ck.add(f"cohort threshold {t}: no workload rate rises as the threshold widens (follows from the definition)",
               t == "0.05" or all(ct["by_seed"]["0"][t]["per_workload"][w] <= ct["by_seed"]["0"][THRESHOLDS[THRESHOLDS.index(t) - 1]]["per_workload"][w] for w in coh), "")
    ck.add("cohort dose 5% column equals main-1", all(s["cohort_dose_response_independent"]["0.05"][sp]["per_workload"] == main1_summary["dose_response_independent"][sp]["per_workload"] for sp in SPREADS), "")

    dev = s["development_slice_D"]
    if "D" not in rc:
        ck.add("development slice D present", False, "")
        return
    r, p = rc["D"], parsed["D"]
    ck.add("D: kept apart (no D key in any cohort block)", all("D" not in ct["by_seed"][str(sd)][t]["per_workload"] for sd in v1.SEEDS for t in THRESHOLDS), "")
    ck.add("D: 20 of 20 valid 2021 cells", dev["valid_2021_cells"] == int((p["base"] >= 0).sum()) == 20, "")
    ch = dev["choice_2021"]
    ok = len(ch) == 20 and all(c is not None and (c["provider"], c["vm"], c["count"], c["design"]) == (p["names"][p["d"]["vm"][i]][0], p["names"][p["d"]["vm"][i]][1], int(p["d"]["count"][i]), p["d"]["design"][i])
                               for c, i in zip(ch, p["base"]))
    ck.add("D: reported 2021 choices equal our selection", ok, "")
    lab = {c["budget"]: (c["provider"], c["vm"], c["count"], c["design"]) for c in ch if c}
    ck.add("D: Figure 5(D) labels at $20K and $45K as matched before the seal", all(lab.get(b) == v for b, v in D_LABELS.items()), str({b: lab.get(b) for b in D_LABELS}))
    for seed in v1.SEEDS:
        e = dev["by_seed"][str(seed)]
        for k, arr in [(f"material_{t}", r["seed"][seed][f"m{t}"]) for t in THRESHOLDS] + [(k, r["seed"][seed][k]) for k in ("changed", "provider_switch", "class_switch", "overrun")]:
            okk = near(e[k]["mean"], float(arr.mean())) and np.allclose(e[k]["per_budget"], arr.mean(axis=0), atol=1e-6)
            if seed == 0:
                lo, hi = boot_budgets(arr)
                okk = okk and abs(lo - e[k]["ci95_budget_resampling"][0]) <= 0.02 and abs(hi - e[k]["ci95_budget_resampling"][1]) <= 0.02
            ck.add(f"D seed {seed} {k}: recomputed", okk, f"reported {e[k]['mean']:.6f}, ours {float(arr.mean()):.6f}")
    sizes, gains = r["overrun_sizes"], r["gains"]
    ck.add("D: overrun size when over (n, median, max)", dev["overrun_size_when_over"]["n"] == sizes.size and near(dev["overrun_size_when_over"]["median"], float(np.median(sizes)), 1e-12)
           and near(dev["overrun_size_when_over"]["max"], float(sizes.max()), 1e-12), f"n {sizes.size}")
    ck.add("D: latency gain when changed and feasible (n, median, p95)", dev["rerun_gain_when_changed_and_feasible"]["n"] == gains.size
           and near(dev["rerun_gain_when_changed_and_feasible"]["median"], float(np.median(gains)), 1e-12)
           and near(dev["rerun_gain_when_changed_and_feasible"]["p95"], float(np.percentile(gains, 95)), 1e-12), f"n {gains.size}")
    for name, key in (("dose_response_independent", "dose"), ("dose_response_provider_level", "prov")):
        ck.add(f"D: {name} at every spread and threshold", all(near(dev[name][sp][t]["mean"], float(r[key][sp][t].mean())) for sp in SPREADS for t in THRESHOLDS), "")
    ck.add("D: regional 2026 at every threshold", all(near(dev["regional_2026"][t]["mean"], float(r["regional"][t].mean())) for t in THRESHOLDS), "")
    ck.add("D: 2026 on-demand basis at every threshold", all(near(dev["ondemand_2026_basis"][t], r["ondemand"][t]) for t in THRESHOLDS), "")
    ck.add("D: seed spread recomputed", all(near(dev["seed_spread_pp"][f"material_{t}"], 100 * (max(float(r["seed"][sd][f"m{t}"].mean()) for sd in v1.SEEDS) - min(float(r["seed"][sd][f"m{t}"].mean()) for sd in v1.SEEDS)), 1e-9) for t in THRESHOLDS), "")


def validate(run, seals, sealed_bytes, table, main1):
    ck = v1.Checks()
    for name, freeze in seals.items():
        for rel, want in sorted(freeze["files"].items()):
            got = v1.sha256_bytes(sealed_bytes[rel]) if rel in sealed_bytes else None
            ck.add(f"{name}: hash {rel}", got == want, "")
    binary = seals[SEALS[1]]["files"].get("private/upstream/cosine_dump/build/a.out")
    ck.add("both seals name the same binary", binary == seals[SEALS[0]]["files"].get("private/upstream/cosine_dump/build/a.out"), binary)
    parsed = check_workloads(ck, run, binary, main1["dumps"])
    try:
        check_summary(ck, run["summary"], parsed, run, table, main1["summary"])
    except (KeyError, TypeError, ValueError, IndexError) as e:
        ck.add("summary structure readable", False, f"{type(e).__name__}: {e}")
    return ck


def corruption_tests(run, seals, sealed_bytes, table, main1):
    tests = []

    def attempt(name, mutate):
        r, sb, m = copy.deepcopy(run), dict(sealed_bytes), copy.deepcopy(main1)
        mutate(r, sb, m)
        ck = validate(r, seals, sb, table, m)
        tests.append({"name": name, "rejected": not ck.ok, "failed_checks": ck.failed()[:4]})

    def summ(r):
        return r["summary"]

    def dump_edit(r, w, fn):
        rows = r["workloads"][w]["configs.tsv"].decode().splitlines()
        fn(rows)
        r["workloads"][w]["configs.tsv"] = ("\n".join(rows) + "\n").encode()

    def latency_up(rows):
        for i, row in enumerate(rows):
            a = row.split("\t")
            if a[0] == "0" and a[1].split(",")[2] == "30" and len(a[1].split(",")) == 6:
                a[5] = repr(float(a[5]) * 1.10)
                rows[i] = "\t".join(a)

    def cost_up(rows):
        a = rows[10].split("\t")
        a[4] = repr(float(a[4]) * 1.01)
        rows[10] = "\t".join(a)

    def swap_thresholds(r, sb, m):
        b = summ(r)["cohort_thresholds"]["by_seed"]["0"]
        b["0.10"], b["0.15"] = b["0.15"], b["0.10"]

    def raise_15(r, sb, m):
        blk = summ(r)["cohort_thresholds"]["by_seed"]["0"]["0.15"]
        blk["per_workload"]["C"] += 0.01
        blk["mean"] = float(np.mean(list(blk["per_workload"].values())))

    def flip_verdict(r, sb, m):
        summ(r)["cohort_thresholds"]["verdict_first_seed"]["0.15"] = "contradicts the report sentence"

    def pool_d(r, sb, m):
        blk = summ(r)["cohort_thresholds"]["by_seed"]["0"]["0.05"]
        blk["per_workload"]["D"] = summ(r)["development_slice_D"]["by_seed"]["0"]["material_0.05"]["mean"]
        blk["mean"] = float(np.mean(list(blk["per_workload"].values())))

    def d_mean(r, sb, m):
        summ(r)["development_slice_D"]["by_seed"]["0"]["material_0.15"]["mean"] += 0.005

    def d_label(r, sb, m):
        summ(r)["development_slice_D"]["choice_2021"][3]["vm"] = "r5d.4xlarge"

    def drop_d(r, sb, m):
        del r["workloads"]["D"]

    def d_mix(r, sb, m):
        wj = json.loads(r["workloads"]["D"]["workload.json"])
        wj["workload"]["rmw"], wj["workload"]["lookup"] = 0, 50
        r["workloads"]["D"]["workload.json"] = json.dumps(wj).encode()

    def regional(r, sb, m):
        summ(r)["cohort_regional_2026"]["0.15"]["per_workload"]["B"] -= 0.02

    def dose(r, sb, m):
        summ(r)["cohort_dose_response_independent"]["0.10"]["0.05"]["per_workload"]["A"] += 0.003

    def main1_value(r, sb, m):
        m["summary"]["primary"]["by_seed"]["2"]["per_workload"]["H"] += 1e-6

    def amendment_byte(r, sb, m):
        sb["AMENDMENT-1.md"] = sb["AMENDMENT-1.md"].replace(b"15%", b"16%", 1)

    def receipt_binary(r, sb, m):
        rec = json.loads(gzip.decompress(r["workloads"]["J"]["receipt.json.gz"]))
        rec["input_sha256"] = {k: "0" * 64 for k in rec["input_sha256"]}
        r["workloads"]["J"]["receipt.json.gz"] = gzip.compress(json.dumps(rec).encode())

    attempt("reorder: swap the 10% and 15% cohort blocks at seed 0", swap_thresholds)
    attempt("score change: cohort 15% rate of C raised by 0.01 with a consistent mean", raise_15)
    attempt("score change: D material rate at 15% raised by 0.005", d_mean)
    attempt("score change: regional 15% rate of B lowered by 0.02", regional)
    attempt("score change: dose s = 0.05 at 10% for A raised by 0.003", dose)
    attempt("score change: sealed main-1 value of H at seed 2 moved by 1e-6", main1_value)
    attempt("score change: latency of the D row 30 x r5d.2xlarge (the $20K choice) raised 10%", lambda r, sb, m: dump_edit(r, "D", latency_up))
    attempt("score change: one cost in the B dump raised 1%", lambda r, sb, m: dump_edit(r, "B", cost_up))
    attempt("membership change: D pooled into the cohort 5% block", pool_d)
    attempt("membership change: workload D removed", drop_d)
    attempt("membership change: D mix changed in workload.json", d_mix)
    attempt("label flip: 15% verdict set to contradicts", flip_verdict)
    attempt("label flip: D $20K choice VM changed", d_label)
    attempt("hash: one byte of AMENDMENT-1.md changed", amendment_byte)
    attempt("hash: binary sha256 in the J receipt replaced", receipt_binary)
    return tests


def main(argv):
    run_id, out = argv[1], argv[2]
    run = v1.load_run(run_id)
    seals = {}
    for rel in SEALS:
        with open(os.path.join(PKG, rel)) as f:
            seals[rel] = json.load(f)
    sealed_bytes = {}
    for freeze in seals.values():
        for rel in freeze["files"]:
            with open(os.path.join(PKG, rel), "rb") as f:
                sealed_bytes[rel] = f.read()
    _, table = v1.load_prices()
    m1 = os.path.join(PKG, "results", "extension", "main-1")
    with open(os.path.join(m1, "summary.json")) as f:
        main1 = {"summary": json.load(f), "dumps": {w: v1.sha256_file(os.path.join(m1, "continua", f"workload-{w}", "configs.tsv")) for w in v1.COHORT}}
    ck = validate(run, seals, sealed_bytes, table, main1)
    tests = corruption_tests(run, seals, sealed_bytes, table, main1)
    rd = os.path.relpath(run["dir"], PKG)
    inputs = {f"{rd}/{k}": v1.sha256_bytes(x) for k, x in run["files"].items()}
    for w, item in run["workloads"].items():
        for k, x in item.items():
            inputs[f"{rd}/continua/workload-{w}/{k}"] = v1.sha256_bytes(x)
    for rel in SEALS + ("data/prices-2026.csv", "results/extension/main-1/summary.json"):
        inputs[rel] = v1.sha256_file(os.path.join(PKG, rel))
    rc = {w: recompute_workload(w, p, table, run["workloads"][w]["configs.tsv"])
          for w, p in check_workloads(v1.Checks(), run, seals[SEALS[1]]["files"]["private/upstream/cosine_dump/build/a.out"], main1["dumps"]).items()}
    coh = sorted(v1.COHORT)
    cohort = {}
    for t in THRESHOLDS:
        vals = [float(rc[w]["seed"][0][f"m{t}"].mean()) for w in coh]
        lo, hi = v1.cluster_boot(vals, seed=909)
        cohort[t] = {"mean": float(np.mean(vals)), "ci95_own_bootstrap": [lo, hi], "verdict": v1.protocol_verdict(float(np.mean(vals)), lo, hi)}
    d0 = rc["D"]["seed"][0]
    record = {
        "validator": "validate/validate_amendment_1.py",
        "label": "separately implemented local validation",
        "amendment": "AMENDMENT-1.md",
        "run_id": run_id,
        "inputs": inputs,
        "passed": ck.ok and all(t["rejected"] for t in tests),
        "checks": ck.items,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": cohort["0.05"]["mean"],
            "cohort_thresholds_seed_0": cohort,
            "development_slice_D_seed_0": {k: float(d0[f"m{t}"].mean()) for t, k in zip(THRESHOLDS, ("material_0.05", "material_0.10", "material_0.15"))},
        },
        "notes": ["Price draws follow the streams fixed in AMENDMENT-1.md and are compared exactly; bootstrap intervals use our own streams (tolerance 0.01 for the cohort, 0.02 for D's budget resampling)."],
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(record, f, indent=1, default=str)
    print(json.dumps({"passed": record["passed"], "failed_checks": ck.failed(), "checks": len(ck.items),
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}", "recomputed": record["recomputed"]}, indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
