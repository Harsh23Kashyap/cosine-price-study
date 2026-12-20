"""Separate validation of a sealed extension run, written from PROTOCOL.md and the raw run outputs only.

Usage: python validate/validate_extension.py <run-id> <output-json>
Reads results/extension/<run-id>/ (configs.tsv, stdout.txt, workload.json, receipt.json.gz per workload,
summary.json, progress.jsonl), data/prices-2026.csv and results/freeze.json. Imports no project module.
"""
import copy
import gzip
import hashlib
import json
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# PROTOCOL.md, "Evaluation cohort": the nine Figure 5 panels other than D, mixes as printed in the panel titles.
COHORT = {
    "A": dict(lookup=10, rmw=20, blind_update=70),
    "B": dict(lookup=70, insert=25, blind_update=5),
    "C": dict(insert=70, blind_update=30),
    "E": dict(lookup=10, insert=25, rmw=5, blind_update=30, range=10, empty_range=20),
    "F": dict(lookup=10, rmw=70, blind_update=20),
    "G": dict(blind_update=30, range=70),
    "H": dict(blind_update=30, range=20, empty_range=50),
    "I": dict(lookup=25, insert=25, rmw=25, blind_update=25, skew=1),
    "J": dict(lookup=10, insert=25, rmw=5, blind_update=30, range=10, empty_range=20, skew=1),
}
MIX_KEYS = ("lookup", "insert", "rmw", "blind_update", "range", "empty_range")
PROVIDERS = ("AWS", "GCP", "AZURE")
BUDGETS = np.arange(5000.0, 100001.0, 5000.0)
HOURS = 720.0
MATERIAL = 0.05
DRAWS = 10000
SEEDS = (0, 1, 2, 3, 4)
SPREADS = ("0.02", "0.05", "0.1", "0.15")
# Technical report Table 2 endpoints quoted in BASELINE_FIDELITY.md "Reported".
TABLE2 = {"r5d.large": 0.091, "r5d.24xlarge": 4.362, "n1-highmem-2": 0.0745, "n1-highmem-96": 3.5773,
          "E2 v3": 0.0782, "E64 v3": 2.5024}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": str(detail)})
        return bool(ok)

    @property
    def ok(self):
        return all(i["ok"] for i in self.items)

    def failed(self):
        return [i["name"] for i in self.items if not i["ok"]]


def parse_rates(stdout):
    rates, names, prov = [], [], None
    for line in stdout.splitlines():
        m = re.search(r"CLOUD PROVIDER: (\w+)", line)
        if m:
            prov = m.group(1)
            continue
        m = re.match(r"VM (.+?)\t\s*([\d.]+) GB\t(\d+) vCPUs\t\$([\d.]+)/hour", line)
        if m and prov:
            names.append((prov, m.group(1)))
            rates.append(float(m.group(4)))
    return names, np.array(rates)


def parse_printed_choices(stdout):
    """The printed cost field is not compared: it changes across budgets for one unchanged configuration
    (workload A, 30 x E32 v3 at $30K, $35K, $40K), so it is not that configuration's cost."""
    out = []
    for line in stdout.splitlines():
        m = re.match(r"([\d.]+)\t[\d.]+ \(SLA\)\t([\d.]+)\t(\w+)\t\[looking_for=([\d.]+) cost=([\d.]+) vm=(\d+)x(.+?)\]\s*(.*)$", line)
        if m:
            out.append({"budget": float(m.group(1)), "latency_h": float(m.group(2)), "provider": m.group(3),
                        "cost": float(m.group(5)), "count": int(m.group(6)), "vm": m.group(7), "design": m.group(8).strip()})
    return out


