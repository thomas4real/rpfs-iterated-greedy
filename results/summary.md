# Results

Run: 2026-12-04 · full mode · Python 3.13.18 · 2 CPU cores · 23.7 min

Gap = (Cmax − reference) / reference × 100%. Lower is better.

## 1. Paper examples (Segal et al. 2026)

| Example | opt PP | opt LPP | opt JPP | opt PA | opt NP | Palmer-PP | NEH-PP | NEH-PA | IG-PP | IG-LPP | IG-JPP | IG-PA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Example 1 (3x3x2) | 38 | 38 | 36 | 36 | 36 | 38 | 38 | 44 | 38 | 38 | 36 | 36 |
| Example 2 (2x2x2) | 302 | 204 | 302 | 204 | 204 | 302 | 302 | 204 | 302 | 204 | 302 | 204 |
| Example 3 (3x2x2) | 403 | 403 | 304 | 304 | 304 | 403 | 403 | 403 | 403 | 403 | 304 | 304 |
| Example 4 (3x2x2) | 603 | 603 | 603 | 505 | 505 | 603 | 603 | 603 | 603 | 603 | 603 | 505 |

opt = exhaustive search over all sequences (NP: CP-SAT). Every IG variant reaches its own type's optimum.

## 2. Small sets (paper Sect. 4.2 sizes, 80 instances, proven optima by CP-SAT)

| Method | Gap to PA optimum | Hits own-type optimum | Time (s) |
|---|---|---|---|
| Palmer-PP | 4.78% | 33/80 | 0.003 |
| NEH-PP | 2.07% | 56/80 | 0.000 |
| NEH-PA | 5.04% | 8/80 | 0.000 |
| IG-PP | 1.06% | 80/80 | 0.500 |
| IG-LPP | 0.25% | 80/80 | 0.500 |
| IG-JPP | 0.70% | 80/80 | 0.501 |
| IG-PA | 0.00% | 80/80 | 0.500 |

Optimum of each type vs PA optimum (NP negative = non-permutation is better):

| Set | PP | LPP | JPP | NP |
|---|---|---|---|---|
| 2x5x11 | 0.32% | 0.13% | 0.20% | -0.49% |
| 3x5x5 | 0.79% | 0.00% | 0.79% | -1.39% |
| 4x5x3 | 1.02% | 0.10% | 0.96% | -1.32% |
| 6x5x2 | 2.09% | 0.79% | 0.85% | -0.84% |

Non-permutation beats the best permutation schedule in 47/80 instances. All CP-SAT results proven optimal: True.

## 3. Medium sets (paper Sect. 6 scale)

Reference = best solution found by any method; LB = simple lower bound valid for every schedule.

| Method | 10x5x5 gap best | 10x5x5 gap LB | 10x5x5 best | 20x5x5 gap best | 20x5x5 gap LB | 20x5x5 best |
|---|---|---|---|---|---|---|
| Palmer-PP | 12.25% | 14.50% | 0/10 | 9.60% | 10.11% | 0/10 |
| NEH-PP | 7.55% | 9.70% | 0/10 | 6.40% | 6.90% | 0/10 |
| NEH-PA | 7.42% | 9.56% | 0/10 | 3.53% | 4.02% | 0/10 |
| IG-PP | 5.84% | 7.95% | 0/10 | 4.50% | 4.99% | 0/10 |
| IG-LPP | 3.70% | 5.77% | 1/10 | 3.34% | 3.82% | 0/10 |
| IG-JPP | 1.65% | 3.67% | 1/10 | 1.21% | 1.68% | 1/10 |
| IG-PA | 0.00% | 1.99% | 10/10 | 0.00% | 0.46% | 10/10 |

IG time limit = n·m·l × 10 ms.

## 4. Large sets (n = 80, paper Sect. 6.2 scale)

Reference = best solution found by any method; LB = simple lower bound valid for every schedule.

| Method | 80x5x2 gap best | 80x5x2 gap LB | 80x5x2 best | 80x5x5 gap best | 80x5x5 gap LB | 80x5x5 best |
|---|---|---|---|---|---|---|
| Palmer-PP | 6.55% | 6.68% | 0/5 | 5.31% | 5.45% | 0/5 |
| NEH-PP | 2.06% | 2.18% | 0/5 | 3.32% | 3.45% | 0/5 |
| NEH-PA | 1.08% | 1.20% | 0/5 | 1.19% | 1.32% | 0/5 |
| IG-PP | 1.45% | 1.57% | 1/5 | 2.45% | 2.58% | 0/5 |
| IG-LPP | 1.26% | 1.38% | 1/5 | 2.28% | 2.41% | 1/5 |
| IG-JPP | 0.01% | 0.13% | 4/5 | 0.97% | 1.10% | 1/5 |
| IG-PA | 0.00% | 0.12% | 5/5 | 0.00% | 0.13% | 5/5 |

IG time limit = n·m·l × 10 ms.

## 5. Taillard ta011–ta020 read as 20×5×2 RPFS

LB = max(simple bound, CP-SAT non-permutation bound).

| Method | Gap to LB | Equal to LB (proven optimal) |
|---|---|---|
| Palmer-PP | 13.20% | 0/10 |
| NEH-PP | 5.87% | 0/10 |
| NEH-PA | 2.22% | 1/10 |
| IG-PP | 2.15% | 1/10 |
| IG-LPP | 0.77% | 6/10 |
| IG-JPP | 0.22% | 5/10 |
| IG-PA | 0.11% | 8/10 |
