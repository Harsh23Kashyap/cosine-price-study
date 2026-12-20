"""Compare the clean rerun of AMENDMENT-2 with its first run by the amendment's rerun tolerance.

Usage: python validate/compare_amendment_2_rerun.py <first-run-id> <rerun-id> <output-json> <commands-json> [<environment>]
Rule (AMENDMENT-2.md "Rerun tolerance"): every reported value identical, excluding only wall-clock seconds, the run id
and the resume flag; N-check dumps byte-identical. Also excluded, as run-directory paths: the binary path in
workload.json and the working directory in each receipt; the continuum build-time line of stdout is a wall-clock value.
"""
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_rerun import PKG, TIMING_LINE, diff, sha  # noqa: E402

DROP = {"seconds", "seconds_this_attempt", "run_id", "resume", "resume_used"}


def strip(o, path=""):
    if isinstance(o, dict):
        return {k: strip(v, f"{path}.{k}") for k, v in o.items() if k not in DROP}
    if isinstance(o, list):
        return [strip(v, path) for v in o]
    return o


def read(path):
    with open(path, "rb") as f:
        return f.read()


def lines(b):
    return [l for l in b.decode().splitlines() if not TIMING_LINE.match(l)]


def main(argv):
    first, rerun, out, commands = argv[1], argv[2], argv[3], json.loads(argv[4])
    env = argv[5] if len(argv) > 5 else ""
    a_dir, b_dir = (os.path.join(PKG, "results", "extension", r) for r in (first, rerun))
    fa = sorted(os.path.relpath(os.path.join(r, f), a_dir) for r, _, fs in os.walk(a_dir) for f in fs)
    fb = sorted(os.path.relpath(os.path.join(r, f), b_dir) for r, _, fs in os.walk(b_dir) for f in fs)
    compared, differences, hashes = [], [], {}
    if fa != fb:
        differences.append(f"file lists differ: only first {sorted(set(fa) - set(fb))}, only rerun {sorted(set(fb) - set(fa))}")
    for rel in sorted(set(fa) & set(fb)):
        ba, bb = read(os.path.join(a_dir, rel)), read(os.path.join(b_dir, rel))
        hashes[rel] = {first: sha(ba), rerun: sha(bb)}
        name = os.path.basename(rel)
        if rel.endswith(".tsv") or rel.endswith(".kept"):
            compared.append(f"{rel} (bytes)")
            if ba != bb:
                differences.append(f"{rel}: bytes differ")
        elif name == "stdout.txt":
            compared.append(f"{rel} (every line except the continuum build time)")
            if lines(ba) != lines(bb):
                differences.append(f"{rel}: differs outside the timing line")
        elif name == "workload.json":
            ja, jb = json.loads(ba), json.loads(bb)
            ja["cmd"], jb["cmd"] = ja["cmd"][1:], jb["cmd"][1:]
            compared.append(f"{rel} (workload and arguments; binary path excluded)")
            differences += diff(strip(ja), strip(jb), rel)
        elif name == "receipt.json.gz":
            ja, jb = json.loads(gzip.decompress(ba)), json.loads(gzip.decompress(bb))
            for j in (ja, jb):
                j.pop("cwd", None)
                j["stdout"] = lines(j["stdout"].encode())
            compared.append(f"{rel} (every field except cwd and seconds; stdout without the timing line)")
            differences += diff(strip(ja), strip(jb), rel)
        elif name == "progress.jsonl":
            pa = [strip(json.loads(l)) for l in ba.decode().splitlines() if l.strip()]
            pb = [strip(json.loads(l)) for l in bb.decode().splitlines() if l.strip()]
            compared.append(f"{rel} (every field except seconds and the resume flag)")
            differences += diff(pa, pb, rel)
        elif name.endswith(".json"):
            compared.append(f"{rel} (every field except seconds, run id and resume flag)")
            differences += diff(strip(json.loads(ba)), strip(json.loads(bb)), rel)
        else:
            compared.append(f"{rel} (bytes)")
            if ba != bb:
                differences.append(f"{rel}: bytes differ")
    record = {
        "label": "clean rerun",
        "amendment": "AMENDMENT-2.md",
        "environment": env,
        "first_run": f"results/extension/{first}",
        "rerun": f"results/extension/{rerun}",
        "commands": commands,
        "compared": compared,
        "excluded_fields": sorted(DROP) + ["workload.json cmd[0] (binary path)", "receipt cwd", "stdout continuum build-time line"],
        "tolerances": {"values": "identical", "dumps": "byte-identical", "wall_clock": "excluded"},
        "hashes": hashes,
        "matched": not differences,
        "differences": differences,
    }
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"matched": record["matched"], "differences": differences[:10], "files_compared": len(compared)}, indent=1))
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
