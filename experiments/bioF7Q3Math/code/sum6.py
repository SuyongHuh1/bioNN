import json,sys,statistics as st; from collections import defaultdict
D=defaultdict(dict)
for f in sys.argv[1:]:
    for j,o in json.load(open(f)): D[j[5],j[3],j[6]][j[0]]=dict(o)
for (g,mo,n),r in D.items():
    base=D[g,mo,'지금']; ks=sorted(set(r)&set(base)); d=[100*(r[s][100]['ok']-base[s][100]['ok']) for s in ks]
    f=lambda q,k=100: st.mean(r[s][k][q] for s in ks); se=2*st.stdev(d)/len(d)**.5 if len(d)>1 else 0
    print(g,mo,f'{n:10s}','n',len(ks),'ok %.1f -> %.1f'%(100*f('ok',0),100*f('ok')),'차이 %+.1f ± %.1f'%(st.mean(d),se),'purity %.3f extra %.2f blank %.3f cell %.3f cells %.0f F %.2f'%tuple(f(q) for q in('purity','extra','blank','cell','cells','F')))
