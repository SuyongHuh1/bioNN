"""Seed-paired redirect diagnostics. Argument: directory holding dev.csv and test.csv."""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'irregular'))
from future_stats import weights, interval, ci, csv, digest, np, pd

RNG = 20270211
MAIN = (0, 'noBB', 'both')
KEY = 'd mix env arm k'.split()
ARMS = 'native move half reverse recent once givenN givenM'.split()
STEPS = [1, 6, 24]
CELLS = set(product([0, 1], 'noBB noAA noBA noAB'.split(),
                    'both gridR burst'.split(), ARMS, STEPS))
COUNTS = 'pre sep0 graph sep ok pair seen a b c d0 sa sb sc sd ea eb ec ed'.split()
MAXIMA = 'privateMax localErr peak'.split()
METRICS = ('pre sep0 graph sep ok pair seen a b c d0 acc sa sb sc sd ea eb ec ed '
           'ms me j margin reach distinct stable up down sharedC sharedX '
           'privateMax localErr oldP peak pastRate interaction').split()
SUMMARY = 'ok pair interaction margin'.split()
EFFECTS = 'ok pair interaction seen margin ms me j sa sb sc sd a b c d0 reach sharedC sharedX pre'.split()
CONTRASTS = [('move', b) for b in ['native','half','reverse','recent','once']] + [
    ('once','native'), ('givenM','givenN')]


def load(path, start, nseed):
    z = pd.read_csv(path)
    assert len(z) == len(CELLS)*nseed == 576*nseed
    assert set(z.seed) == set(range(start, start+nseed))
    assert not z.duplicated(KEY + ['seed']).any()
    assert set(z[KEY].itertuples(index=False, name=None)) == CELLS
    assert np.isfinite(z[METRICS[:-1]].to_numpy()).all()
    for name in COUNTS + 'acc reach distinct stable up down oldP pastRate'.split():
        assert z[name].between(0, 1).all(), name
    assert z[MAXIMA].ge(0).all().all()
    # Restore the 12 role/polarity counts before deriving discrete contrasts.
    counts = (z[COUNTS]*12).round().astype(int)
    np.testing.assert_allclose(z[COUNTS], counts/12, atol=5.1e-7, rtol=0)
    z[COUNTS] = counts/12
    z['interaction'] = (counts.a-counts.b-counts.c+counts.d0)/12
    assert (z.ok <= z['pre seen pair sa sb sc sd ea eb ec ed'.split()].min(axis=1)).all()
    assert (z.pair <= z.a).all()
    assert (counts.pair + counts[['b','c','d0']].max(axis=1) <= 12).all()
    assert (z.pair <= z.acc + 1e-6).all()
    err = (z.margin - (z.ms-z.me)).abs()
    assert (err <= 2e-6*(1 + z.ms.abs() + z.me.abs())).all()
    print(path.name, len(z), 'rows, maximum margin residual', err.max())
    return z.sort_values(KEY + ['seed']).reset_index(drop=True)


def bounds(w, x, cols):
    assert len(x) == x.index.nunique() == 256 and x.index.is_monotonic_increasing
    vals = x[cols].to_numpy(dtype=float, copy=True)
    # Integer arithmetic prevents floating-point noise at the zero boundary.
    units = np.array([12 if c in COUNTS or c=='interaction' else 1 for c in cols])
    discrete = units > 1
    vals[:,discrete] = np.rint(12*vals[:,discrete])
    lo, hi = np.quantile(w @ vals, [.025,.975], axis=0) / units
    return {c+s: v for c,l,h in zip(cols,lo,hi) for s,v in [('L',l),('H',h)]}


def analyze(out):
    load(out/'dev.csv', 97001, 4)
    z = load(out/'test.csv', 97101, 256)
    w = weights(RNG)
    means, primary, effects, data = [], [], [], {}
    for key, rows in z.groupby(KEY, sort=False):
        x = rows.set_index('seed')[METRICS]
        n = int(x.ok.eq(1).sum())
        lo, hi = interval(n/256)
        rec = dict(zip(KEY, key))
        rec.update(N=n, lo=lo, hi=hi, passed=int(n>=205 and lo>.7))
        rec.update(x.mean().to_dict())
        rec.update({c+'Max': x[c].max() for c in MAXIMA})
        rec.update(bounds(w, x, SUMMARY))
        rec['partial'] = int(rec['pairL']>0 and rec['interactionL']>0)
        means.append(rec)
        if key[:3] == MAIN:
            extra = [c for c in METRICS if c not in SUMMARY]
            primary.append(dict(rec, **bounds(w, x, extra)))
            data[key[3:]] = x[EFFECTS]
            if key[3:] == ('move',6):
                print('move k=6', {c:rec[c] for c in ['ok','pair','interaction','partial','N','passed']})
    for k, (arm, control) in product(STEPS, CONTRASTS):
        x, y = data[arm,k], data[control,k]
        assert x.index.equals(y.index)
        delta = x-y
        rec = dict(zip(KEY, MAIN+(arm,k)))
        rec.update(control=control)
        rec.update(delta.mean().to_dict())
        rec.update(bounds(w, delta, EFFECTS))
        effects.append(rec)
        endpoint = {(1,'once','native'):'margin',(6,'move','native'):'ok'}.get((k,arm,control))
        if endpoint:
            lims = [rec[endpoint+'L'],rec[endpoint+'H']]
            np.testing.assert_allclose(lims, ci(w,delta[endpoint]), atol=1e-13)
            print(arm, '-', control, 'k', k, endpoint, rec[endpoint], *lims)
    paired = z[z.d.eq(MAIN[0]) & z.mix.eq(MAIN[1]) & z.env.eq(MAIN[2])]
    assert len(means)==576 and len(primary)==24 and len(effects)==21 and len(paired)==24*256
    csv(pd.DataFrame(means),out/'means.csv')
    csv(pd.DataFrame(primary),out/'primary.csv')
    csv(pd.DataFrame(effects),out/'effects.csv')
    csv(paired,out/'paired.csv')
    public = ['means.csv','primary.csv','effects.csv']
    assert sum((out/f).stat().st_size for f in public) <= 600000
    digest(out,['dev.csv','test.csv'] + public + ['paired.csv'])


if __name__ == '__main__':
    analyze(Path(sys.argv[1]))
