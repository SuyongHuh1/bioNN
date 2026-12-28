"""Groups that come one after another. Which seeds fail, and what do the sheet and the bundles look like after each night?"""
from battery import *
def t(j):
    s,k = j; n = next(z for z in SIT if '차례로' in z); x = SIT[n](s); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**x['net'],**k}); out = []; nap = m.nap; ok = lambda P: 100*st.mean(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)
    def look(z=1): nap(z); S = m.sheet(); B = m.bundles(); out.append((round(100*float(np.mean(S[~np.eye(x['G'],dtype=bool)] >= .5))),len(B),max(map(len,B.values()),default=0),round(ok(x['seen'])),round(ok(x['new']))))
    m.nap = look; drive(m,x['ep'],random.Random(s*7+2),**x['kw']); return s,out
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for s,o in ex.map(t,[(s,{}) for s in list(range(8))+[1070000,1070001,1070002,1070003]]): print(s,'(이어짐%, 묶음, 최대, 겪은, 새)',o,flush=True)
