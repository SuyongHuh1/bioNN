exec(open('stats.py').read().split("d=read(")[0])
d=read("early")
for g in d.values():
 assert set(g)==set(range(31001,31251))
 for a in g.values():
    assert a[4]==a[10] and a[18]==a[27]
print('mode Ndiff Nnovel Nchain Pdiff Pevent Prel Pend Prun early late')
show(d,lambda a:[bits(a[10]),N(a),100*a[17]/8,bits(a[27]),100*a[29]/126,100*a[30]/21,100*a[31]/21,R(a),100*bits(a[32]&127)/7,100*bits(a[32]>>14)/7])
for k in [10,27]:
 assert all(bits(d['H24'][i][k])==bits(d['J24'][i][k]) for i in d['H24'])
 print('H0 vs H48 differing roles',k,mean([bits(d['H0'][i][k]^d['H48'][i][k]) for i in d['H0']]))
for p in ['H24','G24']:
 for q in ['A24','J24']:
    print(p,q,'novel all relation',*[ci([f(a)-f(d[q][i]) for i,a in d[p].items()]) for f in [N,R,lambda a:100*a[30]/21]])
for k in 'WX':
 g=read('restore'+k)['A24']
 assert len(g)==150
 assert all(a[12:18]==a[-6:] for a in g.values())
 print(k,'mask=U1 W2 C4 R8')
 for j in range(16):
    print(j,mean([bits(a[36+6*j])*100/24 for a in g.values()]))
