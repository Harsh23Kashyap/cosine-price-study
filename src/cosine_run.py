"""Run the released Cosine continuum binary on one workload and keep its stdout, dump and receipt."""
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PRISTINE = os.path.join(PKG, "private", "upstream", "cosine_models", "build", "a.out")
DUMP_BIN = os.path.join(PKG, "private", "upstream", "cosine_dump", "build", "a.out")

# Defaults of the released src/workload.c; mode 'Q' reads the same fields from argv[1..14].
DEFAULTS = {
    "N": 1000000000000, "queries": 10000000000,
    "lookup": 0, "insert": 0, "rmw": 0, "blind_update": 0, "range": 0, "empty_range": 0,
    "skew": 0, "U": 100000000000000, "U_1": 100000, "U_2": 1000000000000, "p_put": 0.2, "p_get": 0.05,
}


def argv_for(workload):
    w = dict(DEFAULTS, **workload)
    mix = [w[k] for k in ("lookup", "insert", "rmw", "blind_update", "range", "empty_range")]
    if abs(sum(mix) - 100) > 1e-9:
        raise ValueError(f"operation mix sums to {sum(mix)}, not 100")
    fields = ["N", "queries", "lookup", "insert", "rmw", "blind_update", "range", "empty_range", "skew", "U", "U_1", "U_2", "p_put", "p_get"]
    return [str(int(w[f])) if isinstance(w[f], int) else repr(float(w[f])) for f in fields]


def run(name, workload, out_dir, pristine=False, timeout=1800):
    """Run in a fresh directory: the binary writes its VM combination files to the working directory."""
    run_dir = os.path.abspath(os.path.join(out_dir, name))
    os.makedirs(run_dir, exist_ok=False)
    binary = PRISTINE if pristine else DUMP_BIN
    cmd = [binary] if pristine else [binary] + argv_for(workload)
    env = {"PATH": "/usr/bin:/bin", "HOME": run_dir}
    dump = os.path.join(run_dir, "configs.tsv")
    if not pristine:
        env["COSINE_DUMP"] = dump
    with integrity.open_new(os.path.join(run_dir, "workload.json"), "x") as f:
        json.dump({"workload": dict(DEFAULTS, **workload) if not pristine else "released workload.c defaults",
                   "cmd": cmd, "binary_sha256": integrity.sha256_file(binary)}, f, indent=1)
    rec = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipt.json.gz"), cwd=run_dir, timeout=timeout, env=env, inputs=[binary])
    with integrity.open_new(os.path.join(run_dir, "stdout.txt"), "x") as f:
        f.write(rec["stdout"])
    for vm_file in ("AWS_VM_library.txt", "GCP_VM_library.txt", "AZURE_VM_library.txt"):
        p = os.path.join(run_dir, vm_file)
        if os.path.exists(p):
            os.replace(p, p + ".kept")
    return {"run_dir": run_dir, "returncode": rec["returncode"], "seconds": rec["seconds"], "dump": dump if not pristine else None}


def parse_continuum(stdout):
    """Rows printed by printContinuumCosine: shown budget, SLA cost, latency in hours, provider, class text."""
    rows = []
    for line in stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 4 and parts[1].endswith("(SLA)"):
            try:
                shown = float(parts[0])
            except ValueError:
                continue
            rest = "\t".join(parts[4:]).strip()
            looking = cost = vm = None
            if rest.startswith("[looking_for="):
                meta, rest = rest[1:].split("]", 1)
                m = re.match(r"looking_for=(\S+) cost=(\S+) vm=(.*)$", meta)
                looking, cost, vm = float(m.group(1)), float(m.group(2)), m.group(3)
                rest = rest.strip()
            rows.append({"shown_budget": shown, "latency_h": float(parts[2]), "provider": parts[3],
                         "design": rest, "looking_for": looking, "cost": cost, "vm": vm})
    return rows
