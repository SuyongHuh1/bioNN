"""Finite proof checks, no device updates. Run python3 exact.py > out/exact.txt."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations, product

PERMS = tuple(permutations(range(3)))
MASKS = (0, 0, 1, 3, 4, 6, 7, 7)


def tuples_at(x):
    # Current route p is 0. x goes backwards from the current visit.
    if 0 not in x[1:7]:
        return
    L = x.index(0, 1)
    for q in (1, 2):
        if q not in x[1:3]:
            continue
        a = x.index(q, 1)
        if q not in x[a+1:a+7]:
            continue
        M = x.index(q, a+1) - a
        if max(L, M) >= 3 and abs(L-a-M) <= 2:
            yield L, M, a


@lru_cache(None)
def counts(grid, r):
    if not grid:
        return Counter(t for prev in product(range(3), repeat=8)
                       for t in tuples_at((0,) + prev))
    out = Counter()
    for here in PERMS:
        if here[r] != 0:
            continue
        for u, v, w in product(PERMS, repeat=3):
            x = (u + v + w + here[:r+1])[::-1][:9]
            out.update(tuples_at(x))
    return out


def endpoint(frame_slot, t):
    L, M, a = t
    return tuple((frame_slot-d)//3 for d in (L, 0, M+a, a))


def aligned(span):
    x, u, y, v = span
    return x == y and u == v and x < u


def times(t, phase, clock):
    xy = endpoint(24+phase, t)
    odd = sorted(set(i for i in xy if clock and i % 2))
    for steps in product((-1, 1), repeat=len(odd)):
        delta = dict(zip(odd, steps))
        yield tuple(i+delta.get(i, 0) for i in xy), F(1, 2**len(odd))


@lru_cache(None)
def phase_score(t):
    L, M, a = t
    n_phase = signal = 0
    for r in range(a, 3):
        n, m = (L+2-r)//3, (M+a+2-r)//3
        if n == m and n >= 1:
            n_phase += 1
            signal += 2**(2-n)
    ref = [endpoint(24+r, t) for r in range(3)]
    assert n_phase == sum(map(aligned, ref))
    assert signal == sum(2**(2+x-u) for x,u,y,v in ref if aligned((x,u,y,v)))
    return n_phase, signal


@lru_cache(None)
def parity(span):
    # Average over random assignment of roles. Two of three pairs are direct.
    x, u, y, v = span
    assert x <= u and y <= v
    prob = [F(0)]*4
    for j, prior in ((1, F(2, 3)), (2, F(1, 3))):
        counts = [1, 0, 0, 0]
        for k in range(min(x,y)+1, max(u,v)+1):
            flips = [((b&1) if x<k<=u else 0) + (2*((b>>j)&1) if y<k<=v else 0)
                     for b in MASKS]
            counts = [sum(counts[z^d] for d in flips) for z in range(4)]
        for z in range(4):
            prob[z] += prior * F(counts[z], sum(counts))
    for z in range(4):
        e, f = z&1, z>>1
        if x<u and y<v:
            corr = F(2, 3*2**(u-x)) if aligned(span) else 0
            expected = F(1,4)*(1+(1-2*e)*(1-2*f)*corr)
        else:
            expected = F(int((x<u or not e) and (y<v or not f)), 2**(int(x<u)+int(y<v)))
        assert expected == prob[z]
    assert sum(prob) == 1
    return tuple(prob)


def joint(mode):
    grid, clock = mode in ('grid', 'clock'), mode in ('clock', 'both')
    full = Counter()
    for r in range(6):
        for t, n in counts(grid, r%3).items():
            for xy, q in times(t, r, clock):
                for z, p in enumerate(parity(xy)):
                    if p:
                        full[t, z&1, z>>1, int(aligned(xy))] += F(n,6)*p*q
    return full


def summarize(full, bits):
    eligible = Counter()
    for (t,e,f,y), mass in full.items():
        key = t+(e,f) if bits else t
        eligible[key, y] += mass
    obs = {k for k,y in eligible}
    post = {k:eligible[k,1]/(eligible[k,0]+eligible[k,1]) for k in obs}
    prob = sum(n for (k,y),n in eligible.items() if y)/sum(eligible.values())
    acc = sum(max(eligible[k,1], eligible[k,0]) for k in obs)/sum(eligible.values())
    def auc(score):
        # Mann-Whitney form with half credit on ties. Two independent draws.
        mass = Counter()
        for (k,y), n in eligible.items():
            mass[score(k),y] += n
        pos = neg = wins = F(0)
        for s in sorted({s for s,y in mass}):
            wins += mass[s,1]*(neg+F(mass[s,0], 2))
            neg += mass[s,0]
            pos += mass[s,1]
        return wins/(pos*neg)
    return (prob, acc, auc(post.get), auc(lambda k:phase_score(k[:3])[0]),
            auc(lambda k:phase_score(k[:3])[1]))


def witness():
    # Same fixed transition counts as overlap/design.hpp::itinerary(chain=true).
    target = Counter({(i,j):n for i in range(8)
                      for j,n in enumerate((16,8,0,8,8,0,8,16)) if n})
    left = target.copy()
    path = [0,0,0,7,7,7,7]
    for u,v in zip(path,path[1:]):
        left[u,u^v] -= 1
        assert left[u,u^v] >= 0
    stack, trail = [path[-1]], []
    while stack:
        u = stack[-1]
        j = next((j for j in range(8) if left[u,j]), None)
        if j is None:
            trail.append(stack.pop())
        else:
            left[u,j] -= 1
            stack.append(u^j)
    path = path[:-1] + trail[::-1]
    assert len(path) == 513 and path[0] == path[-1] == 0
    assert Counter((u,u^v) for u,v in zip(path,path[1:])) == target
    p,q,k = 0,1,2
    visits = [i%3 for i in range(513*3)]
    visits[10:16] = [q,p,k,k,q,p]
    assert (4,4,1) in tuples_at(visits[15:6:-1])
    results = []
    for t5 in (4,6):
        tau = [i-i%2 for i in range(513)]
        tau[5] = t5
        labels = [(path[tau[i//3]] >> b)&1 for i,b in enumerate(visits)]
        span = tuple(tau[i//3] for i in (11,15,10,14))
        assert labels[11]^labels[15] == labels[10]^labels[14] == 1
        results.append((labels, span))
    assert results[0][0] == results[1][0]
    assert aligned(results[0][1]) and not aligned(results[1][1])
    print('witness: Euler edges=512, identical observations=1539, L=4 M=4 a=1 e=f=1')
    print('interval endpoints', results[0][1], results[1][1])


def main():
    witness()
    c = counts(False, 0)
    h = Counter()
    for t,n in c.items():
        h[phase_score(t)] += n
    assert len(c) == 28 and sum(c.values()) == 2686
    assert h == {(0,0):192,(1,1):58,(1,2):2106,(2,2):6,(2,4):324}
    print('iid: accepted pairs across 3^8 windows', sum(c.values()), 'distinct tuples', len(c))
    print('iid: (3A,12C) counts', sorted(h.items()))
    print('mode marks prevalence bayes_accuracy posterior_AUROC A_AUROC C_AUROC')
    for mode in ('iid','both','grid','clock'):
        full = joint(mode)
        before = summarize(full, False)
        after = summarize(full, True)
        assert before[0] == after[0] and before[3:] == after[3:]
        assert after[1] >= before[1] and after[2] >= before[2] >= max(before[3:])
        if mode == 'iid':
            assert before[:2] == (F(1412,4029), F(2782,4029))
            assert after[1] == F(6185,8058)
            assert before[2] == before[3]
        assert all(isinstance(x, F) for x in before + after)
        for bits, row in zip(('LMa','LMaef'),(before, after)):
            print(mode, bits, *(f'{float(x):.9f}' for x in row))
            print('  exact', *row)


if __name__ == '__main__':
    main()
