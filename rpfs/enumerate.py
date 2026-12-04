"""Exhaustive search over all sequences of a small instance (used for checks)."""
import itertools
import numpy as np
from .core import cmax, classify


def all_sequences(n, l):
    out = []

    def rec(cnt, seq):
        if len(seq) == n * l:
            out.append(tuple(seq)); return
        for j in range(n):
            if cnt[j] < l:
                cnt[j] += 1; seq.append(j); rec(cnt, seq); seq.pop(); cnt[j] -= 1
    rec([0] * n, [])
    return out


def optimum_per_type(p):
    n, l, m = p.shape
    best = {t: None for t in ("PP", "LPP", "JPP", "PA")}
    for s in all_sequences(n, l):
        c = int(cmax(np.array(s, np.int64), p))
        cl = classify(list(s), n, l)
        for t in best:
            if cl[t] and (best[t] is None or c < best[t]):
                best[t] = c
    return best


def optimum_nonpermutation(p):
    """Brute force over one sequence per machine (tiny instances only)."""
    n, l, m = p.shape
    seqs = all_sequences(n, l)
    best = None
    for orders in itertools.product(seqs, repeat=m):
        c = _eval_np(orders, p)
        if c is not None and (best is None or c < best):
            best = c
    return best


def _eval_np(orders, p):
    n, l, m = p.shape
    preds = {}
    for j in range(n):
        route = [(j, k, q) for k in range(l) for q in range(m)]
        for a, b in zip(route, route[1:]):
            preds.setdefault(b, []).append(a)
    for q in range(m):
        cnt = [0] * n
        prev = None
        for j in orders[q]:
            node = (j, cnt[j], q); cnt[j] += 1
            if prev is not None:
                preds.setdefault(node, []).append(prev)
            prev = node
    C, state = {}, {}

    def f(v):
        if v in C:
            return C[v]
        if state.get(v) == 1:
            raise ValueError
        state[v] = 1
        s = max((f(u) for u in preds.get(v, [])), default=0)
        C[v] = s + int(p[v[0], v[1], v[2]])
        return C[v]
    try:
        return max(f((j, k, q)) for j in range(n) for k in range(l) for q in range(m))
    except ValueError:
        return None
