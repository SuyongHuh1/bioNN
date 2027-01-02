import csv,sys,collections,numpy as np
R=collections.defaultdict(dict)
for q in csv.DictReader(open(sys.argv[1])):
    R[q['world'],q['arm'],float(q['noise'])][int(q['seed'])]=[float(v) for k,v in q.items() if k[0]=='L']
S=sorted(R['start','own',0.]); L=[1,2,3,4,6,8,12,16]; A=lambda w,n,e=0.:np.array([R[w,n,e][i] for i in S]); r=np.random.default_rng(0); B=r.integers(len(S),size=(10000,len(S)))
def ci(v): m=v[B].mean(1); return v.mean(),*np.percentile(m,[2.5,97.5])
def line(t,v,ok): m,l,h=ci(v); print(f'{"PASS" if ok(m,l,h) else "MISS"}  {t}: {100*m:.2f} [{100*l:.2f}, {100*h:.2f}]')
o=A('start','own'); i=3; D=lambda n:o[:,i]-A('start',n)[:,i]
print(len(S),'seeds; length 4 (never experienced), no noise, percent')
line('1 own - flow cut in the middle >= 15',D('off'),lambda m,l,h:m>=.15 and l>0)
line('2a own - same ties turned >= 10',D('twist'),lambda m,l,h:m>=.10 and l>0)
line('2b own - ties from other things >= 10',D('other'),lambda m,l,h:m>=.10 and l>0)
line('3 own - none, mean of lengths 4,6,8 > 0',(o-A('start','none'))[:,3:6].mean(1),lambda m,l,h:l>0)
line('4a expectation from swapped ends <= 25',A('start','Fswap')[:,i],lambda m,l,h:m<=.25)
line('4b expectation from random ends 45..55',A('start','Floose')[:,i],lambda m,l,h:l>.45 and h<.55)
line('5a (negative) own - ties from shuffled episodes within 2',D('shuf'),lambda m,l,h:l>-.02 and h<.02)
line('5b (negative) own - ties from fully scrambled life within 2',D('mess'),lambda m,l,h:l>-.02 and h<.02)
line('6 (negative) own - uniformly slow .85 cell, upper <= 3',D('slow0.85'),lambda m,l,h:h<=.03)
line('7 (negative) order-only world, own 45..55',A('order','own')[:,i],lambda m,l,h:l>.45 and h<.55)
for w in ('start','order'):
    for e in (0.,.5):
        print(f'\n{w}, noise {e}, L {L}')
        for (w_,n,e_) in R:
            if (w_,e_)==(w,e): print(f'  {n:9s}',' '.join('%5.1f'%(100*v) for v in A(w,n,e).mean(0)))
