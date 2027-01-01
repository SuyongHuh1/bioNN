import json, numpy as np; from pathlib import Path; H=Path(__file__).parent
R={o['seed']:o for o in map(json.loads,open(H/'lives.jsonl'))}; Q={o['seed']:o for o in (json.loads(l) for l in open(H/'rule.txt') if l[0]=='{')}; S=sorted(R); ok=lambda k: np.array([R[s][k+' right'] for s in S]); b=ok('changed')&ok('exception'); q=np.array([Q[s]['both'] for s in S])
print('세계',len(S)); print('1 둘 다 맞힘',b.sum(),'(변화',ok('changed').sum(),'예외',ok('exception').sum(),')'); d=b-q; print('2 규칙 모형과의 차이 %.1f±%.1f점 (회로 %.1f, 규칙 %.1f)'%(100*d.mean(),100*d.std(ddof=1)/len(d)**.5,100*b.mean(),100*q.mean()))
E=np.array([R[s][w+' err'] for s in S for w in ('changed','exception')]); print('3 틀린 만큼의 오차 평균 %.3f, 가장 큰 것 %.3f'%(E[:,0].mean(),E[:,1].max())); print('4 바탕의 기억 %.1f%%'%(100*np.mean([R[s]['base'] for s in S])))
for s in S:
    for w in ('changed','exception'):
        o=R[s]
        if not o[w+' right']: print('틀림',s,w,'v',o['v'],'u',o['u'],'답',o[w],'소식 직전 접점 %.2f 끝 %.2f'%(o[w+' before'][0],o[w+' end']),'규칙 모형이 맞힌 비율 %.2f'%Q[s][w],'들은 말',[[x[2] for x in ep if x[0]!=0] for ep in o[w+' said']])
