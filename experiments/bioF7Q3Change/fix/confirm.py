import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); from fixed import *
SETS={'as it was':(.4,1.),'fixed':(.12,.5)}; RH=(0,.2,.4)
def one5(s):
    o=five(s,CELLS,SETS,RH); r,kind,base,Q=world(s)
    for k,n in CELLS:
        for rho in RH:
            for sc in SC:
                D_=story(np.random.default_rng([s,k,n,int(100*rho)]),Q,sc,k,n,rho)
                for x,a_ in tables(base,D_,Q).items(): o[f'{k}/{n}|{rho}|{sc}|{x}']=[int(y==((q['v']+q['d'])%V if sc=='changed' else q['v'])) for y,q in zip(a_,Q)]
    return o
if __name__=='__main__':
    from gain import WORLD
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R=list(ex.map(one5,range(8400,8430))); names=[*SETS,'table, latest words of companions','table, one bit','log']; show5(R,names,CELLS,RH)
        b=lambda x,rho: np.array([np.mean([np.array(w[f'{k}/{n}|{rho}|changed|{x}'])*np.array(w[f'{k}/{n}|{rho}|exception|{x}']) for k,n in CELLS]) for w in R])*100
        for y in ('as it was','table, one bit','log'): print('fixed minus',y,'|',' '.join(f'{rho}: {(d:=b("fixed",rho)-b(y,rho)).mean():+.1f} ± {1.96*d.std(ddof=1)/len(d)**.5:.1f}' for rho in RH),flush=True)
        RL=list(ex.map(lives,[(3300+i,w,SETS) for w in WORLD for i in range(12)])); showL(RL,SETS)
        for kind in world_.KIND:
            d=[]
            for i in range(12): z=[RL[j*12+i][1] for j in range(len(WORLD))]; d.append(100*np.mean([o['fixed'][kind][0]/o['fixed'][kind][1]-o['as it was'][kind][0]/o['as it was'][kind][1] for o in z if o['fixed'][kind][1]]))
            print(f'   {kind}: {np.mean(d):+.1f} ± {1.96*np.std(d,ddof=1)/12**.5:.1f}')
    (F_/'confirm.json').write_text(json.dumps(dict(five=R,lives=RL)))
