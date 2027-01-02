"""Four-world outcomes, paired at the seed level. Run with BUILD/ge."""
from pathlib import Path
from functools import lru_cache
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'irregular'))
from future_stats import weights, interval, limits, ci, csv, digest, np, pd

RNG = 20270209
KEY = ['d', 'mix', 'layer', 'arm', 'point']
MAIN = (0, 'noBB', 'both')
POINTS = 'h1 hBefore hAfter h6 h12 h24 nBefore nAfter n6 n24 n64'.split()
LAYERS = 'gridR iidR bothR iid both skew burst mix both08'.split()
ARMS = 'native self late off givenN givenS'.split()
PER_GROUP = ('eSeen pSeen eFirst pre sep0 graph sep pair ok seenOK a b c d0 '
             'allA allB allC allD stable lost gain changed').split()
CHECK_CI = ['ok', 'pair', 'interaction']
EXTRA_CI = ('pAcc seenOK a b c d0 changed other eSeen pSeen eFirst stable lost gain '
            'allA allB allC allD pre sep0 graph sep writes t').split()
EFFECTS = CHECK_CI + ['pAcc', 'seenOK', 'a', 'b', 'c', 'd0', 'writes']

def load(path, first, nseed):
    z = pd.read_csv(path)
    assert len(z) == 1628*nseed and set(z.seed) == set(range(first, first+nseed))
    assert np.isfinite(z.select_dtypes('number')).all().all()
    assert not z.duplicated(['seed'] + KEY).any()
    assert set(z.point) == set(POINTS) and set(z.layer) == set(LAYERS)
    assert set(z.arm) == set(ARMS) and set(z.mix) == {'noBB','noAA','noBA','noAB'}
    assert set(z.d) == {0, 1}
    main = z.d.eq(0) & z.mix.eq('noBB') & z.layer.eq('both')
    assert z.loc[~main,'arm'].isin(ARMS[:2]).all()
    assert z.n.isin([0,12]).all()
    fixed = z.loc[~z.point.str.endswith(('Before','After'))]
    assert fixed.n.eq(12).all() and fixed.t.eq(12*fixed.point.str[1:].astype(int)).all()
    assert z.t.between(z.n,64*z.n).all()
    for key in ['eSeen','pSeen','eFirst']:
        assert z[key].isin([0,12]).all(), key
    for key in PER_GROUP:
        assert z[key].between(0, z.n).all(), key
    assert z.other.between(0, 4*z.n).all() and z.pAcc.between(0, 4*z.n).all()
    assert (z.ok <= z[['pre','pair','seenOK','allA','allB','allC','allD']].min(axis=1)).all()
    assert (z.graph<=z.sep0).all()
    assert (z.pair<=z.a).all() and (z.pair<=z.changed).all()
    assert (4*z.pair<=z.pAcc).all()
    assert (z.pAcc+z.other<=4*z.n).all()
    # A is correct on "new", B/C/D on "old". A third answer can never be right.
    binary = z.a+3*z.n-z.b-z.c-z.d0
    assert z.pAcc.between(binary-z.other,binary).all()
    assert (z.pair + z[['b','c','d0']].max(axis=1)<=z.n).all()
    hidden = z.point.str.startswith('h')
    assert z.loc[hidden,'pSeen'].eq(0).all()
    same = z[z.pSeen.eq(0) & z.eSeen.eq(0)]
    assert same[['pair','ok','changed']].eq(0).all().all()
    assert (same.a.eq(same.b) & same.c.eq(same.d0)).all()
    assert z.loc[z.point.isin(['h1','hBefore']),'eSeen'].eq(0).all()
    ix = ['seed'] + KEY[:-1]
    for prefix,col in [('h','eSeen'),('n','pSeen')]:
        before = z[z.point.eq(prefix+'Before')].set_index(ix).sort_index()
        after = z[z.point.eq(prefix+'After')].set_index(ix).sort_index()
        assert before.n.equals(after.n) and (before.t+before.n).equals(after.t)
        assert before[col].eq(0).all() and after[col].eq(after.n).all()
    early = z[z.point.eq('n24')].set_index(ix).sort_index()
    late = z[z.point.eq('n64')].set_index(ix).sort_index()
    assert z.loc[~z.point.eq('n64'),['stable','lost','gain']].eq(0).all().all()
    assert early.ok.equals(late.stable+late.lost) and late.ok.equals(late.stable+late.gain)
    assert (late.stable+late.lost+late.gain<=late.n).all()
    oracle = z[z.arm.isin(['givenN','givenS'])]
    for key in ['sep0','graph','sep']:
        assert oracle[key].equals(oracle.n),key
    z = z.sort_values(KEY+['seed']).reset_index(drop=True)
    for k in 'n t eSeen pSeen eFirst sep0 graph sep'.split():
        a, b = (z.loc[z.arm.eq(arm),k].to_numpy() for arm in ARMS[:2])
        assert np.array_equal(a,b), k
    for arm in ['self','givenS','off']:
        v = z[z.arm.eq(arm)]
        assert v.writes.eq(48*(1635*v.n+v.t)).all(),arm
    assert z.writes.between(48*(1635*z.n+z.t),144*(1635*z.n+z.t)).all()
    return z

