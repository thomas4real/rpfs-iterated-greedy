"""Test instances.

paper_examples : Examples 1-4 of Segal et al. (2026); Examples 2-4 use a large M (default 100)
random_instance: processing times U[1,19] as in the paper (seeded, reproducible)
taillard       : Taillard (1993) instances regenerated from the published generator and seeds;
                 an n x (m*l) instance is read as a cyclic RPFS n x m x l
                 (machine column k*m + q = level k on machine q). This conversion is ours.
"""
import random
import numpy as np


def _from_rows(rows, m, l):
    return np.array([[r[k * m:(k + 1) * m] for k in range(l)] for r in rows], np.int64)


def paper_examples(M=100):
    return {
        "Example 1 (3x3x2)": _from_rows([[4, 2, 4, 2, 2, 8], [4, 4, 2, 4, 2, 8], [8, 2, 2, 6, 2, 2]], 3, 2),
        "Example 2 (2x2x2)": _from_rows([[1, M, M, 1], [M, 1, 1, M]], 2, 2),
        "Example 3 (3x2x2)": _from_rows([[1, M, 1, M], [M, 1, 1, M], [M, 1, M, 1]], 2, 2),
        "Example 4 (3x2x2)": _from_rows([[1, 2 * M, 1, M], [2 * M, 1, 2 * M, 1], [M, 1, 1, 2 * M]], 2, 2),
    }


def random_instances(n, m, l, count, low=1, high=19):
    """Same generator and seed as the original experiments: seed = 1000n + 100m + l."""
    rnd = random.Random(1000 * n + 100 * m + l)
    out = []
    for _ in range(count):
        out.append(np.array([[[rnd.randint(low, high) for _ in range(m)] for _ in range(l)] for _ in range(n)], np.int64))
    return out


TAILLARD_SEEDS = {
    "20x5": [873654221, 379008056, 1866992158, 216771124, 495070989, 402959317, 1369363414, 2021925980, 573109518, 88325120],
    "20x10": [587595453, 1401007982, 873136276, 268827376, 1634173168, 691823909, 73807235, 1273398721, 2065119309, 1672900551],
}
TAILLARD_BKS = {"20x5": [1278, 1359, 1081, 1293, 1235, 1195, 1234, 1206, 1230, 1108],
                "20x10": [1582, 1659, 1496, 1377, 1419, 1397, 1484, 1538, 1593, 1591]}


def _unif(seed, low, high):
    m, a, b, c = 2147483647, 16807, 127773, 2836
    k = seed // b
    seed = a * (seed % b) - k * c
    if seed < 0:
        seed += m
    return seed, low + int((seed / m) * (high - low + 1))


def taillard_matrix(seed, n, machines):
    d = np.zeros((machines, n), np.int64)
    for j in range(machines):
        for i in range(n):
            seed, d[j, i] = _unif(seed, 1, 99)
    return d


def taillard_rpfs(seed, n, m, l):
    d = taillard_matrix(seed, n, m * l)
    return d.T.reshape(n, l, m).copy()
