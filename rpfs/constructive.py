"""Constructive heuristics of the kind used by Segal et al. (2026).

palmer_pp : Palmer (1965) slope index on the full m*l-operation route, PP type
neh_pp    : NEH (1983) greedy insertion of jobs, PP type
neh_pa    : our PA adaptation of NEH: sub-jobs ordered by level, then by
            decreasing level time, each inserted at its best feasible position
            (after the job's previous level). The paper does not publish its
            exact NEH adaptation, so this one may differ from the paper's.
"""
import numpy as np
from .core import cmax, tile, insert_at, best_insert, best_insert_pp


def palmer_pp(p):
    n, l, m = p.shape
    L = l * m
    w = np.array([2 * s - L - 1 for s in range(1, L + 1)])
    sig = np.argsort(-(p.reshape(n, L) * w).sum(1), kind="stable").astype(np.int64)
    return tile(sig, l), int(cmax(tile(sig, l), p))


def neh_pp_order(p):
    order = np.argsort(-p.sum((1, 2)), kind="stable")
    sig = np.array([order[0]], np.int64)
    for j in order[1:]:
        pos, _ = best_insert_pp(sig, int(j), p)
        sig = insert_at(sig, int(j), pos)
    return sig


def neh_pp(p):
    sig = neh_pp_order(p)
    seq = tile(sig, p.shape[1])
    return seq, int(cmax(seq, p))


def neh_pa(p):
    n, l, m = p.shape
    items = sorted((k, -int(p[j, k].sum()), j) for j in range(n) for k in range(l))
    seq = np.zeros(0, np.int64)
    for k, _, j in items:
        occ = np.where(seq == j)[0]
        lo = int(occ[-1]) + 1 if occ.size else 0
        pos, _ = best_insert(seq, j, lo, seq.shape[0], p)
        seq = insert_at(seq, j, pos)
    return seq, int(cmax(seq, p))
