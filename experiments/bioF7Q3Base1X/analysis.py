import csv,statistics as st,math,collections,sys
from measure import jobs
D=collections.defaultdict(dict)
for r in (r for i in '01' for r in csv.DictReader(open('cases'+i+'.csv'))):
    a=r['arm'];s=r['seed'];k=(s,int(r['reverse']))
    assert k not in D[a] and None not in r
    assert set(r['bits'])<=set('10ts') and len(r['bits'])==80*(1-int(r['dead']))
    assert dict(jobs)[s]==r['table']
    D[a][k]=r
assert len(D)==26 and all(len(v)==32 for v in D.values())
def arr(a,col='1',rev=0):
    rows=[D[a][s,rev] for s,_ in jobs]
    if col in ['1','s','t','0']:return [r['bits'].count(col)*1.25 for r in rows]
    return [float(r[col]) if col!='exc' else float(r['a'])+float(r['b']) for r in rows]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def test(n,x,t,less=False):
    m=st.mean(x);h=4.5*st.stdev(x)/math.sqrt(len(x))
    l,r=m-h,m+h
    ans='미결' if len(x)<12 or l<=t<=r else '지지' if (l>t)!=less else '기각'
    print(f"- {n} {'<' if less else '>'} {t} → {m:.2f} [{l:.2f}, {r:.2f}] {ans}")
print('# 교차 진단\n\n|조건|정방향 %|침묵 %|역방향 %|첫 발화|둘째 발화|직접 세기|도착 합|동시|최대 여유|문턱|빠른 억제|')
print('|---'+'|---:'*11+'|')
for a in D:
    vals=[arr(a),arr(a,'s'),arr(a,'1',1)]+[arr(a,k) for k in ['first','second','weight','exc','overlap','margin','threshold','fast']]
    print('|'+a+'|'+'|'.join('%.4f'%st.mean(x) for x in vals)+'|')
print('\n## 판정\n')
f='0000';o='1111'
test(f,arr(f),75)
for a,b,t in [(f,o,70)]+[(k,o,20) for k in ('1000','1011','1101')]+[(f,k,20) for k in ('0111','0100','0010')]+[('Odirect',o,30),(f,'Fdirect',30),('Odirect','Orest',15),('Frest','Fdirect',15)]:
    test(a+' − '+b,sub(arr(a),arr(b)),t)
for k in ['first','second','weight','exc','overlap']:
    less=k not in ['first','second']
    test(k+' O/F %',[100*x/y for x,y in zip(arr(o,k),arr(f,k)) if y],75 if less else 80,less)
