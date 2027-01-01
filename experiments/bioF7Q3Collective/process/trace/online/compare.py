"""Digital reference models on clean periodic cues. Run with python3 compare.py paths.csv."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def key(q, start):
    # The observed window at t is [t-6,...,t]. No later token enters the query.
    k = 0
    for a in (q * 3)[start:start+7]:
        k = (k << 2) | a
    return k


def records(paths):
    for q in paths:
        for j in range(6):
            yield (key(q, j) << 2) | q[(j + 1) % 6]


def locate(table, k):
    lo, hi, reads = 0, len(table), 0
    while lo < hi:
        i = (lo + hi) // 2
        w = table[i]
        reads += 1
        if w >> 2 == k:
            return i, w & 3, reads
        if w >> 2 < k:
            lo = i + 1
        else:
            hi = i
    return lo, None, reads


def binary(words):
    a, rd, wr = [], 0, 0
    for w in words:
        i, old, r = locate(a, w >> 2)
        assert old is None
        shifts = len(a) - i
        rd += r + shifts
        wr += 1 + shifts
        a.insert(i, w)

    def predict(k):
        _, y, r = locate(a, k)
        return (0 if y is None else y), 16*r
    return predict, (16*len(a), 16*rd, 16*wr)


def hamming(words):
    def predict(k):
        best, y = 8, 0
        for w in words:
            z = (w >> 2) ^ k
            d = ((z | (z >> 1)) & 0x1555).bit_count()
            if d < best:
                best, y = d, w & 3
        return y, 16*len(words)
    return predict, (16*len(words), 0, 16*len(words))


def rows(k):
    return [4*i + ((k >> (12-2*i)) & 3) for i in range(7)]


def factor(left, right):
    r = len(right)

    def predict(k):
        z = left[rows(k)].sum(axis=0)
        return int(np.argmax(z @ right)), 32*11*r
    return predict


def models(words):
    m = len(words)
    assert len({w >> 2 for w in words}) == m
    yield 'lag6', lambda k: ((k >> 10) & 3, 0), (0, 0, 0)
    yield 'sorted', *binary(words)
    yield 'hamming', *hamming(words)
    x = np.zeros((m, 28))
    for i, w in enumerate(words):
        x[i, rows(w >> 2)] = 1
    target = np.eye(4)[[w & 3 for w in words]]
    w = np.linalg.pinv(x, rcond=1e-10) @ target
    u, s, vt = np.linalg.svd(w, full_matrices=False)
    for r in range(1, 5):
        a = (u[:, :r] * s[:r]).astype('f4')
        b = vt[:r].astype('f4')
        size = 32*32*r
        yield f'svd{r}', factor(a, b), (size, 16*m, 16*m + size)


def score(predict, q):
    reads = 0

    def rollout(j, steps):
        nonlocal reads
        k = key(q, j)
        hits = []
        for t in range(steps):
            y, bits = predict(k)
            reads += bits
            k = ((k << 2) & 0x3fff) | y
            hits.append(int(y == q[(j+t+1) % 6]))
        return hits
    a = rollout(0, 120)
    b, c = rollout(2, 3), rollout(5, 3)
    return sum(a[:6])/6, all(b+c), (b[-1]+c[-1])/2, all(a), reads/126


def main(source):
    paths = defaultdict(dict)
    with open(source, newline='') as src:
        for row in csv.DictReader(src):
            s, i, q = int(row['seed']), int(row['i']), tuple(map(int, row['path']))
            assert i not in paths[s] and len(q) == 6 and set(q) == set(range(4))
            paths[s][i] = q
    assert len(paths) == 64
    data = defaultdict(list)
    fields = 'event relation end walk read_bits_per_step model_bits fit_read_bits fit_write_bits'
    with open('compare.csv', 'w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(('seed n method ' + fields).split())
        for s, indexed in sorted(paths.items()):
            assert set(indexed) == set(range(12))
            for n in (3, 6, 12):
                seen = [indexed[i] for i in range(n)]
                for name, predict, budget in models(list(records(seen))):
                    vals = np.mean([score(predict, q) for q in seen], axis=0)
                    line = [*(vals[:4]*100), vals[4], *budget]
                    data[n, name].append(line)
                    writer.writerow([s, n, name, *line])
    boot = np.random.default_rng(37099).integers(0, 64, (4096, 64))
    with open('compare.txt', 'w') as out:
        print('64 seeds, means, pointwise 95% bootstrap intervals in %', file=out)
        print('n method', fields, file=out)
        for (n, name), lines in data.items():
            x = np.asarray(lines)
            mean = x.mean(axis=0)
            lo, hi = np.percentile(x[boot, :4].mean(axis=1), [2.5, 97.5], axis=0)
            ci = [f'{a:.2f}[{b:.2f},{c:.2f}]' for a, b, c in zip(mean, lo, hi)]
            print(n, name, *ci, *(f'{a:.2f}' for a in mean[4:]), file=out)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
