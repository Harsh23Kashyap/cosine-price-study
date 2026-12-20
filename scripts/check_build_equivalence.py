"""Build-equivalence check: does the instrumented binary print the same continuum as the released code?

Builds two private variants of the released cosine_models tree:
  pristine-q:       only execution_mode changed from 'C' to 'Q' (so the workload comes from argv)
  pristine-q-dump:  pristine-q plus the print-only dump hunk in continuum.c (no calloc fix, no extra printf)
Runs both, and compares them with the sealed instrumented outputs on slice D (amend-1-main) and the nine
cohort mixes (main-1): every printed continuum field, the VM combination files, and every field of every
dumped configuration. Then re-selects each workload's 2021 choice from the dump and compares the full
configuration (provider, VM type, count, latency, design class) with the C code's own printed choice.

Usage: python3 scripts/check_build_equivalence.py <out-name>   (writes results/<out-name>/, never overwrites)
"""
import json
import os
import re
import shutil
import subprocess
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import cosine_run  # noqa: E402
import reprice as rp  # noqa: E402
from prt import integrity  # noqa: E402

UP = os.path.join(PKG, "private", "upstream")
RELEASED = os.path.join(UP, "cosine_models")
INSTRUMENTED = os.path.join(UP, "cosine_dump")
VARIANTS = {"pristine-q": os.path.join(UP, "cosine_pristine_q"), "pristine-q-dump": os.path.join(UP, "cosine_pristine_q_dump")}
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
DEV = {"D": {"lookup": 25, "insert": 25, "rmw": 25, "blind_update": 25}}
SEALED_DIR = {**{w: os.path.join(PKG, "results", "extension", "main-1", "continua", f"workload-{w}") for w in COHORT},
              "D": os.path.join(PKG, "results", "extension", "amend-1-main", "continua", "workload-D")}
VM_FILES = ("AWS_VM_library.txt.kept", "GCP_VM_library.txt.kept", "AZURE_VM_library.txt.kept")
BRACKET = re.compile(r"\[looking_for=[^\]]*\] ")


def build_variant(name, dest, log):
    shutil.copytree(RELEASED, dest, ignore=shutil.ignore_patterns("build"))
    hdr = os.path.join(dest, "src", "include", "environment_variable.h")
    with open(hdr) as f:
        text = f.read()
    old = "static char execution_mode = 'C';"
    if text.count(old) != 1:
        raise SystemExit(f"{name}: execution_mode line not found exactly once")
    with open(hdr, "w") as f:
        f.write(text.replace(old, "static char execution_mode = 'Q';"))
    if name == "pristine-q-dump":
        shutil.copyfile(os.path.join(INSTRUMENTED, "src", "continuum.c"), os.path.join(dest, "src", "continuum.c"))
    diff = subprocess.run(["/usr/bin/diff", "-ru", "-x", "build", RELEASED, dest], capture_output=True, text=True).stdout
    with integrity.open_new(log + ".diff.txt", "x") as f:
        f.write(diff)
    r = subprocess.run(["/usr/bin/make"], cwd=dest, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin"})
    with integrity.open_new(log + ".make.txt", "x") as f:
        f.write(r.stdout + r.stderr + f"\nmake exit={r.returncode}\n")
    if r.returncode != 0:
        raise SystemExit(f"{name}: make failed ({r.returncode})")
    changed_files = sorted(set(re.findall(r"^diff -ru -x build \S+ (\S+)$", diff, re.M)))
    return {"tree": os.path.relpath(dest, PKG), "binary": os.path.relpath(os.path.join(dest, "build", "a.out"), PKG),
            "binary_sha256": integrity.sha256_file(os.path.join(dest, "build", "a.out")),
            "changed_files_vs_released": [os.path.relpath(p, dest) for p in changed_files],
            "diff_lines": [ln for ln in diff.splitlines() if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]}


def run_variant(binary, w, mix, out_dir, dump):
    run_dir = os.path.join(out_dir, f"workload-{w}")
    os.makedirs(run_dir, exist_ok=False)
    cmd = [binary] + cosine_run.argv_for(dict(mix, N=10 ** 12))
    env = {"PATH": "/usr/bin:/bin", "HOME": run_dir}
    if dump:
        env["COSINE_DUMP"] = os.path.join(run_dir, "configs.tsv")
    rec = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipt.json.gz"), cwd=run_dir, timeout=1800, env=env, inputs=[binary])
    with integrity.open_new(os.path.join(run_dir, "stdout.txt"), "x") as f:
        f.write(rec["stdout"])
    for vm_file in VM_FILES:
        p = os.path.join(run_dir, vm_file[:-5])
        if os.path.exists(p):
            os.replace(p, p + ".kept")
    return run_dir, rec["returncode"]


def continuum_lines(stdout, strip_bracket):
    """Header lines, and every line after the 'Continuum built' timing line with the instrumented bracket removed."""
    lines = stdout.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("Continuum built"))
    pre = lines[:start]
    body = [BRACKET.sub("", ln) if strip_bracket else ln for ln in lines[start + 1:]]
    return pre, body


