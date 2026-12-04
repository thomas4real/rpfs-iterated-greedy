"""Minimal usage: solve Example 1 of Segal et al. (2026) with every method."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rpfs import palmer_pp, neh_pp, neh_pa, solve_ig, sequence_labels, TYPES
from rpfs.instances import paper_examples

p = paper_examples()["Example 1 (3x3x2)"]          # shape (jobs, levels, machines)
print("Palmer-PP", palmer_pp(p)[1], "| NEH-PP", neh_pp(p)[1], "| NEH-PA", neh_pa(p)[1])
for t in TYPES:
    seq, cmax, iters = solve_ig(p, t, time_limit=0.5)
    print(f"IG-{t:3}  Cmax={cmax}  sequence: {' '.join(sequence_labels(seq))}")
