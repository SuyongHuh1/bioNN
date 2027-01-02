"""Exact third-contact check. Run python3 third.py > out/third.txt.
No inputs or outputs of the learning simulation are needed.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product

CHAIN = (0, 0, 1, 3, 4, 6, 7, 7)
NULL = tuple(range(8))
THETA = F(1, 16)


@lru_cache(None)
def moments(I, J, K, roles, null=False):
    # Sum integer path multiplicities by the three observed parities.
    # intervals have the convention (left, right], in true time.
    p, q, r = roles
    assert max(I[0], J[0]) <= K[0] <= K[1] <= min(I[1], J[1])
    lo, hi = min(I[0], J[0]), max(I[1], J[1])
    ways = [1] + [0]*7
    for t in range(lo+1, hi+1):
        visible = sum(1 << branch for branch, (u, v) in zip(roles, (I, J, K))
                      if u < t <= v)
        ways = [sum(ways[z ^ (mask & visible)] for mask in (NULL if null else CHAIN))
                for z in range(8)]
    total = sum(ways)
    assert total == 8**(hi-lo)
    nh = signed = phase16 = third16 = 0
    for z, count in enumerate(ways):
        e, f, h = ((z >> b) & 1 for b in (p, q, r))
        uv = (1-2*e)*(1-2*f)
        nh += count*h
        signed += count*h*uv
        third16 += count*2*h*(16*uv-1)
        # Nested candidates always have two long spans for three stable paths.
        phase16 += count*(64*e*f-17*(e+f))
    live = K[0] < K[1]
    direct = not null and 1 in (p, q)
    signal = F(1, 2**(I[1]-I[0])) if direct and I == J and live else F(0)
    assert 2*nh == total*live
    if nh:
        assert F(signed, nh) == signal
    assert F(third16, 16*total) == live*(signal-THETA)
    return F(nh, total), F(phase16, 16*total), F(third16, 16*total)


def all_nested():
    intervals = [(i, j) for i in range(5) for j in range(i, 5)]
    geometries = cases = 0
    for I, J, K in product(intervals, repeat=3):
        if min(I[0], J[0]) != 0:
            continue
        if not max(I[0], J[0]) <= K[0] <= K[1] <= min(I[1], J[1]):
            continue
        geometries += 1
        for role in permutations(range(3)):
            for null in (False, True):
                moments(I, J, K, role, null)
                cases += 1
    print('nested hidden intervals:', geometries, 'x 6 roles x 2 laws =', cases,
          'exact identities, discrepancies = 0')


def nested(history):
    # Three distinct stable paths. Current p, earlier q, third r.
    # All six endpoints must lie within the last seven visits.
    p, *past = history[::-1]
    for q, r in permutations(sorted({0, 1, 2}-{p})):
        if past.count(p) < 1 or past.count(q) < 2 or past.count(r) < 2:
            continue
        L = past.index(p)+1
        a = past.index(q)+1
        M = past.index(q, a)+1-a
        b = past.index(r)+1
        D = past.index(r, b)+1-b
        if a > 2 or abs(L-a-M) > 2 or max(L, M) < 3:
            continue
        if b < a or b+D > min(L, a+M):
            continue
        assert (a, b, D) == (1, 2, 1) and min(L, M) >= 3
        yield L, a, M, b, D


def visits(grid, slot):
    if not grid:
        yield from product(range(3), repeat=7)
    else:
        orders = tuple(permutations(range(3)))
        for prior, last, now in product(orders, repeat=3):
            yield (prior+last+now[:slot+1])[-7:]


def scenarios(mode):
    # Sample a stationary visit, including both parities of the current frame.
    # Each of the three frames has equal prior weight for every permitted order.
    grid, jitter = mode in ('grid', 'clock'), mode in ('clock', 'both')
    for slot, parity in product(range(3), range(2)):
        n = 6**3 if grid else 3**7
        shapes = Counter(shape for v in visits(grid, slot) for shape in nested(v))
        assert sum(shapes.values()) <= n
        now = 2 + parity
        odd = [u for u in range(now-2, now+1) if jitter and u % 2]
        for jumps in product((-1, 1), repeat=len(odd)):
            offsets = dict(zip(odd, jumps))
            ts = [now + (slot-d)//3 for d in range(7)]
            tick = [v + offsets.get(v, 0) for v in ts]
            for (L, a, M, b, D), freq in shapes.items():
                H = 0
                for phase in range(3):
                    i, j = (phase-L)//3, (phase-a-M)//3
                    if phase >= a and i == j and i < 0:
                        H += 2 if i == -1 else 1
                assert H == {(4, 5): 2, (4, 6): 0, (5, 6): 1}[tuple(sorted((L, a+M)))]
                yield (tick[L], tick[0]), (tick[a+M], tick[a]), (tick[b+D], tick[b]), H, F(freq, 6*n*2**len(odd))


def stationary(mode):
    # Hold the tested pair direct or indirect. Compute the change only where
    # the rule differs from phase, averaged per visit including zero increments.
    nested_rate = eligible = positive = true_pos = true_neg = F(0)
    diffs = [F(0), F(0)]
    for I, J, K, H, mass in scenarios(mode):
        nested_rate += mass
        if not H:
            continue
        eligible += mass
        for i, role in enumerate(((0, 1, 2), (0, 2, 1))):
            ph, base, replacement = moments(I, J, K, role)
            diffs[i] += mass*H/4*(replacement-base)
        positive += mass*ph
        if I == J and I[0] < I[1]:
            true_pos += mass*ph
            true_neg += mass*(1-ph)
    return nested_rate, eligible, positive, true_pos/positive, true_neg/(eligible-positive), *diffs


if __name__ == '__main__':
    all_nested()
    print('stationary three-path model; iid mask increments; stable correct routing')
    print('mode nested Hpositive written match_given_h1 match_given_h0 change_direct change_indirect')
    for mode in ('iid', 'both', 'grid', 'clock'):
        row = stationary(mode)
        print(mode, *row)
        print('    ', *(f'{float(x):.9f}' for x in row))
    assert stationary('iid')[:5] == (F(24,729), F(16,729), F(8,2187), F(3,4), F(1,4))
