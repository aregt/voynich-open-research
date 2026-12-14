"""Exact occurrence-weighted linear ordering via minimum feedback arc set."""
from collections import Counter
from itertools import combinations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import shortest_path


def _cycles(edges, removed, n):
    # For every surviving arc find a shortest return path. Any cycle suffices
    # for separation. No return paths at all is a certificate of acyclicity.
    active = {edge: i for i, edge in enumerate(edges) if not removed[i]}
    graph = np.zeros((n, n), dtype=np.int32)
    for i, j in active:
        graph[i, j] = 1
    _, pred = shortest_path(graph, directed=True, unweighted=True, return_predecessors=True)
    for (i, j), e in active.items():
        if pred[j, i] < 0:
            continue
        cycle = [e]
        while i != j:
            k = int(pred[j, i])
            cycle.append(active[k, i])
            i = k
        yield tuple(sorted(cycle))


def optimum(pairs):
    """Return (minimum backwards count, all unequal pairs), including ties."""
    glyphs = sorted({g for pair in pairs for g in pair})
    edges, weights = [], []
    unavoidable = total = 0
    for i, j in combinations(range(len(glyphs)), 2):
        a, b = glyphs[i], glyphs[j]
        x, y = pairs.get((a, b), 0), pairs.get((b, a), 0)
        total += x + y
        unavoidable += min(x, y)
        if x != y:
            edges.append((i, j) if x > y else (j, i))
            weights.append(abs(x - y))

    cuts = set()
    removed = np.zeros(len(edges), dtype=bool)
    while edges:
        violated = set(_cycles(edges, removed, len(glyphs)))
        if not violated:
            break
        if violated & cuts:
            raise ArithmeticError("Infeasible feedback solution")
        cuts.update(violated)
        # Only arcs present in a discovered cycle need variables in this relaxation.
        ids = sorted({e for cycle in cuts for e in cycle})
        index = {e: i for i, e in enumerate(ids)}
        rows, cols = zip(*((i, index[e]) for i, cycle in enumerate(sorted(cuts)) for e in cycle))
        matrix = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(cuts), len(ids)))
        fit = milp([weights[e] for e in ids], integrality=1, bounds=Bounds(0, 1),
                   constraints=LinearConstraint(matrix, 1, np.inf), options={"mip_rel_gap": 0})
        if not fit.success or fit.mip_gap != 0:
            raise ArithmeticError("Linear order optimum not certified")
        removed[:] = False
        removed[ids] = fit.x > .5
    # A topological sort attains the lower bound when the remaining graph is a DAG.
    return unavoidable + sum(w for w, drop in zip(weights, removed) if drop), total


def order_counts(words):
    pairs = Counter()
    for word, freq in Counter(words).items():
        for a, b in combinations(word, 2):
            if a != b:
                pairs[a, b] += freq
    return optimum(pairs)
