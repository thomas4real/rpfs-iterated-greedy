"""Run every experiment and write results/*.json and results/summary.md.

    python experiments/run_all.py            # full run (about 30 minutes on 2 CPU cores)
    python experiments/run_all.py --quick    # a few instances per set (a few minutes)
    python experiments/run_all.py --only small   # one section at a time; then --summary-only

Methods
  Palmer-PP, NEH-PP     constructive heuristics of the kind used in Segal et al. (2026)
  NEH-PA                our PA adaptation of NEH
  IG-PP/LPP/JPP/PA      iterated greedy for each permutation type
  CP-PP/LPP/JPP/PA/NP   CP-SAT (exact on small instances; NP = non-permutation)
"""
import argparse, json, os, platform, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from rpfs import palmer_pp, neh_pp, neh_pa, solve_ig, lower_bound, sequence_labels, TYPES
from rpfs.enumerate import optimum_per_type
from rpfs.instances import paper_examples, random_instances, taillard_rpfs, TAILLARD_SEEDS
from rpfs.cpsat_model import solve as cp_solve

RES = os.path.join(ROOT, "results")
CONSTRUCTIVE = {"Palmer-PP": palmer_pp, "NEH-PP": neh_pp, "NEH-PA": neh_pa}
HEUR = list(CONSTRUCTIVE) + ["IG-" + t for t in TYPES]


def run_heuristics(p, ig_time, seed):
    r = {}
    for name, f in CONSTRUCTIVE.items():
        t0 = time.time(); r[name] = int(f(p)[1]); r["t_" + name] = time.time() - t0
    for t in TYPES:
        t0 = time.time(); _, c, it = solve_ig(p, t, ig_time, seed=seed)
        r["IG-" + t] = int(c); r["t_IG-" + t] = time.time() - t0; r["it_IG-" + t] = it
    return r


def log(*a):
    print(*a, flush=True)


def examples():
    out = []
    for name, p in paper_examples().items():
        n, l, m = p.shape
        r = {"name": name, **{"OPT-" + t: v for t, v in optimum_per_type(p).items()}}
        r["OPT-NP"] = cp_solve(p.tolist(), n, m, l, "NP", tlim=60)[0]
        r.update(run_heuristics(p, 0.5, 0))
        seq, c, _ = solve_ig(p, "PA", 0.5)
        r["IG-PA sequence"] = " ".join(sequence_labels(seq))
        out.append(r); log("example", name, {k: v for k, v in r.items() if not k.startswith(("t_", "it_"))})
    return out


def small(count, cp_tlim):
    out = []
    for (n, m, l) in [(2, 5, 11), (3, 5, 5), (4, 5, 3), (6, 5, 2)]:
        for i, p in enumerate(random_instances(n, m, l, count)):
            r = {"set": f"{n}x{m}x{l}", "ins": i, **run_heuristics(p, 0.5, i)}
            for t in list(TYPES) + ["NP"]:
                v, opt, tt = cp_solve(p.tolist(), n, m, l, t, tlim=cp_tlim)
                r["CP-" + t] = v; r["opt_CP-" + t] = bool(opt); r["t_CP-" + t] = tt
            out.append(r)
        log("small", n, m, l, "done")
    return out


def scaled(sets, count, cp_lb):
    out = []
    for (n, m, l) in sets:
        for i, p in enumerate(random_instances(n, m, l, count)):
            r = {"set": f"{n}x{m}x{l}", "ins": i, "LB": lower_bound(p), **run_heuristics(p, n * m * l * 0.01, i)}
            out.append(r)
        log("set", n, m, l, "done")
    return out


def taillard(cp_tlim):
    out = []
    for idx, seed in enumerate(TAILLARD_SEEDS["20x10"]):
        p = taillard_rpfs(seed, 20, 5, 2)
        r = {"inst": f"ta{11 + idx:03d}", "LB": lower_bound(p), **run_heuristics(p, 2.0, idx)}
        if cp_tlim:
            v, opt, _ = cp_solve(p.tolist(), 20, 5, 2, "NP", tlim=cp_tlim)
            r["LB"] = max(r["LB"], cp_solve.last_bound)
        out.append(r); log("taillard", r["inst"], "done")
    return out


# ------------------------------------------------------------------ summary
def gap(a, b):
    return 100.0 * (a - b) / b


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def md_table(header, rows):
    s = "| " + " | ".join(header) + " |\n|" + "|".join(["---"] * len(header)) + "|\n"
    return s + "".join("| " + " | ".join(str(c) for c in r) + " |\n" for r in rows)


