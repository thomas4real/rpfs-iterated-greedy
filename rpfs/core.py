"""Core definitions.

An instance is an integer array ``p`` of shape (n, l, m):
``p[j, k, q]`` is the processing time of job ``j`` on machine ``q`` in level ``k``.
The reentrant pattern is cyclic: every job visits M1..Mm, l times.

A schedule of any permutation type is a single sub-job sequence used on every
machine. It is stored as an array of job ids of length n*l: the k-th occurrence
of job j is its level-k sub-job, so level precedence always holds.

Types (Segal et al., 2026):
  PP  - no job passing, no level passing   (same job order in every level, levels in blocks)
  LPP - job passing allowed, no level passing (levels in blocks, any order inside a block)
  JPP - level passing allowed, no job passing (same job order in every level, levels may interleave)
  PA  - both allowed (any sequence)
"""
import numpy as np
from numba import njit


@njit(cache=True)
def cmax(seq, p):
    """Makespan of a sub-job sequence (job-id array) used on all machines."""
    n, l, m = p.shape
    cnt = np.zeros(n, np.int64)
    done = np.zeros(n, np.int64)
    mc = np.zeros(m, np.int64)
    for j in seq:
        k = cnt[j]
        t = done[j]
        for q in range(m):
            st = mc[q] if mc[q] > t else t
            t = st + p[j, k, q]
            mc[q] = t
        done[j] = t
        cnt[j] = k + 1
    return mc[m - 1]


@njit(cache=True)
def tile(sig, l):
    """PP schedule: the job order ``sig`` repeated in every level."""
    n = sig.shape[0]
    out = np.empty(n * l, np.int64)
    for k in range(l):
        out[k * n:(k + 1) * n] = sig
    return out


@njit(cache=True)
def insert_at(arr, x, pos):
    out = np.empty(arr.shape[0] + 1, np.int64)
    out[:pos] = arr[:pos]
    out[pos] = x
    out[pos + 1:] = arr[pos:]
    return out


@njit(cache=True)
def remove_at(arr, pos):
    out = np.empty(arr.shape[0] - 1, np.int64)
    out[:pos] = arr[:pos]
    out[pos:] = arr[pos + 1:]
    return out


@njit(cache=True)
def best_insert(part, job, lo, hi, p):
    """Best position in [lo, hi] to insert ``job`` into a partial sequence."""
    L = part.shape[0]
    buf = np.empty(L + 1, np.int64)
    best, bpos = 1 << 60, lo
    for pos in range(lo, hi + 1):
        buf[:pos] = part[:pos]
        buf[pos] = job
        buf[pos + 1:] = part[pos:]
        c = cmax(buf, p)
        if c < best:
            best, bpos = c, pos
    return bpos, best


@njit(cache=True)
def best_insert_pp(sig, job, p):
    """Best position to insert ``job`` into a PP job order (evaluated over all levels)."""
    L = sig.shape[0]
    buf = np.empty(L + 1, np.int64)
    best, bpos = 1 << 60, 0
    for pos in range(L + 1):
        buf[:pos] = sig[:pos]
        buf[pos] = job
        buf[pos + 1:] = sig[pos:]
        c = cmax(tile(buf, p.shape[1]), p)
        if c < best:
            best, bpos = c, pos
    return bpos, best


def classify(seq, n, l):
    """Which of the four types a full sequence belongs to."""
    cnt = [0] * n
    lev = []
    for j in seq:
        lev.append(cnt[j]); cnt[j] += 1
    orders = [[j for j, k in zip(seq, lev) if k == lv] for lv in range(l)]
    same_order = all(o == orders[0] for o in orders)
    blocks = lev == sorted(lev)
    return {"PP": same_order and blocks, "LPP": blocks, "JPP": same_order, "PA": True}


def lower_bound(p):
    """Simple lower bound valid for every schedule (permutation or not):
    max(longest job, max over machines of load + shortest head + shortest tail)."""
    n, l, m = p.shape
    best = int(p.sum((1, 2)).max())
    for q in range(m):
        head = min(int(p[j, 0, :q].sum()) for j in range(n))
        tail = min(int(p[j, l - 1, q + 1:].sum()) for j in range(n))
        best = max(best, int(p[:, :, q].sum()) + head + tail)
    return best


def sequence_labels(seq):
    """Human-readable labels, e.g. [0, 1, 0] -> ['J1-L1', 'J2-L1', 'J1-L2']."""
    cnt = {}
    out = []
    for j in seq:
        j = int(j)
        cnt[j] = cnt.get(j, 0) + 1
        out.append(f"J{j + 1}-L{cnt[j]}")
    return out
