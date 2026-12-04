"""Iterated greedy (Ruiz & Stuetzle, 2007) for the PP, LPP and PA types.

Each iteration: destruction (remove d random elements), greedy reconstruction
(reinsert each at the position that minimises Cmax), insertion local search,
and a constant-temperature acceptance rule T = tp * sum(p) / (n*m*l*10).

Elements and allowed positions per type:
  PP  - jobs of the order sigma; the order is used in every level
  LPP - sub-jobs; a sub-job may only return to its own level block
  PA  - sub-jobs (job-id occurrences); any position is feasible
The best solution found is kept, so the result is never worse than the start.
"""
import time
import numpy as np
from .core import cmax, tile, insert_at, remove_at, best_insert, best_insert_pp
from .constructive import neh_pp_order, neh_pa


def iterated_greedy(p, typ, time_limit, d=4, tp=0.4, seed=0):
    if typ not in ("PP", "LPP", "PA"):
        raise ValueError("use iterated_greedy_jpp for JPP")
    rng = np.random.default_rng(seed)
    n, l, m = p.shape
    temp = tp * p.sum() / (n * l * m * 10)
    sig0 = neh_pp_order(p)

    if typ == "PP":
        cur = sig0
        cost = lambda s: int(cmax(tile(s, l), p))
    else:
        cur = tile(sig0, l)                      # NEH-PP schedule is feasible for LPP and PA
        if typ == "PA":
            s1, c1 = neh_pa(p)
            if c1 < cmax(cur, p):
                cur = s1
        cost = lambda s: int(cmax(s, p))

    def best_pos(seq, j, blk):
        """best reinsertion position of element j (blk = level block for LPP)"""
        if typ == "PP":
            return best_insert_pp(seq, j, p)
        if typ == "LPP":
            lo = blk * n
            return best_insert(seq, j, lo, lo + n - 1, p)
        return best_insert(seq, j, 0, seq.shape[0], p)

    def local_search(seq):
        c0 = cost(seq)
        improved = True
        while improved:
            improved = False
            for idx in rng.permutation(seq.shape[0]):
                j = int(seq[idx])
                part = remove_at(seq, idx)
                pos, c = best_pos(part, j, idx // n)
                if c < c0:
                    seq, c0, improved = insert_at(part, j, pos), int(c), True
        return seq, c0

    def destroy_rebuild(seq):
        L = seq.shape[0]
        idxs = sorted(rng.choice(L, size=min(d, L - 1), replace=False), reverse=True)
        removed = []
        left = [n] * l                            # LPP: current size of each level block
        for idx in idxs:
            blk = int(idx // n) if typ == "LPP" else 0
            removed.append((int(seq[idx]), blk))
            if typ == "LPP":
                left[blk] -= 1
            seq = remove_at(seq, idx)
        rng.shuffle(removed)
        for j, blk in removed:
            if typ == "PP":
                pos, _ = best_insert_pp(seq, j, p)
            elif typ == "LPP":
                lo = sum(left[:blk])
                pos, _ = best_insert(seq, j, lo, lo + left[blk], p)
                left[blk] += 1
            else:
                pos, _ = best_insert(seq, j, 0, seq.shape[0], p)
            seq = insert_at(seq, j, pos)
        return seq

    cur, cc = local_search(cur)
    best, bc = cur.copy(), cc
    t0, it = time.time(), 0
    while time.time() - t0 < time_limit:
        it += 1
        seq, c = local_search(destroy_rebuild(cur.copy()))
        if c < cc or rng.random() <= np.exp(-(c - cc) / temp):
            cur, cc = seq, c
            if c < bc:
                best, bc = seq.copy(), c
    out = tile(best, l) if typ == "PP" else best
    return out, bc, it