def parse_dump(raw, vm_names):
    """One row per evaluated configuration: provider index, per-type count vector, memory, storage cost,
    cost, latency in seconds, a model quantity, design class, T, K, Z, buffer GB."""
    offsets = {}
    off = 0
    for p in PROVIDERS:
        offsets[p] = off
        off += sum(1 for q, _ in vm_names if q == p)
    rows = [r.split("\t") for r in raw.decode().splitlines() if r.strip()]
    prov, vm, count, storage, cost, lat, design, ncols, nonzero, veclen = [], [], [], [], [], [], [], [], [], []
    for r in rows:
        ncols.append(len(r))
        pi = int(r[0])
        vec = [int(float(x)) for x in r[1].split(",")]
        nz = [i for i, x in enumerate(vec) if x != 0]
        nonzero.append(len(nz))
        veclen.append((pi, len(vec)))
        j = nz[0] if nz else 0
        prov.append(pi)
        vm.append(offsets[PROVIDERS[pi]] + j if 0 <= pi < 3 else -1)
        count.append(vec[j] if nz else 0)
        storage.append(float(r[3]))
        cost.append(float(r[4]))
        lat.append(float(r[5]))
        design.append(r[7])
    return {"provider": np.array(prov), "vm": np.array(vm), "count": np.array(count, dtype=float),
            "storage": np.array(storage), "cost": np.array(cost), "latency": np.array(lat),
            "design": np.array(design), "ncols": ncols, "nonzero": nonzero, "veclen": veclen, "n": len(rows)}


def load_run(run_id):
    rd = os.path.join(PKG, "results", "extension", run_id)
    run = {"dir": rd, "files": {}, "workloads": {}}
    for name in ("summary.json", "progress.jsonl"):
        with open(os.path.join(rd, name), "rb") as f:
            run["files"][name] = f.read()
    run["summary"] = json.loads(run["files"]["summary.json"])
    run["progress"] = [json.loads(l) for l in run["files"]["progress.jsonl"].decode().splitlines() if l.strip()]
    cdir = os.path.join(rd, "continua")
    for d in sorted(os.listdir(cdir)):
        w = d.split("-", 1)[1]
        wd = os.path.join(cdir, d)
        item = {}
        for name in ("configs.tsv", "stdout.txt", "workload.json", "receipt.json.gz"):
            with open(os.path.join(wd, name), "rb") as f:
                item[name] = f.read()
        run["workloads"][w] = item
    return run


def load_prices():
    with open(os.path.join(PKG, "data", "prices-2026.csv"), "rb") as f:
        raw = f.read()
    table = {}
    for line in raw.decode().splitlines()[1:]:
        if line.strip():
            scen, prov, vm, usd = line.split(",")
            table.setdefault(scen, {})[(prov, vm)] = float(usd)
    return raw, table


# Selection rules follow PROTOCOL.md Methods 2 to 4.

def order_of(d):
    """Fastest first; exact latency ties are checked separately (none in the inspected dumps)."""
    return np.lexsort((d["count"], d["vm"], d["latency"]))


def select(d, costs, order):
    """costs: (draws, n). Returns (draws, budgets) row indices, -1 where nothing fits."""
    c = costs[:, order]
    out = np.empty((costs.shape[0], BUDGETS.size), dtype=np.int64)
    for j, b in enumerate(BUDGETS):
        fit = c <= b
        first = fit.argmax(axis=1)
        out[:, j] = np.where(fit.any(axis=1), order[first], -1)
    return out


def costs_at(d, rates, mult):
    r = rates[d["vm"]][None, :] * mult[:, d["vm"]]
    return d["storage"][None, :] + d["count"][None, :] * HOURS * r


def compare(d, base_sel, new_sel, new_costs):
    """base_sel: (budgets,), new_sel: (draws, budgets)."""
    b = np.broadcast_to(base_sel, new_sel.shape)
    valid = (b >= 0) & (new_sel >= 0)
    bs, ns = np.where(b >= 0, b, 0), np.where(new_sel >= 0, new_sel, 0)
    lat_b, lat_n = d["latency"][bs], d["latency"][ns]
    changed = valid & (bs != ns)
    material = changed & (np.abs(lat_n - lat_b) / lat_b > MATERIAL)
    base_cost_new = np.take_along_axis(new_costs, bs, axis=1) if new_costs.ndim == 2 else new_costs[bs]
    overrun = (b >= 0) & (base_cost_new > BUDGETS[None, :])
    return {"material": material, "changed": changed, "provider_switch": changed & (d["provider"][bs] != d["provider"][ns]),
            "class_switch": changed & (d["design"][bs] != d["design"][ns]), "overrun": overrun,
            "overrun_frac": (base_cost_new - BUDGETS[None, :]) / BUDGETS[None, :],
            "gain": (lat_b - lat_n) / lat_b, "nofit_new": (b >= 0) & (new_sel < 0)}


