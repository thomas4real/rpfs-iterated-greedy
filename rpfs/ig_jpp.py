"""Iterated greedy for the JPP type.
A JPP schedule = job order sigma (same in every level) + interleaving pattern T.
T is a sequence of ranks (0..n-1), each rank appearing l times; the sub-job sequence is sigma[T].
JPP validity (k-th occurrences of every level follow sigma)  <=>  in every prefix of T, count[r] >= count[r+1].
Moves: (a) reinsert a job in sigma (pattern fixed);  (b) move one entry of T (keep validity).
"""
import time
import numpy as np
from numba import njit
from .core import cmax
from .constructive import neh_pp_order


@njit(cache=True)
def seq_of(sig, T):
    out = np.empty(T.shape[0], np.int64)
    for i in range(T.shape[0]):
        out[i] = sig[T[i]]
    return out


@njit(cache=True)
def valid(T, n):
    cnt = np.zeros(n, np.int64)
    for i in range(T.shape[0]):
        r = T[i]; cnt[r] += 1
        if r > 0 and cnt[r] > cnt[r - 1]:
            return False
    return True


@njit(cache=True)
def sigma_best_reinsert(sig, idx, T, p):
    """take job at sig[idx] out and put it at the best position; returns new sigma, cost"""
    n = sig.shape[0]; j = sig[idx]
    rest = np.empty(n - 1, np.int64); rest[:idx] = sig[:idx]; rest[idx:] = sig[idx + 1:]
    best = 1 << 60; bs = sig.copy(); cand = np.empty(n, np.int64)
    for pos in range(n):
        cand[:pos] = rest[:pos]; cand[pos] = j; cand[pos + 1:] = rest[pos:]
        c = cmax(seq_of(cand, T), p)
        if c < best:
            best = c; bs = cand.copy()
    return bs, best


@njit(cache=True)
def pattern_best_move(sig, T, idx, n, p):
    """move entry T[idx] to the best valid position"""
    L = T.shape[0]; r = T[idx]
    rest = np.empty(L - 1, np.int64); rest[:idx] = T[:idx]; rest[idx:] = T[idx + 1:]
    best = 1 << 60; bT = T.copy(); cand = np.empty(L, np.int64)
    for pos in range(L):
        cand[:pos] = rest[:pos]; cand[pos] = r; cand[pos + 1:] = rest[pos:]
        if not valid(cand, n):
            continue
        c = cmax(seq_of(sig, cand), p)
        if c < best:
            best = c; bT = cand.copy()
    return bT, best


def iterated_greedy_jpp(p, time_limit, d=4, tp=0.4, seed=0):
    """IG for JPP. Destruction differs from the original IG: d random jobs are moved to
    random places in sigma and d pattern entries are re-placed greedily, then sigma is
    rebuilt greedily (sigma needs every job present, so jobs cannot simply be removed)."""
    rng = np.random.default_rng(seed)
    n, l, m = p.shape
    T0 = np.tile(np.arange(n, dtype=np.int64), l)          # PP pattern
    sig = np.asarray(neh_pp_order(p), np.int64); T = T0.copy()
    cost = lambda s, t: int(cmax(seq_of(s, t), p))
    Temp = tp * p.sum() / (n * l * m * 10)

    def local_search(s, t):
        c0 = cost(s, t); improved = True
        while improved:
            improved = False
            for i in rng.permutation(n):
                s2, c = sigma_best_reinsert(s, int(i), t, p)
                if c < c0: s, c0, improved = s2, int(c), True
            for i in rng.permutation(t.shape[0]):
                t2, c = pattern_best_move(s, t, int(i), n, p)
                if c < c0: t, c0, improved = t2, int(c), True
        return s, t, c0

    sig, T, cc = local_search(sig, T)
    best = (sig.copy(), T.copy(), cc)
    t0 = time.time(); it = 0
    while time.time() - t0 < time_limit:
        it += 1
        s, t = sig.copy(), T.copy()
        # destruction + greedy reconstruction: d random jobs (sigma) and d random pattern entries are re-placed greedily
        for i in rng.choice(n, size=min(d, n), replace=False):
            pos = int(np.where(s == sig[i])[0][0])
            j = s[pos]; rest = np.delete(s, pos)
            k = int(rng.integers(0, n)); s = np.insert(rest, k, j)        # random displacement (destroy)
        for i in rng.choice(t.shape[0], size=min(d, t.shape[0]), replace=False):
            t, _ = pattern_best_move(s, t, int(i), n, p)                  # greedy repair of the pattern
        for i in range(n):                                                # greedy rebuild of sigma
            s, _ = sigma_best_reinsert(s, i, t, p)
        s, t, c = local_search(s, t)
        if c < cc or rng.random() <= np.exp(-(c - cc) / Temp):
            sig, T, cc = s, t, c
            if c < best[2]:
                best = (s.copy(), t.copy(), c)
    return seq_of(best[0], best[1]), best[2], it
