"""Seed-paired window analysis, with streaming input and aggregate-only outputs."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pandas as pd

FIRST, N, RNG = 99101, 256, 20270213
MAIN = (0, 'noBB', 'both')
KEY = 'd mix env route rule arm point'.split()
ROUTES = 'mean span leak'.split()
RULES = 'tag gate nest raw'.split()
ARMS = 'q8 d8 one soft'.split()
POINTS = 'first e1 e6 e24 mix12 mix24 all64'.split()
DIMS = [[0, 1], 'noBB noAA noBA noAB'.split(), 'both gridR burst'.split(),
        ROUTES, RULES, ARMS, POINTS]
GRID = list(product(*DIMS))
WIDTH = len(ROUTES)*len(RULES)*len(ARMS)*len(POINTS)
RAW = ('pre graph sep pair ok seen s e p a b c d0 sb sd tie reads writes changes '
       'clip peak move flips sep0 sepF emptyF drift eligible kept inner longer adds '
       'absent two far').split()
METRICS = RAW + ['keep', 'bal']
RATES = 'pre graph sep pair ok seen s e p a b c d0 sb sd tie sep0 sepF emptyF drift absent keep bal'.split()
DENOM = dict.fromkeys('pre graph sep pair ok seen a b c d0 sb sd'.split(), 12)
DENOM.update(s=48, e=48, p=48, tie=144, keep=36, bal=72)
CI = 'ok pair graph sep a keep bal s e p'.split()
PAIRS = [('span tag', 'mean tag'), ('leak tag', 'mean tag'),
         ('span nest', 'span tag'), ('span gate', 'span tag'),
         ('span nest', 'span gate'), ('span raw', 'span nest'),
         ('span nest', 'mean tag'), ('leak nest', 'span nest'),
         ('leak nest', 'mean tag')]
CONTRASTS = [(tuple(x.split())+(arm,), tuple(y.split())+(arm,))
             for arm in ('q8', 'd8') for x, y in PAIRS]
CONTRASTS += [((r, g, 'q8'), (r, g, control))
              for r, g, control in product(ROUTES, RULES, ['d8', 'one', 'soft'])]


def check(x):
    # Restore integer counts before differencing. Each seed has 12 matched
    # quartets, 48 world-level decisions and 144 output decisions for ties.
    for name, unit in DENOM.items():
        if name in RAW:
            v = x[name].to_numpy()
            exact = np.rint(v*unit)/unit
            np.testing.assert_allclose(v, exact, atol=5.1e-7, rtol=0)
            x[name] = exact
    # A is the only world with target "new". Keep measures correct answers
    # on B,C,D, including failures due to unrelated output symbols.
    x['keep'] = np.rint(48*x.p - 12*x.a)/36
    x['bal'] = (x.a+x.keep)/2
    for name in METRICS:
        v = x[name].to_numpy()
        assert np.isfinite(v).all() and v.min() >= 0, name
        if name in RATES:
            assert v.max() <= 1, name
    for name in 'pre pair seen s e p sb sd a'.split():
        assert (x.ok <= x[name]).all(), name
    assert (x.pair <= x.a).all() and (x.pair <= x.keep).all()
    assert (x.changes <= x.writes+1e-8).all()
    assert x.loc[x.point.eq('first'), 'pair'].eq(0).all()


def collect(path):
    # Mixed-radix cell numbers match product(*DIMS) even for shuffled files.
    # Keep the main cells by seed and only sufficient statistics elsewhere.
    assert len(GRID) == 8064 and WIDTH == 336
    assert all(k[:3] == MAIN for k in GRID[:WIDTH])
    occupied = np.zeros((len(GRID), N), dtype=bool)
    sums = np.zeros((len(GRID), len(METRICS)))
    complete = np.zeros(len(GRID), dtype=np.int64)
    peaks = np.zeros(len(GRID))
    primary = np.empty((WIDTH, N, len(METRICS)))
    types = {name: pd.CategoricalDtype(levels, ordered=True)
             for name, levels in zip(KEY[1:], DIMS[1:])}
    types.update(seed='int64', d='int64')
    total = 0
    for x in pd.read_csv(path, dtype=types, chunksize=4*len(GRID)):
        assert set(x.columns) == set(['seed']+KEY+RAW)
        total += len(x)
        seed = x.seed.to_numpy()-FIRST
        assert np.all((0 <= seed) & (seed < N))
        assert x.d.isin(DIMS[0]).all()
        idx = x.d.to_numpy()
        for name, levels in zip(KEY[1:], DIMS[1:]):
            code = x[name].cat.codes.to_numpy()
            assert code.min() >= 0, name
            idx = idx*len(levels)+code
        assert len(np.unique(idx*N+seed)) == len(x)
        assert not occupied[idx,seed].any()
        occupied[idx,seed] = True
        check(x)
        for col, name in enumerate(METRICS):
            sums[:,col] += np.bincount(idx, weights=x[name], minlength=len(GRID))
        complete += np.bincount(idx[x.ok.eq(1).to_numpy()], minlength=len(GRID))
        np.maximum.at(peaks, idx, x.peak.to_numpy())
        take = idx < WIDTH
        primary[idx[take], seed[take]] = x.loc[take, METRICS].to_numpy()
    assert total == 2064384 and occupied.all()
    print(path.name, total, 'rows,', N, 'seeds, maximum N', complete.max())
    means = pd.DataFrame(GRID, columns=KEY)
    means[METRICS] = sums/N
    means['N'] = complete
    means['peakMax'] = peaks
    np.testing.assert_allclose(sums[:WIDTH]/N, primary.mean(axis=1), rtol=1e-11, atol=1e-12)
    return means, primary


def weights():
    draws = np.random.default_rng(RNG).integers(N, size=(10000,N))
    return np.array([np.bincount(row, minlength=N) for row in draws])/N


def intervals(w, data):
    # data axes are condition, seed, metric. Apply the very same resampling
    # to every condition and to each within-seed difference, in small blocks.
    units = np.array([DENOM[name] for name in CI])
    cols = [METRICS.index(name) for name in CI]
    bounds = []
    for start in range(0, len(data), 8):
        block = data[start:start+8][:,:,cols]
        v = np.rint(block*units).transpose(1,0,2).reshape(N,-1)
        sampled = (w @ v).reshape(len(w),len(block),len(CI))
        q = np.quantile(sampled, [.025,.975], axis=0)/units
        bounds.extend({name+suffix: q[j,i,k] for k, name in enumerate(CI)
                       for j, suffix in enumerate(('L','H'))} for i in range(len(block)))
    return pd.DataFrame(bounds)


def contrasts(primary):
    labels = []
    index = {k[3:]: i for i,k in enumerate(GRID[:WIDTH])}
    assert len(CONTRASTS) == len(set(CONTRASTS)) == 54
    data = np.empty((len(POINTS)*len(CONTRASTS), N, len(METRICS)))
    for i, (point, (left,right)) in enumerate(product(POINTS, CONTRASTS)):
        labels.append(MAIN+left+(point,)+right)
        data[i] = primary[index[left+(point,)]] - primary[index[right+(point,)]]
    df = pd.DataFrame(labels, columns=KEY+['controlRoute','controlRule','control'])
    df[METRICS] = data.mean(axis=1)
    return df, data


def digest(path):
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    print(h.hexdigest(), path.name, sep='  ')


def analyze(source, out):
    path = source/'test.csv'
    means, data = collect(path)
    w = weights()
    primary = pd.concat([means.iloc[:WIDTH], intervals(w, data)], axis=1)
    effects, delta = contrasts(data)
    effects = pd.concat([effects, intervals(w, delta)], axis=1)
    assert (len(means),len(primary),len(effects)) == (8064,336,378)
    for row in primary.query("point=='e6' and route=='span' and rule=='nest'").itertuples():
        print(row.route, row.rule, row.arm, row.point, 'N', row.N, '/', N, 'ok', row.ok)
    focus = effects.query("point=='e6' and route=='span' and rule=='nest' and arm=='q8'")
    for row in focus.itertuples():
        print(row.route, row.rule, row.arm, '-', row.controlRoute, row.controlRule,
              row.control, row.point, 'ok', row.ok, row.okL, row.okH)
    out.mkdir(exist_ok=True, parents=True)
    digest(path)
    for name, frame in [('means',means),('primary',primary),('effects',effects)]:
        dest = out/(name+'.csv')
        frame.to_csv(dest, index=False, float_format='%.8g')
        print(dest.name, len(frame), 'rows')
        digest(dest)


if __name__ == '__main__':
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