def chunked(d, rates, base_sel, order, mult, chunk=2500):
    parts = []
    for i in range(0, mult.shape[0], chunk):
        m = mult[i:i + chunk]
        costs = costs_at(d, rates, m)
        parts.append(compare(d, base_sel, select(d, costs, order), costs))
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def cluster_boot(vals, seed=777, n=10000):
    rng = np.random.Generator(np.random.PCG64(seed))
    v = np.asarray(vals)
    means = v[rng.integers(0, v.size, size=(n, v.size))].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def protocol_verdict(mean, lo, hi):
    if mean <= 0.02 and hi < 0.05:
        return "supports the report sentence"
    if mean >= 0.10 and lo > 0.05:
        return "contradicts the report sentence"
    return "inconclusive"


def check_seal(ck, freeze, file_bytes):
    for rel, want in sorted(freeze["files"].items()):
        got = sha256_bytes(file_bytes[rel]) if rel in file_bytes else None
        ck.add(f"seal hash {rel}", got == want, f"{got} vs sealed {want}")


def check_dumps(ck, run, sealed_binary):
    """Structure, membership, binary hash, workload settings, cost rebuild and the C code's own printed choice."""
    ws = sorted(run["workloads"])
    ck.add("cohort membership", ws == sorted(COHORT), f"workload dirs {ws}; protocol cohort {sorted(COHORT)}")
    ck.add("development slice D kept out of the sealed run", "D" not in run["workloads"], "no workload-D directory")
    parsed = {}
    for w in ws:
        item = run["workloads"][w]
        names, rates = parse_rates(item["stdout.txt"].decode())
        wj = json.loads(item["workload.json"])
        rec = json.loads(gzip.decompress(item["receipt.json.gz"]))
        ck.add(f"{w}: binary hash", wj.get("binary_sha256") == sealed_binary and list(rec.get("input_sha256", {}).values()) == [sealed_binary],
               f"workload.json {wj.get('binary_sha256')}, receipt {list(rec.get('input_sha256', {}).values())}")
        ck.add(f"{w}: receipt return code 0 and stdout equals stdout.txt", rec.get("returncode") == 0 and rec.get("stdout") == item["stdout.txt"].decode(), f"returncode {rec.get('returncode')}")
        spec = {**{k: 0 for k in MIX_KEYS}, "skew": 0, **COHORT.get(w, {})}
        wl = wj.get("workload", {})
        settings_ok = all(wl.get(k) == spec[k] for k in spec) and wl.get("N") == 10 ** 12 and wl.get("queries") == 10 ** 10 \
            and wl.get("U") == 10 ** 14 and wl.get("U_1") == 10 ** 5 and wl.get("U_2") == 10 ** 12 and wl.get("p_put") == 0.2 and wl.get("p_get") == 0.05
        argv = [float(x) for x in wj["cmd"][1:9]]
        argv_ok = argv == [1e12, 1e10] + [float(spec[k]) for k in MIX_KEYS] and rec.get("cmd") == wj["cmd"]
        ck.add(f"{w}: workload settings match PROTOCOL.md", settings_ok and argv_ok, f"mix {[wl.get(k) for k in MIX_KEYS]}, skew {wl.get('skew')}, N {wl.get('N')}")
        sizes = [sum(1 for p, _ in names if p == q) for q in PROVIDERS]
        table_ok = sizes == [6, 7, 7] and all(abs(rates[[n for _, n in names].index(k)] - v) < 1e-9 for k, v in TABLE2.items())
        ck.add(f"{w}: printed VM table (6, 7, 7 types; report Table 2 endpoints)", table_ok, f"sizes {sizes}")
        d = parse_dump(item["configs.tsv"], names)
        keys = set(zip(d["provider"].tolist(), d["vm"].tolist(), d["count"].tolist()))
        struct_ok = d["n"] == 600 and set(d["ncols"]) == {12} and set(d["nonzero"]) == {1} \
            and all(l == (6 if p == 0 else 7) for p, l in d["veclen"]) and len(keys) == d["n"] \
            and d["count"].min() >= 1 and d["count"].max() <= 30 and np.all(d["latency"] > 0)
        ck.add(f"{w}: dump structure (600 rows, 12 fields, one VM type per row, unique provider/type/count)", struct_ok,
               f"rows {d['n']}, unique keys {len(keys)}, count range {d['count'].min():.0f} to {d['count'].max():.0f}")
        ties = d["n"] - np.unique(d["latency"]).size
        ck.add(f"{w}: no exact latency ties (tie-break rule is vacuous)", ties == 0, f"{ties} tied rows")
        rebuilt = d["storage"] + d["count"] * HOURS * rates[d["vm"]]
        err = float(np.max(np.abs(rebuilt - d["cost"]) / d["cost"]))
        prog = [p for p in run["progress"] if p.get("workload") == w]
        ck.add(f"{w}: cost rebuild storage + count x 720 x rate (rel err <= 1e-6)", err <= 1e-6 and len(prog) == 1 and prog[0].get("configs") == d["n"],
               f"max rel err {err:.3g}; progress says {prog[0].get('cost_rebuild_rel_err') if prog else None}")
        order = order_of(d)
        base = select(d, d["cost"][None, :], order)[0]
        printed = {round(p["budget"]): p for p in parse_printed_choices(item["stdout.txt"].decode())}
        mism = []
        for j, b in enumerate(BUDGETS):
            p, i = printed.get(round(b)), base[j]
            if p is None or i < 0:
                mism.append((b, "missing"))
                continue
            prov, vmname = names[d["vm"][i]]
            same = p["provider"] == prov and p["vm"] == vmname and p["count"] == int(d["count"][i]) \
                and abs(p["latency_h"] - d["latency"][i] / 3600) <= 5e-7 + 1e-6 * p["latency_h"] \
                and p["design"] == d["design"][i]
            if not same:
                mism.append((b, p["vm"], vmname))
        ck.add(f"{w}: 2021 re-selection equals the C code's printed choice at 20 budgets", not mism, f"mismatches {mism[:3]}")
        parsed[w] = {"d": d, "rates": rates, "names": names, "order": order, "base": base}
    return parsed


