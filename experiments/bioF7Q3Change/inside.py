"""Looking into the Q3 circuit just before and just after the news: does A still hold a contact of its own, did it leave a mark, what do its cells say in this context. The worlds and histories of discord.py, companions of one voice."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from discord import *; from collections import Counter
def look(m,q):
    a,g=q['q'],q['g']; v_,u_=q['v'],(q['v']+q['d'])%V; O=voices(m,a,g); own=np.zeros(V); cell=np.zeros(V)
    for who,v,w,tie,*_ in O:
        if who<0: own[v]=max(own[v],w)
        else: cell[v]=max(cell[v],w*tie)
    mark=any(who==a for who,_,_,tie,_ in stood(m,a,g) if tie==2); n=sum(1 for o in O if o[0]>=0)
    # how many companions are tied to a cell of mine
    H=lambda c: {o[0] for gg in range(G) for o in voices(m,c,gg) if o[0]>=0}
    h=H(a); mates=np.mean([bool(H(c)&h) for c in q['mates']])
    Z=pulses(dict(Q=[(a,g,'')],s=m_s),m)[0,:,0]
    return dict(own_v=own[v_],own_u=own[u_],cell_v=cell[v_],cell_u=cell[u_],mark=float(mark),mates=mates,out_v=Z[v_],out_u=Z[u_])
def run(j):
    global m_s; s,k,n=j; m_s=s; r,kind,base,Q=world(s); o={}
    for sc in ('changed','exception'):
        D_=story(np.random.default_rng([s,k,n,0]),Q,sc,k,n,0.); put5(fair=1); m=Mem(A,G,s); m.live(base,8); m.live([],12); L=[]
        for t,ep in enumerate(D_):
            if t==k: L.append([look(m,q) for q in Q])
            m.live(ep,1); m.live([],4)
        L.append([look(m,q) for q in Q]); o[sc]=L
    return o
if __name__=='__main__':
    S=int(sys.argv[1]); keep={}
    for k,n in ((1,1),(1,3),(2,2),(4,1),(4,3)):
        with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(run,[(8000+i,k,n) for i in range(S)]))
        keep[f'{k}/{n}']=R; print(f'== {k} days together, {n} days of news   (own contact on v: share that has one, its strength | mark left | what my cells say: v, u | companions sharing a cell with me | pulse v, u | answers u)')
        for sc in ('changed','exception'):
            for i,w in enumerate(('before news','after news ')):
                X=[x for r in R for x in r[sc][i]]; f=lambda key: np.array([x[key] for x in X],float)
                print(f"  {sc:9s} {w}: own v {100*np.mean(f('own_v')>0):3.0f}% ({f('own_v').mean():.2f})  own u {100*np.mean(f('own_u')>0):3.0f}%  mark {100*f('mark').mean():3.0f}% | cells v {f('cell_v').mean():.2f} u {f('cell_u').mean():.2f} | mates {100*f('mates').mean():3.0f}% | pulse v {f('out_v').mean():5.0f} u {f('out_u').mean():5.0f} | u {100*np.mean(f('out_u')>f('out_v')):3.0f}%",flush=True)
        # split by whether A had let go before the news
        for sc in ('changed','exception'):
            for b in (0,1):
                P_=[(x['own_v']>0,y['out_u']>y['out_v'],y['own_v']>0) for r in R for x,y in zip(*r[sc]) if (x['own_v']>0)==bool(b)]
                if P_: print(f"     {sc}, {'still held its own contact' if b else 'had let go'} before the news: {len(P_)} cases, answers u {100*np.mean([p[1] for p in P_]):.0f}%, holds own v afterwards {100*np.mean([p[2] for p in P_]):.0f}%")
    Path(__file__).with_name('inside.json').write_text(json.dumps(keep,default=float))
