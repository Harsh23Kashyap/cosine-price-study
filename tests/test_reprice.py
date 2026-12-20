import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import reprice as rp  # noqa: E402


def toy():
    # three AWS configurations: r5d.large x1, r5d.large x2, r5d.xlarge x1
    vm = [0, 0, 1]
    count = [1, 2, 1]
    storage = [100.0, 100.0, 100.0]
    cost = [100 + 720 * 0.091, 100 + 2 * 720 * 0.091, 100 + 720 * 0.182]
    latency = [10.0, 4.0, 3.0]
    return rp.Continuum([0, 0, 0], vm, count, storage, cost, latency, ["LSM", "LSM", "B-Tree"])


def test_cost_rebuild_matches_dump():
    assert rp.check_dump_costs(toy()) < 1e-12


def test_select_fastest_that_fits():
    c = toy()
    costs = c.costs(rp.BASE_RATES)
    sel = c.select(costs, np.array([50.0, 170.0, 232.0, 240.0]))
    assert sel.tolist() == [-1, 0, 2, 2]


def test_tie_goes_to_cheaper():
    c = rp.Continuum([0, 0], [0, 1], [2, 1], [0.0, 0.0], [131.04, 131.04 + 1], [5.0, 5.0], ["x", "y"])
    assert c.select(c.costs(rp.BASE_RATES), np.array([1000.0])).tolist() == [0]


def test_material_change_and_overrun():
    c = toy()
    budgets = np.array([232.0])
    base = c.select(c.costs(rp.BASE_RATES), budgets)
    assert base.tolist() == [2]
    m = np.ones(len(rp.VM_KEYS))
    m[1] = 1.15  # r5d.xlarge 15% dearer: 100 + 720 * 0.2093 = 250.7 > 232
    costs = c.costs(rp.BASE_RATES * m)
    new = c.select(costs, budgets)
    assert new.tolist() == [1]
    r = rp.compare(c, base, new, costs, budgets)
    assert r["changed"].all() and r["overrun"].all()
    assert r["material"].all()  # 4.0 vs 3.0 is a 33% latency difference
    assert r["class_switch"].all() and not r["provider_switch"].any()


def test_small_change_is_not_material():
    c = rp.Continuum([0, 0], [0, 1], [1, 1], [0.0, 0.0], [65.52, 131.04], [1.00, 0.97], ["a", "a"])
    budgets = np.array([131.04])
    base = c.select(c.costs(rp.BASE_RATES), budgets)
    m = np.ones(len(rp.VM_KEYS))
    m[1] = 1.01
    costs = c.costs(rp.BASE_RATES * m)
    r = rp.compare(c, base, c.select(costs, budgets), costs, budgets)
    assert r["changed"].all() and not r["material"].any()


def test_multipliers_bounds_and_seed():
    a = rp.uniform_multipliers(np.random.Generator(np.random.PCG64(1)), 1000, 0.15)
    b = rp.uniform_multipliers(np.random.Generator(np.random.PCG64(1)), 1000, 0.15)
    assert a.shape == (1000, 20) and a.min() >= 0.85 and a.max() <= 1.15
    assert np.array_equal(a, b)


def test_cluster_bootstrap_brackets_mean():
    lo, hi = rp.cluster_bootstrap([0.1, 0.2, 0.3, 0.4], np.random.Generator(np.random.PCG64(0)), 2000)
    assert lo <= 0.25 <= hi and 0.1 <= lo and hi <= 0.4


def test_load_dump_rejects_mixed_cluster(tmp_path):
    p = tmp_path / "configs.tsv"
    p.write_text("0\t1,1,0,0,0,0\t48.0\t10\t400\t5\t1\tLSM\t2\t1\t1\t1.0\n")
    with pytest.raises(ValueError):
        rp.load_dump(str(p))


def test_write_json_new_refuses_overwrite(tmp_path):
    p = str(tmp_path / "out" / "x.json")
    rp.write_json_new(p, {"a": 1})
    with pytest.raises(FileExistsError):
        rp.write_json_new(p, {"a": 2})


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    import run_extension as rx
    assert rx.seal_problems(str(tmp_path)) == ["no seal (results/freeze.json)"]
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("one")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"f.txt": "0" * 64}}))
    assert rx.seal_problems(str(tmp_path)) == ["changed: f.txt"]


def test_verdict_rules():
    import run_extension as rx
    assert rx.verdict(0.01, 0.0, 0.04) == "supports the report sentence"
    assert rx.verdict(0.30, 0.12, 0.5) == "contradicts the report sentence"
    assert rx.verdict(0.08, 0.03, 0.12) == "inconclusive"


def test_relative_multipliers():
    m = rp.relative_multipliers({("AWS", "r5d.large"): 0.16}, {("AWS", "r5d.large"): 0.144})
    assert m[0] == pytest.approx(0.16 / 0.144) and (m[1:] == 1).all()


def test_runner_workload_mixes_sum_to_100():
    import cosine_run
    import run_extension as rx
    for mix in rx.COHORT.values():
        cosine_run.argv_for(dict(mix, N=rx.N_ENTRIES))