def block_identity(ck, label, block, recomputed=None, tol=None, reported_boot=True):
    pw = block.get("per_workload", {})
    vals = [pw[w] for w in sorted(pw)]
    ok = sorted(pw) == sorted(COHORT) and abs(np.mean(vals) - block["mean"]) <= 1e-12 and block["ci95"][0] <= block["mean"] <= block["ci95"][1]
    ck.add(f"{label}: 9 workloads, mean equals the workload average, interval brackets it", ok, f"mean {block['mean']:.6f}, ci {block['ci95']}")
    lo, hi = cluster_boot(vals) if len(vals) == 9 else (np.nan, np.nan)
    ck.add(f"{label}: cluster bootstrap interval recomputed (abs tol 0.01)", abs(lo - block["ci95"][0]) <= 0.01 and abs(hi - block["ci95"][1]) <= 0.01,
           f"ours {lo:.4f} to {hi:.4f}")
    if recomputed is not None:
        diffs = {w: abs(pw.get(w, np.nan) - recomputed[w]) for w in COHORT}
        bad = {w: v for w, v in diffs.items() if not (v <= (tol[w] if isinstance(tol, dict) else tol))}
        ck.add(f"{label}: per-workload values recomputed from the dumps", not bad,
               f"max diff {max(diffs.values()):.3g}; failing {sorted(bad)}")


