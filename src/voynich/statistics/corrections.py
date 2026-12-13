"""Upper-tail Monte Carlo comparisons and adjustments within a fixed family."""
from statistics import mean, stdev


def compare(observed, draws):
    """Accept exact ratios (Fraction). A tie counts in k and contributes zero to delta."""
    n = len(draws)
    if n < 2:
        raise ValueError("At least two simulations required")
    wins = sum(x < observed for x in draws)
    losses = sum(x > observed for x in draws)
    k = n - wins
    values = list(map(float, draws))
    center, sd = mean(values), stdev(values)
    effect = float(observed) - center
    return dict(n=n, k=k, p=(k+1)/(n+1), observed=float(observed),
                null_mean=center, null_sd=sd, difference=effect,
                z=effect/sd if sd else None, cliffs_delta=(wins-losses)/n)


def adjust(ps):
    """Return BH adjusted q and Bonferroni adjusted p in input order."""
    m = len(ps)
    if not m or any(not 0 <= p <= 1 for p in ps):
        raise ValueError("Expected a nonempty family of probabilities")
    order = sorted(range(m), key=ps.__getitem__)
    q = [1.0] * m
    upper = 1.0
    for rank in range(m, 0, -1):
        i = order[rank-1]
        upper = min(upper, ps[i] * m / rank)
        q[i] = upper
    return [(v, min(1.0, p*m)) for v, p in zip(q, ps)]