@lru_cache(maxsize=8)
def resampling(n):
    if n == 256:
        return weights(RNG)
    # Only event-relative endpoints can lack seeds. Resample the eligible
    # paired seeds, report their number, never filter a fixed-time endpoint.
    choices = np.random.default_rng(RNG).integers(n, size=(10000,n))
    return np.array([np.bincount(row, minlength=n) for row in choices])/n

def bounds(frame, cols):
    if frame.empty:
        return {c+s:np.nan for c in cols for s in ['L','H']}
    values = frame[cols].to_numpy(float)
    if np.all(values==values[0]):
        lo = hi = values[0]
    else:
        lo,hi = np.quantile(resampling(len(frame))@values,[.025,.975],axis=0)
    return {c+s:x for c,l,h in zip(cols,lo,hi) for s,x in [('L',l),('H',h)]}

def analyze(out):
    load(out/'dev.csv', 95001, 4)
    z = load(out/'test.csv', 95101, 256)
    print('validated seeds 4 + 256, rows/seed 1628')
    valid = z.n.where(z.n>0)
    z['joint'] = z.ok.eq(12).astype(int)
    z['writes'] = z.writes/(4*(1635*valid+z.t))
    z['interaction'] = (z.a-z.b-z.c+z.d0)/valid
    z[['other','pAcc']] = z[['other','pAcc']].div(4*valid,axis=0)
    cols = ['t'] + PER_GROUP
    z[cols] = z[cols].div(valid,axis=0)
    all_cols = cols + ['interaction','other','pAcc','writes','joint']
    summary,primary,store = [],[],{}
    # All event-relative rates condition on reaching the event.
    # N counts strict, complete successes. A missed event never counts as one.
    for key,v in z.groupby(KEY,sort=False):
        assert len(v)==256 and v.seed.is_monotonic_increasing
        x = v.loc[v.n>0].set_index('seed')
        n = len(x)
        rec = dict(zip(KEY,key))
        rec.update(valid=n,reach=n/256,N=int(x.joint.sum()))
        lo,hi = interval(rec['N']/256) if n==256 else limits(n,rec['N'])
        rec.update(lo=lo,hi=hi,passed=int(n==256 and rec['N']>=205 and lo>.7))
        rec.update(x[all_cols].mean().to_dict())
        rec.update(bounds(x,CHECK_CI))
        rec['partial'] = int(rec['pairL']>0 and rec['interactionL']>0)
        summary.append(rec)
        if key[:3] == MAIN:
            primary.append(dict(rec, **bounds(x, EXTRA_CI)))
        if key[:3]==MAIN or key[-1]=='h12':
            store[key]=x[EFFECTS+['joint']]
    means=pd.DataFrame(summary)
    csv(means,out/'means.csv')
    csv(pd.DataFrame(primary),out/'primary.csv')
    effects=[]
    for key,x in store.items():
        d,mix,layer,arm,point = key
        controls = {'self':['native']}
        if key[:3]==MAIN:
            controls.update(self=['native','late'],late=['native'],givenS=['givenN'])
        for control in controls.get(arm,[]):
            y = store[d,mix,layer,control,point]
            assert x.index.equals(y.index)
            delta=x-y
            if key == MAIN+('self','h12') and control == 'native':
                expected=ci(resampling(256), delta.ok)
            effect=dict(zip(KEY,key))
            effect.update(control=control,valid=len(delta))
            effect.update(delta.mean().to_dict())
            effect.update(bounds(delta,EFFECTS+['joint']))
            effects.append(effect)
    e=pd.DataFrame(effects)
    csv(e,out/'effects.csv')
    sel=z.d.eq(0)&z.mix.eq('noBB')&z.layer.eq('both')&z.point.eq('h12')
    csv(z[sel],out/'paired.csv')
    main=means.query("d==0 and mix=='noBB' and layer=='both' and point=='h12'")
    for _,s in main.iterrows():
        print(s.arm, 'ok', round(s.ok,9), 'complete', s.N, 'partial', s.partial)
    p=e.query("d==0 and mix=='noBB' and layer=='both' and point=='h12' "
              "and arm=='self' and control=='native'").iloc[0]
    np.testing.assert_allclose([p.okL,p.okH], expected, atol=1e-14)
    print('h12 self-native',round(p.ok,9),round(p.okL,9),round(p.okH,9),
          'self' if p.okL>0 else 'native' if p.okH<0 else 'unresolved')
    digest(out,['dev.csv','test.csv','means.csv','effects.csv','primary.csv','paired.csv'])

if __name__=='__main__':
    analyze(Path(sys.argv[1]))