def check_summary(ck, s, rec):
    ck.add("summary budgets are $5,000 to $100,000 in $5,000 steps", s.get("budgets") == BUDGETS.tolist(), str(s.get("budgets", [])[:3]))
    ck.add("summary settings (10,000 draws, seeds 0 to 4, 5% threshold)", s.get("draws_per_seed") == DRAWS and s.get("seeds") == list(SEEDS) and s.get("material_threshold") == MATERIAL, "")
    valid = s.get("valid_2021_cells", {})
    ck.add("valid 2021 cells recomputed (180 of 180, floor 100)", valid == rec["valid"] and s.get("valid_2021_cells_total") == sum(rec["valid"].values()) >= 100,
           f"reported {s.get('valid_2021_cells_total')}, ours {sum(rec['valid'].values())}")
    prim = s["primary"]["by_seed"]
    ck.add("primary seeds present", sorted(prim) == [str(x) for x in SEEDS], str(sorted(prim)))
    for seed in SEEDS:
        exact = rec["primary_exact"][seed]
        block_identity(ck, f"primary seed {seed}", prim[str(seed)], exact, 1e-12)
        for k in ("changed", "provider_switch", "class_switch", "overrun"):
            block_identity(ck, f"{k} seed {seed}", s["secondary"][k][str(seed)], rec["secondary_exact"][seed][k], 1e-12)
        sub = all(prim[str(seed)]["per_workload"][w] <= s["secondary"]["changed"][str(seed)]["per_workload"][w] + 1e-15
                  and s["secondary"]["provider_switch"][str(seed)]["per_workload"][w] <= s["secondary"]["changed"][str(seed)]["per_workload"][w] + 1e-15
                  for w in COHORT)
        ck.add(f"seed {seed}: material and provider switch are subsets of changed", sub, "")
        grid = all(abs(v * 20 * DRAWS - round(v * 20 * DRAWS)) < 1e-6 for v in prim[str(seed)]["per_workload"].values())
        ck.add(f"seed {seed}: per-workload rates are counts over 20 x 10,000 pairs", grid, "")
    means = [prim[str(x)]["mean"] for x in SEEDS]
    spread = 100 * (max(means) - min(means))
    ck.add("seed spread recomputed and within 1 percentage point", abs(spread - s["primary"]["seed_spread_pp"]) <= 1e-9 and spread <= 1.0, f"{spread:.4f} pp")
    s0 = prim["0"]
    v = protocol_verdict(s0["mean"], *s0["ci95"])
    ck.add("verdict follows the protocol rule", v == s["primary"]["verdict_first_seed"], f"rule gives '{v}', summary says '{s['primary']['verdict_first_seed']}'")
    ck.add("independent stream agrees with the primary rate (Monte Carlo tolerance)", abs(rec["primary_indep_mean"] - s0["mean"]) <= rec["primary_indep_tol"],
           f"independent {rec['primary_indep_mean']:.4f} vs {s0['mean']:.4f}, tol {rec['primary_indep_tol']:.4f}")
    o, g = s["overrun_size_when_over"], s["rerun_gain_when_changed_and_feasible"]
    ck.add("overrun size (n, median, max) recomputed", o["n"] == rec["overrun"]["n"] and abs(o["median"] - rec["overrun"]["median"]) < 1e-12 and abs(o["max"] - rec["overrun"]["max"]) < 1e-12,
           f"ours {rec['overrun']}")
    ck.add("re-run latency gain (n, median, p95) recomputed", g["n"] == rec["gain"]["n"] and abs(g["median"] - rec["gain"]["median"]) < 1e-12 and abs(g["p95"] - rec["gain"]["p95"]) < 1e-12,
           f"ours {rec['gain']}")
    for kind in ("independent", "provider_level"):
        block = s[f"dose_response_{kind}"]
        ck.add(f"dose-response {kind}: spreads present", sorted(block) == sorted(SPREADS), str(sorted(block)))
        for sp in SPREADS:
            r = rec["dose"][kind][sp]
            block_identity(ck, f"dose {kind} s={sp}", block[sp], r["per_workload"], r["tol"])
    reg = s["regional_2026"]
    ck.add("regional: 40 scenarios (4 AWS x 10 Azure regions)", len(reg["scenarios"]) == 40 and sorted(reg["scenarios"]) == sorted(rec["regional"]["per_scenario"]), str(len(reg["scenarios"])))
    worst = max(abs(reg["per_scenario_mean"][k] - v) for k, v in rec["regional"]["per_scenario"].items())
    ck.add("regional: per-scenario means recomputed (rounded to 6 places)", worst <= 5e-7, f"max diff {worst:.2g}")
    block_identity(ck, "regional pooled", reg["pooled"], rec["regional"]["per_workload"], 1e-12)
    block_identity(ck, "2026 on-demand basis", s["ondemand_2026_basis_aws_azure"], rec["ondemand"], 1e-12)
    ck.add("no cell lost its only feasible configuration at new prices", rec["nofit_new"] == 0, f"{rec['nofit_new']} (budget, draw) pairs")


def uniform_mult(rng, n, spread, k=20):
    return rng.uniform(1 - spread, 1 + spread, size=(n, k))


def provider_mult(rng, n, spread):
    return np.repeat(rng.uniform(1 - spread, 1 + spread, size=(n, 3)), [6, 7, 7], axis=1)


