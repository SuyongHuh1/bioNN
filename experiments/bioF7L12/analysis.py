import csv,sys,math
from collections import defaultdict
V=defaultdict(dict);M='steps full ends near stable cells links'.split();N={'8':8,'24':24,'32':32,'40':40,'later24':24,'shared8':8}
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'recall.csv')):
    for m in M:V[r['task'],r['arm'],r['rule'],m][r['seed']]=float(r[m])
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4*s,a+4*s
def d(t,a,b,m='steps',ra='all',rb='all'):
    A,B=V[t,a,ra,m],V[t,b,rb,m];return ci([A[k]-B[k] for k in A])
def say(n,txt,c,v=''):print(f'{n} {txt}: {c[0]:+.2f} [{c[1]:+.2f}, {c[2]:+.2f}] {v}')
def dn(c,z=0):return '지지' if c[2]<z else '기각' if c[1]>z else '미결'
def up(c,z=0):return '지지' if c[1]>z else '기각' if c[2]<z else '미결'
for t in N:
    print(t)
    for a in ('now','entry','cut','both'):
        for r in ('all','old','new','trace'):
            if V[t,a,r,'steps']:
                e={m:ci(list(V[t,a,r,m].values()))[0] for m in M};k=e['steps']/100*N[t]*15/(2 if r in('old','new') else 1)
                print(f'  {a:6s} {r:6s} '+' '.join(f'{m} {e[m]:.2f}' if m=='stable' else f'{m} {e[m]:.1f}' for m in M)+(f" kept {k:.0f} links/kept {e['links']/max(k,.01):.0f}" if r=='all' else ''))
print('판정 (steps, %p)')
for n,t in ((1,'24'),(1,'32'),(1,'40')):c=d(t,'both','now');say(n,f'{t}개 both-now',c,up(c))
for t in ('8','shared8'):c=d(t,'both','now');say(2,f'{t} both-now (>-8)',c,up(c,-8))
for o in ('entry','cut'):c=d('32','both',o);say(3,f'32개 both-{o}',c,up(c))
A=V['40','both','all','steps'];B=V['24','both','all','steps'];c=ci([A[k]*40/24-B[k]*.7 for k in A]);say(4,'남은 총량 40개 - 24개의 70%',c,up(c))
c=d('later24','both','now',ra='old',rb='old');say(5,'먼저 배운 것 both-now',c,up(c))
c=d('later24','both','now',ra='new',rb='new');say(6,'나중 것 both-now (>-8)',c,up(c,-8))
for t in ('8','24'):
    for a in ('now','both'):c=d(t,a,a,ra='trace');say(7,f'{t}개 {a} 방금 꺼진 무리 밀기-없음 (<+5)',c,dn(c,5))
c=d('32','both','now','stable');say(8,'32개 묶음의 안정 both-now',c,up(c))
