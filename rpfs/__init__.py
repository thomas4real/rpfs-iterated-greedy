"""Cyclic reentrant permutation flow shop (RPFS): the four permutation types of
Segal et al. (2026), classic constructive heuristics, iterated greedy (IG) for
PP / LPP / JPP / PA, and an exact CP-SAT model."""
from .core import cmax, tile, classify, lower_bound, sequence_labels
from .constructive import palmer_pp, neh_pp, neh_pa
from .ig import iterated_greedy
from .ig_jpp import iterated_greedy_jpp

TYPES = ("PP", "LPP", "JPP", "PA")


def solve_ig(p, typ, time_limit, seed=0, d=4, tp=0.4):
    """Run IG for one type. Returns (sequence, makespan, iterations)."""
    if typ == "JPP":
        return iterated_greedy_jpp(p, time_limit, d=d, tp=tp, seed=seed)
    return iterated_greedy(p, typ, time_limit, d=d, tp=tp, seed=seed)