def recompute(parsed, table):
    rec = {"valid": {w: int((p["base"] >= 0).sum()) for w, p in parsed.items()}, "primary_exact": {}, "secondary_exact": {}, "nofit_new": 0}
    ov, gn = [], []
    for seed in SEEDS:
        rec["primary_exact"][seed], sec = {}, {k: {} for k in ("changed", "provider_switch", "class_switch", "overrun")}
        for w, p in parsed.items():
            # PROTOCOL.md Methods 5: generator seeded with (seed, workload letter), PCG64.
            m = uniform_mult(np.random.Generator(np.random.PCG64([seed, ord(w)])), DRAWS, 0.15)
            o = chunked(p["d"], p["rates"], p["base"], p["order"], m)
            rec["primary_exact"][seed][w] = float(o["material"].mean())
            for k in sec:
                sec[k][w] = float(o[k].mean())
            rec["nofit_new"] += int(o["nofit_new"].sum())
            if seed == SEEDS[0]:
                ov.append(o["overrun_frac"][o["overrun"]])
                gn.append(o["gain"][o["changed"] & ~o["overrun"]])
        rec["secondary_exact"][seed] = sec
    ov, gn = np.concatenate(ov), np.concatenate(gn)
    rec["overrun"] = {"n": int(ov.size), "median": float(np.median(ov)), "max": float(ov.max())}
    rec["gain"] = {"n": int(gn.size), "median": float(np.median(gn)), "p95": float(np.percentile(gn, 95))}

    # A second stream the producer never used: agreement within Monte Carlo error checks the method, not the seed.
    ind, var = [], []
    for w, p in parsed.items():
        o = chunked(p["d"], p["rates"], p["base"], p["order"], uniform_mult(np.random.Generator(np.random.PCG64([99, ord(w), 7])), DRAWS, 0.15))
        per_draw = o["material"].mean(axis=1)
        ind.append(per_draw.mean())
        var.append(per_draw.var(ddof=1) / DRAWS)
    rec["primary_indep_mean"] = float(np.mean(ind))
    rec["primary_indep_tol"] = float(4 * np.sqrt(2 * np.sum(var)) / len(var))

    # The protocol fixes no seed for the dose-response draws, so these are checked against independent streams.
    rec["dose"] = {}
    for kind, gen in (("independent", uniform_mult), ("provider_level", provider_mult)):
        rec["dose"][kind] = {}
        for sp in SPREADS:
            per_w, tol = {}, {}
            for w, p in parsed.items():
                rng = np.random.Generator(np.random.PCG64([31337, ord(w), int(float(sp) * 100), len(kind)]))
                per_draw = chunked(p["d"], p["rates"], p["base"], p["order"], gen(rng, DRAWS, float(sp)))["material"].mean(axis=1)
                per_w[w] = float(per_draw.mean())
                tol[w] = float(4 * np.sqrt(2 * per_draw.var(ddof=1) / DRAWS)) + 1e-4
            rec["dose"][kind][sp] = {"per_workload": per_w, "tol": tol}

    aws = sorted(k for k in table if k.startswith("aws-"))
    azure = sorted(k for k in table if k.startswith("azure-"))
    names = next(iter(parsed.values()))["names"]
    scen = {}
    for a in aws:
        for z in azure:
            mult = np.ones(len(names))
            for i, key in enumerate(names):
                if key[0] == "AWS":
                    mult[i] = table[a][key] / table["aws-us-east-1"][key]
                elif key[0] == "AZURE":
                    mult[i] = table[z][key] / table["azure-eastus"][key]
            scen[f"{a}+{z}"] = mult
    mult = np.array(list(scen.values()))
    per_scen = np.zeros((len(scen), len(parsed)))
    reg_w = {}
    for j, (w, p) in enumerate(sorted(parsed.items())):
        o = chunked(p["d"], p["rates"], p["base"], p["order"], mult)
        reg_w[w] = float(o["material"].mean())
        per_scen[:, j] = o["material"].mean(axis=1)
    rec["regional"] = {"per_workload": reg_w, "per_scenario": dict(zip(scen, per_scen.mean(axis=1).tolist()))}

    od_rates = next(iter(parsed.values()))["rates"].copy()
    for i, key in enumerate(names):
        if key[0] == "AWS":
            od_rates[i] = table["aws-us-east-1"][key]
        elif key[0] == "AZURE":
            od_rates[i] = table["azure-eastus"][key]
    od = {}
    for w, p in parsed.items():
        keep = p["d"]["provider"] != 1
        sub = {k: (v[keep] if isinstance(v, np.ndarray) else v) for k, v in p["d"].items()}
        order = order_of(sub)
        base = select(sub, costs_at(sub, p["rates"], np.ones((1, len(names)))), order)[0]
        costs = costs_at(sub, od_rates, np.ones((1, len(names))))
        od[w] = float(compare(sub, base, select(sub, costs, order), costs)["material"].mean())
    rec["ondemand"] = od
    return rec


