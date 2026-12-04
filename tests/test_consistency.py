"""Checks: exhaustive search, CP-SAT and IG agree; paper's example optima are reproduced.
Run: python -m pytest -q   (or python tests/test_consistency.py)"""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from rpfs import solve_ig, classify, TYPES
from rpfs.enumerate import optimum_per_type
from rpfs.instances import paper_examples
from rpfs.cpsat_model import solve

PAPER = {"Example 1 (3x3x2)": {"PP": 38, "LPP": 38, "JPP": 36, "PA": 36},
         "Example 2 (2x2x2)": {"PA": 204, "LPP": 204},
         "Example 3 (3x2x2)": {"PA": 304, "JPP": 304},
         "Example 4 (3x2x2)": {"PA": 505}}


def test_paper_examples():
    for name, p in paper_examples().items():
        opt = optimum_per_type(p)
        for t, v in PAPER[name].items():
            assert opt[t] == v, (name, t, opt[t], v)
        for t in TYPES:
            seq, c, _ = solve_ig(p, t, 0.3)
            assert c == opt[t], (name, t, c, opt[t])
            assert classify([int(x) for x in seq], p.shape[0], p.shape[1])[t]


def test_cpsat_matches_enumeration():
    rnd = random.Random(7)
    for _ in range(10):
        n, m, l = rnd.choice([(3, 3, 2), (2, 3, 3), (2, 4, 2)])
        p = np.array([[[rnd.randint(1, 19) for _ in range(m)] for _ in range(l)] for _ in range(n)], np.int64)
        opt = optimum_per_type(p)
        for t in TYPES:
            assert solve(p.tolist(), n, m, l, t, tlim=30)[0] == opt[t]



def test_taillard_regenerated():
    from rpfs.instances import TAILLARD_SEEDS, TAILLARD_BKS, taillard_rpfs
    p = taillard_rpfs(TAILLARD_SEEDS["20x5"][0], 20, 5, 1)   # ta001 as an ordinary flow shop
    assert int(p[0, 0, 0]) == 54
    _, c, _ = solve_ig(p, "PP", 2.0)
    assert c == TAILLARD_BKS["20x5"][0]


if __name__ == "__main__":
    test_paper_examples(); test_cpsat_matches_enumeration(); test_taillard_regenerated(); print("all checks passed")
