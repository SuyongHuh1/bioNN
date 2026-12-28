from lots import *
def t(j):
    i,k = j; w = draw(i); s = 5000+i; x = make(s,w); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**k}); out = []; nap = m.nap; off = ~np.eye(x['G'],dtype=bool)
    def look(z=1): nap(z); S = m.sheet()[off]; out.append((round(100*float(np.mean(S >= .5))),round(float(S.mean()),2),len(m.bundles())))
    m.nap = look; drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = Counter(); n = len(x['new'])
    for (a,g_),e in x['new']: o = m.read(a,g_); r['ok' if o == {(e[0],str(e[1]),str(e[2]))} else 'no' if not o else 'bad'] += 100/n
    return out,r
if __name__ == '__main__':
    V = eval(sys.argv[1]); P = [i for i in range(420,520) if draw(i)['chance'] == .2 and draw(i)['gap'] == 0 and draw(i)['naps'] >= 10]; print(len(P))
    with ProcessPoolExecutor(2) as ex: R = {v:list(ex.map(t,[(i,k) for i in P])) for v,k in V}
    for j,i in enumerate(P):
        print(i,{k:x for k,x in draw(i).items() if x != DEF[k]}); [print(f"   {v:8s} 맞음 {r[j][1]['ok']:5.1f} 침묵 {r[j][1]['no']:5.1f} 틀림 {r[j][1]['bad']:5.1f} | 이어짐%/평균/묶음 ",*r[j][0][::5],r[j][0][-1]) for v,r in R.items()]