def read(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


def compare_workload(w, var_dirs):
    sealed = SEALED_DIR[w]
    s_out = read(os.path.join(sealed, "stdout.txt"))
    s_pre, s_body = continuum_lines(s_out, True)
    res = {"workload": w, "sealed_dir": os.path.relpath(sealed, PKG)}
    for name, d in var_dirs.items():
        v_pre, v_body = continuum_lines(read(os.path.join(d, "stdout.txt")), False)
        diffs = [i for i, (a, b) in enumerate(zip(s_body, v_body)) if a != b]
        vm_same = {f: read(os.path.join(sealed, f), "rb") == read(os.path.join(d, f), "rb") for f in VM_FILES}
        entry = {"printed_rows_sealed": len(s_body), "printed_rows_variant": len(v_body), "printed_row_differences": len(diffs) + abs(len(s_body) - len(v_body)),
                 "header_lines_equal": s_pre == v_pre, "vm_combination_files_equal": vm_same}
        if name == "pristine-q-dump":
            a, b = read(os.path.join(sealed, "configs.tsv"), "rb"), read(os.path.join(d, "configs.tsv"), "rb")
            entry["dump_bytes_equal"] = a == b
            entry["dump_rows"] = a.count(b"\n")
            if a != b:
                ra, rb = a.decode().splitlines(), b.decode().splitlines()
                entry["dump_rows_differing"] = sum(x != y for x, y in zip(ra, rb)) + abs(len(ra) - len(rb))
        res[name] = entry
    return res


def reselect_check(w):
    """Full-tuple comparison of the Python 2021 re-selection with the C code's own printed choice."""
    sealed = SEALED_DIR[w]
    c = rp.load_dump(os.path.join(sealed, "configs.tsv"))
    rows = cosine_run.parse_continuum(read(os.path.join(sealed, "stdout.txt")))
    keys = list(zip(c.provider.tolist(), c.vm.tolist(), c.count.tolist()))
    unique = len(set(keys)) == len(keys)
    base = c.select(c.costs(rp.BASE_RATES), rp.BUDGETS)
    by_budget = {r["looking_for"]: r for r in rows}
    cells, mismatches, ties = [], [], 0
    for b, i in zip(rp.BUDGETS.tolist(), base.tolist()):
        r = by_budget.get(b)
        if i < 0:
            cells.append({"budget": b, "python": None, "c_printed": r is not None})
            if r is not None:
                mismatches.append({"budget": b, "field": "existence"})
            continue
        prov = rp.PROVIDERS[int(c.provider[i])]
        vm_name = rp.VM_KEYS[int(c.vm[i])][1]
        py = {"provider": prov, "vm": f"{int(c.count[i])}x{vm_name}", "latency_h": f"{c.latency[i] / 3600:.6f}", "design": c.design[i]}
        feasible = c.costs(rp.BASE_RATES) <= b
        ties += int(((c.latency == c.latency[i]) & feasible).sum() - 1)
        if r is None:
            mismatches.append({"budget": b, "field": "C printed no row"})
            cells.append({"budget": b, "python": py, "c": None})
            continue
        cc = {"provider": r["provider"], "vm": r["vm"], "latency_h": f"{r['latency_h']:.6f}", "design": r["design"].strip()}
        for k in py:
            if py[k] != cc[k]:
                mismatches.append({"budget": b, "field": k, "python": py[k], "c": cc[k]})
        cells.append({"budget": b, "python": py, "c": cc, "dump_row": int(i), "storage_cost": float(c.storage_cost[i]), "cost_dump": float(c.cost[i]),
                      "cost_printed_by_c": r["cost"], "printed_cost_over_dump_cost": r["cost"] / float(c.cost[i])})
    return {"workload": w, "configs": c.n, "provider_vm_count_unique": unique, "cells_compared": sum(1 for x in cells if x.get("python")),
            "mismatches": mismatches, "equal_latency_ties_among_feasible": ties, "cells": cells}


def main(argv):
    name = argv[1]
    out = os.path.join(PKG, "results", name)
    os.makedirs(out, exist_ok=False)
    progress = os.path.join(out, "progress.jsonl")
    builds = {}
    for v, dest in VARIANTS.items():
        if os.path.exists(dest):
            raise SystemExit(f"{dest} exists; refusing to reuse a variant tree")
        builds[v] = build_variant(v, dest, os.path.join(out, f"build-{v}"))
        integrity.append_progress(progress, {"build": v, "sha256": builds[v]["binary_sha256"]})
    workloads = {**DEV, **COHORT}
    comparisons, reselect = [], []
    for w, mix in workloads.items():
        dirs = {}
        for v in VARIANTS:
            d, rc = run_variant(os.path.join(PKG, builds[v]["binary"]), w, mix, os.path.join(out, v), v == "pristine-q-dump")
            integrity.append_progress(progress, {"workload": w, "variant": v, "returncode": rc})
            if rc != 0:
                raise SystemExit(f"{v} failed on {w} ({rc})")
            dirs[v] = d
        comparisons.append(compare_workload(w, dirs))
        reselect.append(reselect_check(w))
        integrity.append_progress(progress, {"workload": w, "compared": True})
    cohort_cmp = comparisons
    summary = {
        "label": "authored diagnostic",
        "builds": builds,
        "instrumented_binary_sha256": integrity.sha256_file(os.path.join(INSTRUMENTED, "build", "a.out")),
        "comparisons": comparisons,
        "all_printed_rows_equal": all(x[v]["printed_row_differences"] == 0 for x in cohort_cmp for v in VARIANTS),
        "all_vm_combination_files_equal": all(all(x[v]["vm_combination_files_equal"].values()) for x in cohort_cmp for v in VARIANTS),
        "all_dumps_byte_equal": all(x["pristine-q-dump"]["dump_bytes_equal"] for x in cohort_cmp),
        "reselect": reselect,
        "reselect_cells_compared": sum(r["cells_compared"] for r in reselect),
        "reselect_mismatches": sum(len(r["mismatches"]) for r in reselect),
        "reselect_ties": sum(r["equal_latency_ties_among_feasible"] for r in reselect),
        "reselect_keys_unique": all(r["provider_vm_count_unique"] for r in reselect),
    }
    summary["any_cohort_choice_changed"] = not (summary["all_printed_rows_equal"] and summary["all_dumps_byte_equal"] and summary["reselect_mismatches"] == 0)
    rp.write_json_new(os.path.join(out, "summary.json"), summary)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("comparisons", "reselect", "builds")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
