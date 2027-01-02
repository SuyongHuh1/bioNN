import csv,sys,collections,numpy as np
R=collections.defaultdict(dict)
for q in csv.DictReader(open(sys.argv[1])): R[q['world'],float(q['noise']),q['arm']][int(q['seed'])]=[float(v) for k,v in q.items() if k[0]=='L']
S=sorted(R['start',.05,'own']); r=np.random.default_rng(0); B=r.integers(len(S),size=(10000,len(S)))
A=lambda w,e,n:np.array([R[w,e,n][i] for i in S]); M=lambda w,e,n:A(w,e,n)[:,3:6].mean(1)     # lengths 4, 6, 8: never experienced
def line(t,v,ok):
    b=v[B].mean(1); m,l,h=v.mean(),*np.percentile(b,[2.5,97.5]); print(f'{"PASS" if ok(m,l,h) else "MISS"}  {t}: {100*m:.1f} [{100*l:.1f}, {100*h:.1f}]')
o=M('start',.05,'own'); D=lambda n:o-M('start',.05,n); ge=lambda x:lambda m,l,h:m>=x and l>0
print(len(S),'seeds; mean of lengths 4, 6, 8, percent'); print(f'own {100*o.mean():.1f}')
line('1 own - flow cut in the middle >= 20',D('off'),ge(.2))
line('2a own - same ties between other cells >= 20',D('twist'),ge(.2))
line('2b own - ties from other things >= 20',D('other'),ge(.2))
line('3a own - order shuffled within each round >= 10',D('shuf'),ge(.1))
line('3b own - whole life scrambled >= 10',D('mess'),ge(.1))
line('3c own - life lived backwards >= 20',D('back'),ge(.2))
for l in (.6,.7,.75,.8,.85,.9): line(f'4 own - equally slow cells {l}, lower > 0',D(f'slow{l}'),lambda m,l,h:l>0)
line('5a expectation from swapped ends <= 20',M('start',.05,'Fswap'),lambda m,l,h:m<=.2)
line('5b expectation from random ends 45..55',M('start',.05,'Floose'),lambda m,l,h:l>.45 and h<.55)
line('6 own - ties from swapped ends within 3',D('swap'),lambda m,l,h:l>-.03 and h<.03)
line('7a (negative) order-only world: own < 60',M('order',.05,'own'),lambda m,l,h:h<.6)
line('7b (negative) order-only world: own - scrambled life, upper < 0',M('order',.05,'own')-M('order',.05,'mess'),lambda m,l,h:h<0)
line('8 (negative) noise doubled: own - slow 0.8, upper <= 3',M('start',.1,'own')-M('start',.1,'slow0.8'),lambda m,l,h:h<=.03)
L=[1,2,3,4,6,8,12,16]
for w,e in (('start',.05),('order',.05),('start',.1)):
    print(f'\n{w}, cell noise {e}, L {L}')
    for (w_,e_,n) in R:
        if (w_,e_)==(w,e): print(f'  {n:9s}',' '.join('%5.1f'%(100*v) for v in A(w,e,n).mean(0)))