def validate(run, freeze, sealed_bytes, rec=None, table=None):
    ck = Checks()
    check_seal(ck, freeze, sealed_bytes)
    sealed_binary = freeze["files"].get("private/upstream/cosine_dump/build/a.out")
    parsed = check_dumps(ck, run, sealed_binary)
    if rec is None:
        rec = recompute(parsed, table)
    try:
        check_summary(ck, run["summary"], rec)
    except (KeyError, TypeError, ValueError) as e:
        ck.add("summary structure readable", False, f"{type(e).__name__}: {e}")
    return ck, rec


def corruption_tests(run, freeze, sealed_bytes, rec):
    tests = []

    def attempt(name, mutate):
        r, sb = copy.deepcopy(run), dict(sealed_bytes)
        mutate(r, sb)
        ck, _ = validate(r, freeze, sb, rec=rec)
        tests.append({"name": name, "rejected": not ck.ok, "failed_checks": ck.failed()[:4]})

    def edit_dump(r, w, fn):
        lines = r["workloads"][w]["configs.tsv"].decode().splitlines()
        lines = fn(lines)
        r["workloads"][w]["configs.tsv"] = ("\n".join(lines) + "\n").encode()

    def chosen_line(w, budget):
        p = PARSED[w]
        return int(p["base"][list(BUDGETS).index(budget)])

    def swap_ab(r, sb):
        pw = r["summary"]["primary"]["by_seed"]["0"]["per_workload"]
        pw["A"], pw["B"] = pw["B"], pw["A"]

    def reverse_budgets(r, sb):
        r["summary"]["budgets"] = r["summary"]["budgets"][::-1]

    def latency_up(r, sb):
        i = chosen_line("B", 20000.0)

        def fn(lines):
            f = lines[i].split("\t")
            f[5] = repr(float(f[5]) * 1.10)
            lines[i] = "\t".join(f)
            return lines
        edit_dump(r, "B", fn)

    def mean_up(r, sb):
        r["summary"]["primary"]["by_seed"]["0"]["mean"] += 0.002

    def per_workload_up(r, sb):
        b = r["summary"]["primary"]["by_seed"]["0"]
        b["per_workload"]["C"] += 0.01
        b["mean"] = float(np.mean([b["per_workload"][w] for w in sorted(b["per_workload"])]))

    def drop_row(r, sb):
        i = chosen_line("C", 50000.0)
        edit_dump(r, "C", lambda lines: lines[:i] + lines[i + 1:])

    def drop_workload(r, sb):
        del r["workloads"]["J"]

    def add_dev_slice(r, sb):
        r["workloads"]["D"] = r["workloads"]["A"]

    def drop_from_summary(r, sb):
        b = r["summary"]["primary"]["by_seed"]["0"]
        del b["per_workload"]["J"]
        b["mean"] = float(np.mean(list(b["per_workload"].values())))

    def flip_design(r, sb):
        i = chosen_line("E", 50000.0)

        def fn(lines):
            f = lines[i].split("\t")
            f[7] = "B-Tree" if f[7] != "B-Tree" else "LSH"
            lines[i] = "\t".join(f)
            return lines
        edit_dump(r, "E", fn)

    def flip_provider(r, sb):
        def fn(lines):
            f = lines[0].split("\t")
            f[0] = "2" if f[0] == "0" else "0"
            lines[0] = "\t".join(f)
            return lines
        edit_dump(r, "A", fn)

    def flip_verdict(r, sb):
        r["summary"]["primary"]["verdict_first_seed"] = "supports the report sentence"

    def price_byte(r, sb):
        b = bytearray(sb["data/prices-2026.csv"])
        b[-3] = ord("9") if b[-3] != ord("9") else ord("8")
        sb["data/prices-2026.csv"] = bytes(b)

    def wrong_binary(r, sb):
        wj = json.loads(r["workloads"]["G"]["workload.json"])
        wj["binary_sha256"] = "0" * 64
        r["workloads"]["G"]["workload.json"] = json.dumps(wj).encode()

    attempt("reorder: swap the primary rates of workloads A and B", swap_ab)
    attempt("reorder: reverse the budget list", reverse_budgets)
    attempt("score change: latency of the $20K choice in B raised 10%", latency_up)
    attempt("score change: primary mean raised by 0.002", mean_up)
    attempt("score change: workload C rate raised by 0.01 with a consistent mean", per_workload_up)
    attempt("membership change: drop the $50K chosen row from the C dump", drop_row)
    attempt("membership change: drop workload J from the run", drop_workload)
    attempt("membership change: add the development slice to the cohort", add_dev_slice)
    attempt("membership change: drop J from the summary and re-average", drop_from_summary)
    attempt("label flip: design class of the $50K choice in E", flip_design)
    attempt("label flip: provider of the first row in A", flip_provider)
    attempt("label flip: verdict set to supports", flip_verdict)
    attempt("hash: one byte of the sealed price table changed", price_byte)
    attempt("hash: binary sha256 in one workload.json replaced", wrong_binary)
    return tests


