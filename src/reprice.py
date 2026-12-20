"""Re-price a dumped Cosine continuum and re-select the configuration at each budget.

In the released code a configuration's latency does not depend on price; its monthly cost is
storage + sum(count * 720 * hourly rate). So a price change only moves costs, and the choice at a
budget is the fastest configuration whose cost fits.
"""
import csv
import json
import os

import numpy as np

HOURS_PER_MONTH = 24 * 30
PROVIDERS = ("AWS", "GCP", "AZURE")
VM_NAMES = (
    ("r5d.large", "r5d.xlarge", "r5d.2xlarge", "r5d.4xlarge", "r5d.12xlarge", "r5d.24xlarge"),
    ("n1-highmem-2", "n1-highmem-4", "n1-highmem-8", "n1-highmem-16", "n1-highmem-32", "n1-highmem-64", "n1-highmem-96"),
    ("E2 v3", "E4 v3", "E8 v3", "E16 v3", "E20 v3", "E32 v3", "E64 v3"),
)
# Hourly rates hard-coded in the released VM_library.c (technical report Table 2).
RATES_2021 = (
    (0.091, 0.182, 0.364, 0.727, 2.181, 4.362),
    (0.0745, 0.1491, 0.2981, 0.5962, 1.1924, 2.3849, 3.5773),
    (0.0782, 0.1564, 0.3128, 0.6256, 0.7409, 1.2512, 2.5024),
)
VM_KEYS = tuple((p, n) for p, names in zip(PROVIDERS, VM_NAMES) for n in names)
BASE_RATES = np.array([r for rates in RATES_2021 for r in rates])
BUDGETS = np.arange(5000.0, 100001.0, 5000.0)
MATERIAL = 0.05


class Continuum:
    """All evaluated configurations of one workload: one homogeneous cluster per row."""

    def __init__(self, provider, vm, count, storage_cost, cost, latency, design):
        self.provider = np.asarray(provider)
        self.vm = np.asarray(vm)  # global index into VM_KEYS
        self.count = np.asarray(count)
        self.storage_cost = np.asarray(storage_cost, dtype=float)
        self.cost = np.asarray(cost, dtype=float)
        self.latency = np.asarray(latency, dtype=float)
        self.design = list(design)
        self.n = len(self.latency)
        self.order = np.lexsort((self.count, self.vm, self.cost, self.latency))

    def costs(self, rates):
        """Monthly cost of every configuration under hourly rates (one per VM_KEYS entry)."""
        return self.storage_cost + self.count * HOURS_PER_MONTH * np.asarray(rates)[self.vm]

    def select(self, costs, budgets=BUDGETS):
        """Index of the chosen configuration per budget, or -1 when nothing fits.

        Fastest first; ties go to the cheaper configuration, then the lower VM index and count.
        """
        ranked = self.order
        fits = costs[ranked][None, :] <= budgets[:, None]
        first = fits.argmax(axis=1)
        chosen = ranked[first]
        return np.where(fits.any(axis=1), chosen, -1)


def load_dump(path):
    """Parse configs.tsv written by the instrumented binary."""
    offsets = np.cumsum([0] + [len(n) for n in VM_NAMES])
    provider, vm, count, storage, cost, latency, design = [], [], [], [], [], [], []
    with open(path) as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            p = int(parts[0])
            arr = [int(x) for x in parts[1].split(",")]
            nonzero = [i for i, x in enumerate(arr) if x]
            if len(nonzero) != 1:
                raise ValueError(f"expected a homogeneous cluster, got {parts[1]}")
            i = nonzero[0]
            provider.append(p)
            vm.append(offsets[p] + i)
            count.append(arr[i])
            storage.append(float(parts[3]))
            cost.append(float(parts[4]))
            latency.append(float(parts[5]))
            design.append(parts[7] if len(parts) > 7 else "")
    return Continuum(provider, vm, count, storage, cost, latency, design)


def check_dump_costs(c, tol=1e-6):
    """The dumped cost must equal storage + count * 720 * 2021 rate; returns the worst relative error."""
    rebuilt = c.costs(BASE_RATES)
    rel = np.abs(rebuilt - c.cost) / np.maximum(c.cost, 1e-12)
    return float(rel.max())


def compare(c, base_choice, new_choice, new_costs, budgets=BUDGETS, material=MATERIAL):
    """Per-budget outcome of re-running the search at new prices against keeping the 2021 choice."""
    valid = (base_choice >= 0) & (new_choice >= 0)
    b = np.where(valid, base_choice, 0)
    n = np.where(valid, new_choice, 0)
    lat0, lat1 = c.latency[b], c.latency[n]
    changed = valid & (b != n)
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = np.where(lat0 > 0, np.abs(lat1 - lat0) / lat0, np.where(lat1 > 0, np.inf, 0.0))
    material_change = changed & (rel > material)
    overrun = valid & (new_costs[b] > budgets)
    overrun_frac = np.where(overrun, new_costs[b] / budgets - 1.0, 0.0)
    gain = np.where(valid & ~overrun & (lat0 > 0), 1.0 - lat1 / np.where(lat0 > 0, lat0, 1.0), 0.0)
    return {
        "valid": valid, "changed": changed, "material": material_change,
        "provider_switch": valid & (c.provider[b] != c.provider[n]),
        "vm_switch": valid & (c.vm[b] != c.vm[n]),
        "class_switch": valid & np.array([c.design[i] != c.design[j] for i, j in zip(b, n)]),
        "overrun": overrun, "overrun_frac": overrun_frac, "rerun_gain": gain, "rel_latency_diff": np.where(valid, rel, 0.0),
    }


def uniform_multipliers(rng, draws, spread=0.15, k=len(VM_KEYS)):
    """Independent per-VM-type price multipliers in [1 - spread, 1 + spread]."""
    return rng.uniform(1.0 - spread, 1.0 + spread, size=(draws, k))


def monte_carlo(c, multipliers, budgets=BUDGETS, material=MATERIAL):
    """Material, changed and overrun indicators, shape (draws, budgets)."""
    base = c.select(c.costs(BASE_RATES), budgets)
    out = {k: np.zeros((len(multipliers), len(budgets)), dtype=bool) for k in ("valid", "changed", "material", "provider_switch", "class_switch", "overrun")}
    out["overrun_frac"] = np.zeros((len(multipliers), len(budgets)))
    out["rerun_gain"] = np.zeros((len(multipliers), len(budgets)))
    for d, m in enumerate(multipliers):
        costs = c.costs(BASE_RATES * m)
        new = c.select(costs, budgets)
        r = compare(c, base, new, costs, budgets, material)
        for k in out:
            out[k][d] = r[k]
    return base, out


def cluster_bootstrap(per_cluster_rates, rng, resamples=10000):
    """Percentile 95% interval of the mean over clusters, resampling clusters with replacement."""
    x = np.asarray(per_cluster_rates, dtype=float)
    idx = rng.integers(0, len(x), size=(resamples, len(x)))
    means = x[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def write_json_new(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "x") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")


def load_price_table(path):
    """data/prices-2026.csv: scenario, provider, vm, hourly_usd."""
    table = {}
    with open(path) as f:
        for row in csv.DictReader(f):
            table.setdefault(row["scenario"], {})[(row["provider"], row["vm"])] = float(row["hourly_usd"])
    return table


def relative_multipliers(region_prices, reference_prices):
    """Per-VM multiplier of one region against the reference region; 1.0 where either is missing."""
    m = np.ones(len(VM_KEYS))
    for i, key in enumerate(VM_KEYS):
        if key in region_prices and key in reference_prices:
            m[i] = region_prices[key] / reference_prices[key]
    return m
