"""Where do a one-faced bundle's words about the other face come from? Its contacts there, by what was lit for and against when they were made."""
from face import *
for seed in (0,1):
    x = SIT['맥락에 따라 무리가 다름'](seed); m = Local(x['A'],x['G'],x['width'],seed,line=0); keep = []; t0 = Counter()
    nap0 = m.nap; days = []
    def nap(k=1):
        o,w = m.look(); days.append(('밤 전',{(int(z[0])-m.A,int(z[3]),int(z[1]),int(z[2])) for z,s in zip(o,w) if z[0] >= m.A and s > 8},m.bundles())); nap0(k); o,w = m.look(); days.append(('밤 뒤',{(int(z[0])-m.A,int(z[3]),int(z[1]),int(z[2])) for z,s in zip(o,w) if z[0] >= m.A and s > 8},m.bundles()))
    m.nap = nap; drive(m,x['ep'],random.Random(seed*7+2)); T,F,K = groups(x)
    def foreign(S,B):
        n = f = 0
        for q,M in B.items():
            if len(M) < 4: continue
            pf,pb = (Counter(L[a] for a in M).most_common(1)[0][1]/len(M) > .85 for L in (F,K))
            if pf == pb: continue
            f += 4; n += len({g for (u,g,_,_) in S if u == q and (g >= 4) == pf})
        return f'{100*n/max(1,f):.0f}'
    print('시드',seed,'한 얼굴 묶음이 남의 얼굴에서 말하는 %:',' '.join(f'{k} {foreign(S,B)}' for k,S,B in days))
    # (counts of what was lit when a contact was made: see born.txt; the probe was taken out of the circuit again)
    o,w = m.look(); B = m.bundles(); H = Counter(); S = defaultdict(list)
    for z,s in zip(o,w):
        q = int(z[0])-m.A; g = int(z[3])
        if q < 0 or s <= 8 or len(B.get(q,())) < 4: continue
        pf,pb = (Counter(L[a] for a in B[q]).most_common(1)[0][1]/len(B[q]) > .85 for L in (F,K))
        if pf != pb and (g >= 4) == pf: v = 100*sum(T[a,g] == ((7,21)[z[2]],int(z[4]),int(z[5])) for a in B[q])/len(B[q]); H[min(4,int(v//20))] += 1; S[min(4,int(v//20))].append(float(s))
    print('  남의 얼굴에서 하는 말이 맞는 구성원 비율:',' | '.join(f'{20*k}~{20*k+20}%: {H[k]}개(세기 {st.mean(S[k]):.0f})' for k in sorted(H)))