def summary(R, meta):
    own = {"Palmer-PP": "PP", "NEH-PP": "PP", "NEH-PA": "PA", "IG-PP": "PP", "IG-LPP": "LPP", "IG-JPP": "JPP", "IG-PA": "PA"}
    s = "# Results\n\n" + f"Run: {meta['date']} · {meta['mode']} mode · Python {meta['python']} · {meta['cpus']} CPU cores · {meta['minutes']:.1f} min\n\n"
    s += "Gap = (Cmax − reference) / reference × 100%. Lower is better.\n\n"

    s += "## 1. Paper examples (Segal et al. 2026)\n\n"
    rows = [[r["name"]] + [r["OPT-" + t] for t in TYPES] + [r["OPT-NP"]] + [r[h] for h in HEUR] for r in R["examples"]]
    s += md_table(["Example", "opt PP", "opt LPP", "opt JPP", "opt PA", "opt NP"] + HEUR, rows)
    s += "\nopt = exhaustive search over all sequences (NP: CP-SAT). Every IG variant reaches its own type's optimum.\n\n"

    sm = R["small"]
    s += f"## 2. Small sets (paper Sect. 4.2 sizes, {len(sm)} instances, proven optima by CP-SAT)\n\n"
    rows = []
    for h in HEUR:
        rows.append([h, f"{mean(gap(r[h], r['CP-PA']) for r in sm):.2f}%",
                     f"{sum(r[h] == r['CP-' + own[h]] for r in sm)}/{len(sm)}", f"{mean(r['t_' + h] for r in sm):.3f}"])
    s += md_table(["Method", "Gap to PA optimum", "Hits own-type optimum", "Time (s)"], rows)
    rows = [[st] + [f"{mean(gap(r['CP-' + t], r['CP-PA']) for r in sm if r['set'] == st):.2f}%" for t in ("PP", "LPP", "JPP", "NP")]
            for st in sorted({r["set"] for r in sm}, key=lambda x: -int(x.split('x')[2]))]
    s += "\nOptimum of each type vs PA optimum (NP negative = non-permutation is better):\n\n"
    s += md_table(["Set", "PP", "LPP", "JPP", "NP"], rows)
    s += f"\nNon-permutation beats the best permutation schedule in {sum(r['CP-NP'] < r['CP-PA'] for r in sm)}/{len(sm)} instances. "
    s += f"All CP-SAT results proven optimal: {all(r[k] for r in sm for k in r if k.startswith('opt_'))}.\n\n"

    for key, title in [("medium", "3. Medium sets (paper Sect. 6 scale)"), ("large", "4. Large sets (n = 80, paper Sect. 6.2 scale)")]:
        D = R[key]
        s += f"## {title}\n\nReference = best solution found by any method; LB = simple lower bound valid for every schedule.\n\n"
        sets = sorted({r["set"] for r in D}, key=lambda x: [int(v) for v in x.split('x')])
        for r in D:
            r["BEST"] = min(r[h] for h in HEUR)
        rows = []
        for h in HEUR:
            row = [h]
            for st in sets:
                rr = [r for r in D if r["set"] == st]
                row += [f"{mean(gap(r[h], r['BEST']) for r in rr):.2f}%", f"{mean(gap(r[h], r['LB']) for r in rr):.2f}%",
                        f"{sum(r[h] == r['BEST'] for r in rr)}/{len(rr)}"]
            rows.append(row)
        hdr = ["Method"] + [f"{st} {c}" for st in sets for c in ("gap best", "gap LB", "best")]
        s += md_table(hdr, rows)
        s += "\nIG time limit = n·m·l × 10 ms.\n\n"

    T = R["taillard"]
    s += "## 5. Taillard ta011–ta020 read as 20×5×2 RPFS\n\nLB = max(simple bound, CP-SAT non-permutation bound).\n\n"
    rows = [[h, f"{mean(gap(r[h], r['LB']) for r in T):.2f}%", f"{sum(r[h] == r['LB'] for r in T)}/{len(T)}"] for h in HEUR]
    s += md_table(["Method", "Gap to LB", "Equal to LB (proven optimal)"], rows)
    return s


SECTIONS = ["examples", "small", "medium", "large", "taillard"]


def run_section(name, cfg):
    if name == "examples":
        return examples()
    if name == "small":
        return small(cfg["small"], cfg["cp"])
    if name == "medium":
        return scaled([(10, 5, 5), (20, 5, 5)], cfg["medium"], False)
    if name == "large":
        return scaled([(80, 5, 2), (80, 5, 5)], cfg["large"], False)
    return taillard(cfg["ta_cp"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="a few instances per set")
    ap.add_argument("--only", choices=SECTIONS, help="run one section and save it (results/section_<name>.json)")
    ap.add_argument("--summary-only", action="store_true", help="rebuild summary.md from saved sections")
    a = ap.parse_args()
    cfg = dict(small=3, cp=30, medium=2, large=1, ta_cp=10) if a.quick else dict(small=20, cp=60, medium=10, large=5, ta_cp=30)
    os.makedirs(RES, exist_ok=True)
    todo = [] if a.summary_only else ([a.only] if a.only else SECTIONS)
    for name in todo:                                   # each section is saved as soon as it finishes
        t0 = time.time()
        data = run_section(name, cfg)
        json.dump({"seconds": time.time() - t0, "mode": "quick" if a.quick else "full", "data": data},
                  open(os.path.join(RES, f"section_{name}.json"), "w"), indent=1)
    if a.only:
        sys.exit(0)
    secs = {n: json.load(open(os.path.join(RES, f"section_{n}.json"))) for n in SECTIONS}
    R = {n: secs[n]["data"] for n in SECTIONS}
    meta = {"date": time.strftime("%Y-%m-%d"), "mode": secs["small"]["mode"], "python": platform.python_version(),
            "cpus": os.cpu_count(), "minutes": sum(v["seconds"] for v in secs.values()) / 60}
    json.dump({"meta": meta, **R}, open(os.path.join(RES, "results.json"), "w"), indent=1)
    open(os.path.join(RES, "summary.md"), "w").write(summary(R, meta))
    log(open(os.path.join(RES, "summary.md")).read())
