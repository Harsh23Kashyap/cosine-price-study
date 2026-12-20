"""Compare the clean rerun of AMENDMENT-1 with its first run by the amendment's rerun tolerance.

Usage: python validate/compare_amendment_rerun.py <first-run-id> <rerun-id> <output-json> <commands-json>
Rule: configuration dumps byte-identical and every reported value identical; only wall-clock seconds, the run id,
the build-time stdout line and the binary path in workload.json are excluded.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_rerun import PKG, TIMING_LINE, diff, sha, strip  # noqa: E402

FILES = ("configs.tsv", "workload.json", "AWS_VM_library.txt.kept", "GCP_VM_library.txt.kept", "AZURE_VM_library.txt.kept", "stdout.txt")


def read(path):
    with open(path, "rb") as f:
        return f.read()


def main(argv):
    first, rerun, out, commands = argv[1], argv[2], argv[3], json.loads(argv[4])
    a_dir, b_dir = (os.path.join(PKG, "results", "extension", r) for r in (first, rerun))
    compared, differences, hashes = [], [], {}
    wa, wb = (sorted(os.listdir(os.path.join(d, "continua"))) for d in (a_dir, b_dir))
    if wa != wb:
        differences.append(f"workload directories differ: {wa} vs {wb}")
    for w in sorted(set(wa) & set(wb)):
        for name in FILES:
            rel = f"continua/{w}/{name}"
            ba, bb = read(os.path.join(a_dir, rel)), read(os.path.join(b_dir, rel))
            hashes[rel] = {first: sha(ba), rerun: sha(bb)}
            if name == "workload.json":
                ja, jb = json.loads(ba), json.loads(bb)
                ja["cmd"], jb["cmd"] = ja["cmd"][1:], jb["cmd"][1:]
                compared.append(rel + " (workload, arguments and binary hash)")
                if ja != jb:
                    differences.append(f"{rel}: workload, arguments or binary hash differ")
            elif name == "stdout.txt":
                compared.append(rel + " (every line except the continuum build time)")
                la = [l for l in ba.decode().splitlines() if not TIMING_LINE.match(l)]
                lb = [l for l in bb.decode().splitlines() if not TIMING_LINE.match(l)]
                if la != lb:
                    differences.append(f"{rel}: differs outside the timing line")
            else:
                compared.append(rel + " (bytes)")
                if ba != bb:
                    differences.append(f"{rel}: bytes differ")
    ja, jb = (json.loads(read(os.path.join(d, "summary.json"))) for d in (a_dir, b_dir))
    compared.append("summary.json (every field except seconds and run_id)")
    differences += diff(strip(ja), strip(jb))
    pa, pb = ([strip(json.loads(l)) for l in read(os.path.join(d, "progress.jsonl")).decode().splitlines() if l.strip()] for d in (a_dir, b_dir))
    compared.append("progress.jsonl (every field except seconds)")
    differences += diff(pa, pb, "progress")
    record = {
        "label": "clean rerun",
        "amendment": "AMENDMENT-1.md",
        "environment": "fresh venv built by uv sync --frozen --no-cache with UV_NO_CACHE=1 into private/amend1-venv (numpy and pytest downloaded again); "
                       "python -B with PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX; env -i with PATH and HOME only; new run directory in place",
        "first_run": f"results/extension/{first}",
        "rerun": f"results/extension/{rerun}",
        "commands": commands,
        "compared": compared,
        "excluded_fields": ["summary.seconds", "summary.run_id", "progress.seconds", "stdout 'Continuum built in N second.' line", "workload.json cmd[0] path (same sealed binary, hash compared)"],
        "tolerances": {"configuration dumps": "byte-identical", "every reported value": "identical (exact equality)", "rule source": "AMENDMENT-1.md, Rerun tolerance"},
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