PARSED = {}


def main(argv):
    run_id, out = argv[1], argv[2]
    run = load_run(run_id)
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        freeze = json.load(f)
    sealed_bytes = {}
    for rel in freeze["files"]:
        with open(os.path.join(PKG, rel), "rb") as f:
            sealed_bytes[rel] = f.read()
    _, table = load_prices()
    ck, rec = validate(run, freeze, sealed_bytes, table=table)
    PARSED.update(check_dumps(Checks(), run, freeze["files"].get("private/upstream/cosine_dump/build/a.out")))
    tests = corruption_tests(run, freeze, sealed_bytes, rec)
    rd = os.path.relpath(run["dir"], PKG)
    inputs = {f"{rd}/{k}": sha256_bytes(v) for k, v in run["files"].items()}
    for w, item in run["workloads"].items():
        for k, v in item.items():
            inputs[f"{rd}/continua/workload-{w}/{k}"] = sha256_bytes(v)
    inputs["data/prices-2026.csv"] = sha256_file(os.path.join(PKG, "data", "prices-2026.csv"))
    inputs["results/freeze.json"] = sha256_file(os.path.join(PKG, "results", "freeze.json"))
    s0 = run["summary"]["primary"]["by_seed"]["0"]
    lo, hi = cluster_boot([rec["primary_exact"][0][w] for w in sorted(COHORT)])
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "run_id": run_id,
        "inputs": inputs,
        "passed": ck.ok and all(t["rejected"] for t in tests),
        "checks": ck.items,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": float(np.mean(list(rec["primary_exact"][0].values()))),
            "primary_endpoint_reported": s0["mean"],
            "primary_ci95_own_bootstrap": [lo, hi],
            "primary_per_workload": rec["primary_exact"][0],
            "primary_by_seed": {s: float(np.mean(list(v.values()))) for s, v in rec["primary_exact"].items()},
            "primary_independent_stream": rec["primary_indep_mean"],
            "verdict": protocol_verdict(float(np.mean(list(rec["primary_exact"][0].values()))), lo, hi),
            "valid_2021_cells_total": sum(rec["valid"].values()),
            "overrun_size_when_over": rec["overrun"],
            "rerun_gain_when_changed_and_feasible": rec["gain"],
            "regional_pooled": float(np.mean(list(rec["regional"]["per_workload"].values()))),
            "ondemand_2026_basis": float(np.mean(list(rec["ondemand"].values()))),
            "dose_independent_stream": {k: {sp: float(np.mean(list(v["per_workload"].values()))) for sp, v in d.items()} for k, d in rec["dose"].items()},
        },
        "notes": [
            "Primary and secondary rates use the protocol's seed rule read as PCG64([seed, ord(letter)]) with one uniform draw per VM type in printed order (AWS, GCP, Azure); they are compared exactly.",
            "The protocol fixes no seed for the dose-response draws or the bootstrap, so those are compared with independent streams within 4 Monte Carlo standard errors and 0.01 respectively.",
            "Selection, material, overrun, switch and gain rules were written from PROTOCOL.md Methods 2 to 4 and Secondary measures; no project module is imported.",
        ],
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(record, f, indent=1, default=str)
    print(json.dumps({"passed": record["passed"], "failed_checks": ck.failed(), "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "primary": record["recomputed"]["primary_endpoint"], "reported": s0["mean"]}, indent=1))
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
