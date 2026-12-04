# rpfs-iterated-greedy

Iterated greedy (IG) for the four **reentrant permutation flow shop** types defined by
Segal, Grinshpoun, Ilani & Shufan (2026), *Reentrant permutation flow shop problems: definitions and heuristics*,
Journal of Scheduling, [doi:10.1007/s10951-026-00873-4](https://doi.org/10.1007/s10951-026-00873-4).

The paper solves larger instances only with one-pass constructive heuristics (Palmer, CDS, NEH, NEH-D) and
concludes that the PP versions work best. This repository extends that study: it applies iterated greedy
(Ruiz & Stützle, 2007), built on the same NEH greedy insertion, to all four types, and checks the results
against proven optima from an exact CP-SAT model.

This is an independent implementation. It is not the authors' code, and the test instances are generated
here (same sizes and U[1,19] processing times as the paper), not the paper's original instances.

## The four types (cyclic reentrance, makespan)

| Type | Job passing (order may change between levels) | Level passing (levels may interleave) |
|---|---|---|
| PP  | no  | no  |
| LPP | yes | no  |
| JPP | no  | yes |
| PA  | yes | yes |

PP ⊂ LPP, JPP ⊂ PA. All four are permutation schedules: one sub-job sequence is used on every machine.
`NP` in the results means non-permutation schedules (each machine has its own sequence).

## What is implemented

| Module | Contents |
|---|---|
| `rpfs/core.py` | makespan evaluation (Numba), type check, a lower bound valid for every schedule |
| `rpfs/constructive.py` | Palmer-PP, NEH-PP, and NEH-PA (our PA adaptation of NEH) |
| `rpfs/ig.py` | IG for PP, LPP and PA |
| `rpfs/ig_jpp.py` | IG for JPP (job order σ + interleaving pattern T) |
| `rpfs/cpsat_model.py` | one CP-SAT model for PP, LPP, JPP, PA and NP |
| `rpfs/enumerate.py` | exhaustive search for small instances (used in tests) |
| `rpfs/instances.py` | paper Examples 1–4, seeded random instances, Taillard (1993) instances |

### How IG is adapted to each type

IG repeats: remove d elements (destruction) → reinsert each at the position with the lowest makespan
(greedy reconstruction) → insertion local search → accept with a constant-temperature rule. The best solution
is kept, so IG never returns anything worse than its NEH start.

| Type | Solution | Allowed moves |
|---|---|---|
| PP | job order σ, repeated in every level | reinsert a job anywhere in σ |
| LPP | one job order per level | reinsert a sub-job inside its own level block |
| PA | sequence of job ids; the k-th occurrence of a job is its level k | reinsert anywhere (level precedence always holds) |
| JPP | job order σ + pattern T of ranks | move a job in σ, or move one entry of T while every prefix of T has count(rank r) ≥ count(rank r+1) |

Parameters: d = 4, T = 0.4 · Σp / (n·m·l·10). Time limit: 0.5 s on small instances, n·m·l × 10 ms otherwise.
For JPP the destruction step moves d random jobs inside σ and then rebuilds σ greedily, because σ must always
contain every job; this differs from the original IG.

## Install and run

```bash
pip install -r requirements.txt
python tests/test_consistency.py          # paper examples, CP-SAT vs exhaustive search, Taillard ta001
python experiments/example_usage.py       # Example 1 with every method
python experiments/run_all.py --quick     # a few instances per set, a few minutes
python experiments/run_all.py             # full run, writes results/results.json and results/summary.md
```

## Results

Full run on 2 CPU cores (about 24 min). Gap = (Cmax − reference) / reference.

| Test | Reference | Best constructive | IG-PP | IG-LPP | IG-JPP | IG-PA |
|---|---|---|---|---|---|---|
| Paper Examples 1–4 | exhaustive optimum of each type | – | optimal | optimal | optimal | optimal |
| Small: 2×5×11, 3×5×5, 4×5×3, 6×5×2 (80 instances) | proven PA optimum | NEH-PP 2.07% | 1.06% | 0.25% | 0.70% | **0.00% (80/80)** |
| Medium: 10×5×5, 20×5×5 (20 instances) | lower bound | NEH-PA 4.02–9.56% | 4.99–7.95% | 3.82–5.77% | 1.68–3.67% | **0.46–1.99%** |
| Large: 80×5×2, 80×5×5 (10 instances) | lower bound | NEH-PA 1.20–1.32% | 1.57–2.58% | 1.38–2.41% | 0.13–1.10% | **0.12–0.13%** |
| Taillard ta011–ta020 as 20×5×2 | lower bound (CP-SAT) | NEH-PA 2.22% | 2.15% | 0.77% | 0.22% | **0.11% (8/10 optimal)** |

Main findings

- Every IG variant reaches its own type's optimum on all 80 small instances in 0.5 s, so the remaining gaps of
  IG-PP, IG-LPP and IG-JPP are limits of the types, not of the method. The paper's exhaustive search needed up to
  about 956 s per instance for PA.
- With IG the ranking is PA < JPP < LPP < PP at every size, which follows the size of each type's solution space.
  The paper's finding that the PP versions work best holds for its constructive heuristics, not for the types.
- IG-PA found the best solution on all 50 medium, large and Taillard instances and is within 0.1–2.0% of a lower
  bound that holds for every schedule.
- Non-permutation schedules beat the best permutation schedule in 47 of the 80 small instances (about 1% shorter
  on average), so the PA optimum is the best permutation schedule, not a global optimum.
- IG-PP and IG-LPP still lose to NEH-PA on the 80-job instances: a better method cannot overcome a smaller
  solution space.

Full tables: [`results/summary.md`](results/summary.md). Raw data: [`results/results.json`](results/results.json).

## Limitations

- Test instances are generated here, so numbers cannot be matched one-to-one with the paper's tables.
- IG uses more time than the constructive heuristics (0.5–20 s against milliseconds).
- NEH-PA is our adaptation; the paper does not publish its exact adaptation.
- Only makespan is considered.

## References

- Segal, Grinshpoun, Ilani & Shufan (2026). Reentrant permutation flow shop problems: definitions and heuristics. *Journal of Scheduling*. doi:10.1007/s10951-026-00873-4 (CC BY 4.0)
- Ruiz & Stützle (2007). A simple and effective iterated greedy algorithm for the permutation flowshop scheduling problem. *European Journal of Operational Research* 177(3), 2033–2049.
- Nawaz, Enscore & Ham (1983). A heuristic algorithm for the m-machine, n-job flow-shop sequencing problem. *Omega* 11(1), 91–95.
- Taillard (1993). Benchmarks for basic scheduling problems. *European Journal of Operational Research* 64(2), 278–285.

## 中文說明

本專案延伸 Segal 等人（2026）的重入式排列流線型排程研究。論文只用 Palmer、CDS、NEH、NEH-D 等一次排完的建構式方法，
本專案以同樣的 NEH 貪婪插入為核心，實作迭代貪婪法（IG）並套用到 PP、LPP、JPP、PA 四種類型，再用 CP-SAT 求得的最佳解驗證。
測試題目依論文規模與 U[1,19] 分布自行產生，不是論文的原始題目。程式與實驗在 AI 助理（Claude）協助下完成。

## License

MIT
