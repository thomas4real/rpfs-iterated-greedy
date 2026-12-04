"""One CP-SAT model for all five schedule types.

Variables: start S and end E = S + p of every operation (job i, level k, machine q).
Route: M1..Mm within a level, level k before level k+1.
PA : a 0/1 order variable per pair of sub-jobs, shared by all machines (the permutation).
LPP: PA + every level-k sub-job before every level-(k+1) sub-job.
JPP: PA + the job order of every level equals that of level 1.
PP : LPP and JPP together.
NP : no shared order, only no-overlap per machine (non-permutation schedules).
Returns (best makespan, proven optimal?, seconds); solve.last_bound holds the lower bound.
"""
import itertools, time
from ortools.sat.python import cp_model


def solve(p, n, m, l, typ, tlim=60, workers=8):
    md = cp_model.CpModel()
    H = sum(p[i][k][q] for i in range(n) for k in range(l) for q in range(m))
    S, E, I = {}, {}, {}
    for i in range(n):
        for k in range(l):
            for q in range(m):
                s = md.NewIntVar(0, H, ''); e = md.NewIntVar(0, H, '')
                I[i, k, q] = md.NewIntervalVar(s, p[i][k][q], e, '')
                S[i, k, q], E[i, k, q] = s, e
    for i in range(n):  # cyclic route M1..Mm, level after level
        route = [(i, k, q) for k in range(l) for q in range(m)]
        for a, b in zip(route, route[1:]):
            md.Add(S[b] >= E[a])
    if typ == 'NP':
        for q in range(m):
            md.AddNoOverlap([I[i, k, q] for i in range(n) for k in range(l)])
    else:
        sub = [(i, k) for i in range(n) for k in range(l)]
        X = {}
        for u, v in itertools.combinations(sub, 2):
            if u[0] == v[0]:
                continue  # same job: order fixed by route
            x = md.NewBoolVar('')  # x=1: u before v on EVERY machine
            X[u, v] = x; X[v, u] = x.Not()
            for q in range(m):
                md.Add(E[u[0], u[1], q] <= S[v[0], v[1], q]).OnlyEnforceIf(x)
                md.Add(E[v[0], v[1], q] <= S[u[0], u[1], q]).OnlyEnforceIf(x.Not())
        if typ in ('LPP', 'PP'):  # no level passing: whole level k before level k+1
            for (i, k), (j, kk) in X:
                if k < kk:
                    md.Add(X[(i, k), (j, kk)] == 1)
        if typ in ('JPP', 'PP'):  # no job passing: same job order in every level
            for i, j in itertools.permutations(range(n), 2):
                for k in range(1, l):
                    md.Add(X[(i, k), (j, k)] == X[(i, 0), (j, 0)])
    cm = md.NewIntVar(0, H, '')
    md.AddMaxEquality(cm, [E[i, l - 1, m - 1] for i in range(n)])
    md.Minimize(cm)
    sv = cp_model.CpSolver(); sv.parameters.max_time_in_seconds = tlim; sv.parameters.num_workers = workers
    t0 = time.time(); st = sv.Solve(md)
    solve.last_bound = int(sv.BestObjectiveBound())
    return int(sv.ObjectiveValue()), st == cp_model.OPTIMAL, time.time() - t0
