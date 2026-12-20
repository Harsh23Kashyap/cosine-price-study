"""Compare a clean rerun with the sealed run by the PROTOCOL.md rerun tolerance.

Usage: python validate/compare_rerun.py <sealed-run-id> <rerun-id> <output-json> <commands-json>
Rule: configuration dumps byte-identical and every reported rate identical. Only wall-clock fields are excluded.
"""
import hashlib
import json
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMING_KEYS = {"seconds"}
TIMING_LINE = re.compile(r"^Continuum built in [\d.]+ second\.$")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def strip(o, path=""):
    """Drop wall-clock and run-name fields, recording each path removed."""
    if isinstance(o, dict):
        return {k: strip(v, f"{path}.{k}") for k, v in o.items() if k not in TIMING_KEYS and not (path == "" and k == "run_id")}
    if isinstance(o, list):
        return [strip(v, path) for v in o]
    return o


def diff(a, b, path="summary"):
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: present in one run only")
            else:
                out += diff(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff(x, y, f"{path}[{i}]")
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
    return out


def main(argv):
    sealed, rerun, out, commands = argv[1], argv[2], argv[3], json.loads(argv[4])
    base = os.path.join(PKG, "results", "extension")
    a_dir, b_dir = os.path.join(base, sealed), os.path.join(base, rerun)
    compared, differences, hashes = [], [], {}
    wa = sorted(os.listdir(os.path.join(a_dir, "continua")))
    wb = sorted(os.listdir(os.path.join(b_dir, "continua")))
    if wa != wb:
        differences.append(f"workload directories differ: {wa} vs {wb}")
    for w in sorted(set(wa) & set(wb)):
        for name in ("configs.tsv", "workload.json", "AWS_VM_library.txt.kept", "GCP_VM_library.txt.kept", "AZURE_VM_library.txt.kept"):
            pa, pb = (os.path.join(d, "continua", w, name) for d in (a_dir, b_dir))
            with open(pa, "rb") as f:
                ba = f.read()
            with open(pb, "rb") as f:
                bb = f.read()
            rel = f"continua/{w}/{name}"
            compared.append(rel + " (bytes)")
            hashes[rel] = {sealed: sha(ba), rerun: sha(bb)}
            if name == "workload.json":
                ja, jb = json.loads(ba), json.loads(bb)
                ja["cmd"], jb["cmd"] = ja["cmd"][1:], jb["cmd"][1:]
                if ja != jb:
                    differences.append(f"{rel}: workload, arguments or binary hash differ")
            elif ba != bb:
                differences.append(f"{rel}: bytes differ")
        with open(os.path.join(a_dir, "continua", w, "stdout.txt")) as f:
            sa = [l for l in f.read().splitlines() if not TIMING_LINE.match(l)]
        with open(os.path.join(b_dir, "continua", w, "stdout.txt")) as f:
            sb = [l for l in f.read().splitlines() if not TIMING_LINE.match(l)]
        compared.append(f"continua/{w}/stdout.txt (every line except the continuum build time)")
        if sa != sb:
            differences.append(f"continua/{w}/stdout.txt differs outside the timing line")
    with open(os.path.join(a_dir, "summary.json")) as f:
        ja = json.load(f)
    with open(os.path.join(b_dir, "summary.json")) as f:
        jb = json.load(f)
    compared.append("summary.json (every field except seconds and run_id)")
    differences += diff(strip(ja), strip(jb))
    with open(os.path.join(a_dir, "progress.jsonl")) as f:
        pa = [strip(json.loads(l)) for l in f if l.strip()]
    with open(os.path.join(b_dir, "progress.jsonl")) as f:
        pb = [strip(json.loads(l)) for l in f if l.strip()]
    compared.append("progress.jsonl (every field except seconds)")
    differences += diff(pa, pb, "progress")
    record = {
        "label": "clean rerun",
        "environment": "fresh venv built by uv sync --frozen with UV_NO_CACHE=1 and --no-cache into private/rerun-venv (numpy and pytest downloaded again); "
                       "python -B with PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX; env -i with PATH and HOME only; new run directory",
        "sealed_run": f"results/extension/{sealed}",
        "rerun": f"results/extension/{rerun}",
        "commands": commands,
        "compared": compared,
        "excluded_fields": ["summary.seconds", "summary.run_id", "progress.seconds", "stdout 'Continuum built in N second.' line", "workload.json cmd[0] path (same sealed binary, hash compared)"],
        "tolerances": {"configuration dumps": "byte-identical", "every reported rate and interval": "identical (exact equality)",
                       "rule source": "PROTOCOL.md, Rerun tolerance"},
        "hashes": hashes,
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "differences": differences[:10], "files_compared": len(compared)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
