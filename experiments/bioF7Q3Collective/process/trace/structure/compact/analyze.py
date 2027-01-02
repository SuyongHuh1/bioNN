"""Paired seed-level analysis. Run with input directory and aggregate output directory."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np
import pandas as pd


SEEDS = np.arange(98101, 98357)
RNG = 20270212
MAIN = (0, 'noBB', 'both')
KEY = 'd mix env arm point'.split()
ARMS = 'native split direct pair thin early free q6 q8 q10 q12'.split()
POINTS = 'first e1 e6 e24 mix12 mix24 all64'.split()
GRID = set(product((0, 1), 'noBB noAA noBA noAB'.split(),
                   'gridR both burst'.split(), ARMS, POINTS))
TWELFTHS = 'pre graph sep pair ok seen'.split()
RATES = TWELFTHS + 's e p a b c d0 sb sd'.split()
METRICS = RATES + 'tie reads writes changes clip peak move flips'.split()
CI = 'ok pair s e p sb sd'.split()
CONTRASTS = [('q8', 'split'), ('thin', 'pair'), ('direct', 'split'),
             ('pair', 'split'), ('thin', 'direct'), ('q8', 'thin'),
             ('q6', 'thin'), ('q10', 'thin'), ('q12', 'thin'),
             ('free', 'thin'), ('early', 'thin'), ('q8', 'native')]


def load(path):
    x = pd.read_csv(path, dtype={name: 'category' for name in KEY[1:]})
    assert set(x.columns) == set(['seed'] + KEY + METRICS)
    assert len(x) == len(GRID)*len(SEEDS) == 473088
    np.testing.assert_array_equal(np.sort(x.seed.unique()), SEEDS)
    assert not x.duplicated(['seed'] + KEY).any()
    assert set(x[KEY].drop_duplicates().itertuples(index=False, name=None)) == GRID
    for name in METRICS:
        assert np.isfinite(x[name]).all() and x[name].ge(0).all(), name
        if name in RATES:
            assert x[name].le(1).all(), name
        if name in TWELFTHS:
            exact = np.rint(12*x[name])/12
            np.testing.assert_allclose(x[name], exact, rtol=0, atol=5.1e-7)
            x[name] = exact
    assert (x.ok <= x[['pre', 'pair', 'seen']].min(axis=1)).all()
    # The E target differs between the matched worlds before any E observation.
    assert x.loc[x.point.eq('first'), 'ok'].eq(0).all()
    print(path.name, len(x), 'rows,', len(SEEDS), 'seeds')
    return x


def weights():
    n = len(SEEDS)
    idx = np.random.default_rng(RNG).integers(n, size=(10000, n))
    return np.array([np.bincount(row, minlength=n) for row in idx])/n


def bounds(w, rows):
    # Each row represents one seed, never one of its twelve role/polarity settings.
    np.testing.assert_array_equal(rows.index.to_numpy(), SEEDS)
    v = rows[CI].to_numpy(dtype=float, copy=True)
    units = np.array([12 if name in TWELFTHS else 1 for name in CI])
    # Preserve exact zero for discrete paired differences on the decision boundary.
    discrete = units == 12
    v[:, discrete] = np.rint(12*v[:, discrete])
    lo, hi = np.quantile(w @ v, [.025, .975], axis=0)/units
    return {name + suffix: value for name, l, h in zip(CI, lo, hi)
            for suffix, value in [('L', l), ('H', h)]}


def digest(path):
    with path.open('rb') as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1 << 20), b''):
            h.update(block)
    print(h.hexdigest(), path.name, sep='  ')


def analyze(source, out):
    path = source/'test.csv'
    x = load(path)
    x['complete'] = x.ok.eq(1)
    groups = x.groupby(KEY, observed=True, sort=True)
    means = groups[METRICS].mean()
    means['N'] = groups['complete'].sum()
    means['peakMax'] = groups['peak'].max()
    assert len(means) == len(GRID) == 1848 and groups.size().eq(len(SEEDS)).all()
    print('maximum N', int(means.N.max()), '/', len(SEEDS))
    primary, effects, data = [], [], {}
    w = weights()
    mask = (x.d == MAIN[0]) & (x.mix == MAIN[1]) & (x.env == MAIN[2])
    for (arm, point), block in x.loc[mask].groupby(KEY[3:], observed=True, sort=True):
        key = MAIN + (arm, point)
        rows = block.set_index('seed')[METRICS].sort_index()
        data[arm, point] = rows
        rec = dict(zip(KEY, key))
        rec.update(means.loc[key].to_dict())
        rec['N'] = int(rec['N'])
        rec.update(bounds(w, rows))
        primary.append(rec)
        if point == 'e6' and arm in ('q8', 'split', 'thin'):
            print(arm, point, 'N', rec['N'], '/', len(SEEDS), 'ok', rec['ok'])
    for point, (arm, control) in product(POINTS, CONTRASTS):
        left, right = data[arm, point], data[control, point]
        assert left.index.equals(right.index)
        delta = left - right
        rec = dict(zip(KEY, MAIN + (arm, point)))
        rec['control'] = control
        rec.update(delta.mean().to_dict())
        rec.update(bounds(w, delta))
        effects.append(rec)
        if point == 'e6' and arm == 'q8' and control in ('split', 'thin'):
            print(arm, '-', control, point, 'ok', rec['ok'], rec['okL'], rec['okH'])
    assert len(primary) == 77 and len(effects) == 84
    out.mkdir(exist_ok=True, parents=True)
    digest(path)
    for name, frame in [('means', means.reset_index()),
                        ('primary', pd.DataFrame(primary)),
                        ('effects', pd.DataFrame(effects))]:
        dest = out/(name + '.csv')
        frame.to_csv(dest, index=False, float_format='%.8g')
        print(dest.name, len(frame), 'rows')
        digest(dest)


if __name__ == '__main__':
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
