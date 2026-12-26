# analysis.py와 코드를 나누지 않고 주요 값과 판정 수를 다시 센다
import csv,statistics as S
R=[r for r in csv.DictReader(open('cases.csv'))];K=[(r['world'],r['arm'],r['A'],r['seed'],r['task']) for r in R];assert len(K)==len(set(K))
def v(w,a,A,ts=None):
    o={}
    for r in R:
        if (r['world'],r['arm'],r['A'])==(w,a,str(A)) and (r['task']=='dead' or not ts or r['task'] in ts):o.setdefault(r['seed'],[]).append(float(r['right']))
    return {s:S.fmean(x) for s,x in o.items()}
def ci(x):x=list(x);h=4.5*S.stdev(x)/len(x)**.5;q=S.fmean(x);return q-h,q,q+h
L=['step4','step5','step6'];a=v('xor','new',8);c=v('chain','new',0,L);n=t=0
def T(name,x,lo=None,hi=None):
    global n,t;l,q,h=ci(x);ok=l>lo if lo is not None else h<hi;n+=ok;t+=1;print(name,f'{q:.1f} [{l:.1f}, {h:.1f}]',ok)
dif=lambda p,q:[p[s]-q[s] for s in p]
T('A8',a.values(),80);T('잇기',c.values(),70)
for A,x in zip((2,3,4,5,6,12,16),(80,80,80,80,80,70,60)):T(f'A{A}',v('xor','new',A).values(),x)
T('잇기-r9',dif(c,v('chain','r9',0,L)),50);T('A8-r9',dif(a,v('xor','r9',8)),-5)
for k,x in(('fast_learn',20),('short_delay',40),('strong_start',40)):T(k,dif(c,v('chain',k,0,L)),x)
for k,x in(('same_delay',20),('no_expect',20),('strong_stim',15),('cut',20)):T(k,dif(a,v('xor',k,8)),x)
T('mem32',v('mem32','new',0).values(),60);T('xor32',v('xor32','new',0,['seen']).values(),70);T('order',v('time','new',0,['order']).values(),85);T('gap',v('time','new',0,['gap']).values(),80)
T('new',v('xor32','new',0,['new']).values(),hi=20);T('b1',v('seq32','new',0,['all.b1']).values(),hi=50)
V={r['arm'] for r in R if 'x' in r['arm'] and r['arm'][-3:] in('0.7','1.4')};k=sum(S.fmean(v('xor',q,8).values())>70 and S.fmean(v('chain',q,0,L).values())>60 for q in V);print('변형',k,len(V));n+=k>=12;t+=1
print('지지',n,'/',t,'· 폭주',sum(int(r['dead']) for r in R))
print('잇기 시드마다',sorted(round(x) for x in c.values()));print('A8 시드마다',sorted(round(x) for x in a.values()))
