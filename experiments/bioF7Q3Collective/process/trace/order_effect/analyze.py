"""Order and intervention effects. Run with the directory holding dev.csv and test.csv."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'irregular'))
from future_stats import weights, interval, ci, csv, digest, np, pd

RNG = 20270210
KEY = 'd mix arm order cut'.split()
MAIN = (0, 'noBB')
ARMS = ['native', 'self']
LONG = ['alt', 'block', 'shuffle', 'twin']
CUTS = {'SE': 'live bit readout weights all cold'.split(),
        **{order: 'live freeze cold both fixed'.split() for order in LONG}}
CELLS = [(d, mix, arm, order, cut)
         for d, mix, arm, order in product([0, 1], ['noBB', 'noAA', 'noBA', 'noAB'], ARMS, CUTS)
         for cut in CUTS[order]]
COUNTS = 'pre sep ok pair seen a b c d0'.split()
STEPS = 'write shift link'.split()
SE_ONLY = 'pulse flip opp mask edge eligible weight next absnext'.split()
SUMMARY = 'ok pair interaction j margin'.split()
EFFECTS = SUMMARY + 'absj ms me pulse flip mask edge weight next absnext'.split() + STEPS
METRICS = COUNTS + 'acc margin ms me j js je absj'.split() + STEPS + SE_ONLY + ['diffP', 'interaction']


def load(path, first, nseed):
    z = pd.read_csv(path)
    assert len(z) == nseed * len(CELLS) == nseed * 416
    assert set(z.seed) == set(range(first, first+nseed))
    assert not z.duplicated(KEY + ['seed']).any()
    assert set(z[KEY].itertuples(index=False, name=None)) == set(CELLS)
    assert np.isfinite(z[METRICS[:-1]].to_numpy()).all()
    for name in COUNTS + 'acc flip opp mask edge eligible diffP'.split():
        assert z[name].between(0, 1).all(), name
    # Recover integer counts to prevent a rounded 1/12 from turning a
    # zero interaction into a positive one at the preregistered boundary.
    counts = (12*z[COUNTS]).round().astype(int)
    np.testing.assert_allclose(z[COUNTS], counts/12, atol=5.1e-7, rtol=0)
    z[COUNTS] = counts/12
    # Within a cut, compare the actual output symbol to shuffle in all 48 cells.
    changes = (48*z.diffP).round().astype(int)
    np.testing.assert_allclose(z.diffP, changes/48, atol=5.1e-7, rtol=0)
    assert changes[z['order'].isin(['SE', 'shuffle'])].eq(0).all()
    z['diffP'] = changes/48
    z['interaction'] = (counts.a-counts.b-counts.c+counts.d0)/12
    assert (z.ok <= z[['pre', 'seen', 'pair']].min(axis=1)).all()
    assert (counts.pair <= counts.a).all()
    assert (counts.pair + counts[['b', 'c', 'd0']].max(axis=1) <= 12).all()
    assert (z.pair <= z.acc + 1e-6).all()
    se = z['order'].eq('SE')
    assert z.loc[~se, STEPS + SE_ONLY].eq(0).all().all()
    assert z[['absj', 'absnext']].ge(0).all().all()

    def identity(name, terms):
        # Allow for the precision of the independently printed components.
        err = (terms.sum(axis=1)-z.loc[terms.index, name]).abs()
        assert (err <= 2e-6*(1+terms.abs().sum(axis=1))).all(), (name, err.max())
        return err.max()

    m = identity('margin', z[['ms', 'me']].mul([1, -1]))
    j = identity('j', z[['js', 'je']].mul([1, -1]))
    parts = identity('j', z.loc[se, STEPS])
    print(path.name, len(z), 'rows, max residuals margin, j, SE stages', m, j, parts)
    return z.sort_values(KEY + ['seed']).reset_index(drop=True)


def bounds(w, frame, cols):
    assert len(frame) == frame.index.nunique() == 256 and frame.index.is_monotonic_increasing
    values = frame[cols].to_numpy(dtype=float, copy=True)
    # Bootstrap discrete endpoints on the integer scale, including paired
    # differences and differences of differences, then restore proportions.
    units = np.array([48 if c == 'diffP' else 12 if c in COUNTS or c == 'interaction'
                      else 1 for c in cols])
    discrete = units > 1
    values[:, discrete] = np.rint(units[discrete]*values[:, discrete])
    lo, hi = np.quantile(w @ values, [.025, .975], axis=0) / units
    return {name+suffix: value for name, l, h in zip(cols, lo, hi)
            for suffix, value in [('L', l), ('H', h)]}


def contrasts(w, data):
    rows = []

    def compare(arm, order, cut, control_order, control_cut, contrast, delta):
        assert delta.notna().all().all()
        row = dict(zip(KEY, MAIN+(arm, order, cut)))
        row.update(control_order=control_order, control_cut=control_cut, contrast=contrast)
        row.update(delta.mean().to_dict())
        row.update(bounds(w, delta, EFFECTS))
        if (arm, order, cut, control_cut) == ('native', 'SE', 'live', 'bit'):
            np.testing.assert_allclose([row['jL'], row['jH']], ci(w, delta.j), atol=1e-13)
            print('native SE live - bit j', row['j'], row['jL'], row['jH'])
        rows.append(row)

    for arm in ARMS:
        for order, cuts in CUTS.items():
            live = data[arm, order, 'live']
            for cut in cuts[1:]:
                compare(arm, order, 'live', order, cut, 'cut', live-data[arm, order, cut])
        for control in ['alt', 'block', 'twin']:
            diffs = {}
            for cut in ['live', 'fixed']:
                diffs[cut] = data[arm, 'shuffle', cut]-data[arm, control, cut]
                compare(arm, 'shuffle', cut, control, cut, 'order', diffs[cut])
            # (shuffle - control) under live minus the same contrast under fixed.
            compare(arm, 'shuffle', 'live', control, 'fixed', 'order_by_cut',
                    diffs['live']-diffs['fixed'])
    assert len(rows) == 60
    return pd.DataFrame(rows)


def analyze(out):
    load(out/'dev.csv', 96001, 4)
    z = load(out/'test.csv', 96101, 256)
    w = weights(RNG)
    means, primary, data = [], [], {}
    for key, v in z.groupby(KEY, sort=False):
        x = v.set_index('seed')[METRICS]
        n = int(x.ok.eq(1).sum())
        lo, hi = interval(n/256)
        row = dict(zip(KEY, key))
        row.update(N=n, lo=lo, hi=hi, passed=int(n >= 205 and lo > .7))
        row.update(x.mean().to_dict())
        row.update(bounds(w, x, SUMMARY))
        row['partial'] = int(row['pairL'] > 0 and row['interactionL'] > 0)
        means.append(row)
        if key[:2] == MAIN:
            extra = [name for name in METRICS if name not in SUMMARY]
            primary.append(dict(row, **bounds(w, x, extra)))
            data[key[2:]] = x[EFFECTS]
            if key[3:] == ('shuffle', 'live'):
                print(key[2], 'shuffle live ok', row['ok'], row['okL'], row['okH'],
                      'pair', row['pair'], 'interaction', row['interaction'],
                      'j', row['j'], 'margin', row['margin'], 'N', n, 'partial', row['partial'])
    paired = z.loc[z.d.eq(MAIN[0]) & z.mix.eq(MAIN[1])]
    assert len(means) == 416 and len(primary) == 52 and len(paired) == 52*256
    effects = contrasts(w, data)
    csv(pd.DataFrame(means), out/'means.csv')
    csv(pd.DataFrame(primary), out/'primary.csv')
    csv(effects, out/'effects.csv')
    csv(paired, out/'paired.csv')
    public = ['means.csv', 'primary.csv', 'effects.csv']
    assert sum((out/name).stat().st_size for name in public) <= 650000
    digest(out, ['dev.csv', 'test.csv'] + public + ['paired.csv'])


if __name__ == '__main__':
    analyze(Path(sys.argv[1]))
