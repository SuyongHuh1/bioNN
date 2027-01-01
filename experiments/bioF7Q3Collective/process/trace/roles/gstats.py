exec(open('stats.py').read().split("d=read(")[0])
d=read("g")
for g in d.values():
 assert set(g)==set(range(31251,31501))
 for a in g.values():
    assert a[4]==a[10] and a[18]==a[27]
print('mode Ndiff Nnovel Nchain Pdiff Pevent Prel Pend Prun early late')
show(d,lambda a:[bits(a[10]),N(a),100*a[17]/8,bits(a[27]),100*a[29]/126,100*a[30]/21,100*a[31]/21,R(a),100*bits(a[32]&127)/7,100*bits(a[32]>>14)/7])
for k in [10,27]:
 assert all(bits(d['G24'][i][k])==bits(d['L24'][i][k]) for i in d['G24'])
 print('G0 vs G48 differing roles',k,mean([bits(d['G0'][i][k]^d['G48'][i][k]) for i in d['G0']]))
for p in ['G24']:
 for q in ['A24','L24']:
    print(p,q,'novel all relation',*[ci([f(a)-f(d[q][i]) for i,a in d[p].items()]) for f in [N,R,lambda a:100*a[30]/21]])
