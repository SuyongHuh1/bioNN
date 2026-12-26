import csv,statistics as st,math,collections
from local import jobs
seeds=list(range(377000,377016))
S=collections.defaultdict(dict);M=collections.defaultdict(dict)
for path,D in [('scores.csv',S),('mass.csv',M)]:
    for r in csv.DictReader(open(path)):
        a=r['task']+r['rho']
        if r.get('gain','1')!='1':a+='g'+r['gain']
        i=int(r['seed'])
        assert None not in r and i not in D[a]
        assert (str(i),r['table'],r['task'],r['rho']) in jobs
        if D is S:
            assert len(r['fwd'])==80*(1-int(r['dead']))
            assert len(r['rev'])==(0 if a.startswith('F') else len(r['fwd']))
            assert set(r['fwd']+r['rev'])<=set('10ts')
        D[a][i]=r
    assert all(sorted(q)==seeds for q in D.values())
assert len(S)==10 and len(M)==8
def scores(a,k='',sym='1'):
    return [100*(r[k] if k else r['fwd']+r['rev']).count(sym)/(80 if k or a[0]=='F' else 160) for r in S[a].values()]
def mass(r,a,b):
    return sum(float(r[g+str(t)]) for g,c in [('A',a),('B',b)] for t in range(c-2,c+3))
def total(r):return sum(float(r[g+str(t)]) for g in 'AB' for t in range(1,20))
def band(r,rev=False):return mass(r,9,16) if rev else mass(r,16,9)
def share(r,rev=False):return 100*band(r,rev)/total(r)
def test(label,x,t,lt=False):
    if len(x)<12:print('-',label,'미결');return
    v=st.mean(x);h=4.5*st.stdev(x)/math.sqrt(len(x))
    ans='미결' if v-h<=t<=v+h else '지지' if (v-h>t)!=lt else '기각'
    print(f"- {label} {'<' if lt else '>'} {t} → {v:.2f} [{v-h:.2f}, {v+h:.2f}] {ans}")
def diff(a,b):return [x-y for x,y in zip(scores(a),scores(b))]
print('# 지연대와 국소 약화\n\n|조건|정방향 %|역방향 %|평균 %|침묵 %|발화 동률 %|반대 답 %|폭주 수|')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for a in S:
    v=[st.mean(scores(a,'fwd')),st.mean(scores(a,'rev')) if a[0]=='O' else None]+[st.mean(scores(a,'',k)) for k in '1st0']+[sum(int(r['dead']) for r in S[a].values())]
    print('|'+a+'|'+'|'.join('—' if z is None else f'{z:.2f}' for z in v)+'|')
print('\n|훈련|직접 가중치 합|정방향대 %|역방향대 %|\n|---|---:|---:|---:|')
for a in M:
    x=[r for r in M[a].values() if r['dead']=='0']
    if x:print('|%s|%.2f|%.2f|%.2f|'%(a,st.mean(map(total,x)),st.mean(map(share,x)),st.mean(share(r,True) for r in x)))
print('\n## 판정\n')
q=[(M['F1'][i],M['O1'][i]) for i in seeds if M['F1'][i]['dead']==M['O1'][i]['dead']=='0']
test('정방향대 F−O',[share(f)-share(o) for f,o in q],20)
test('역방향대 O−F',[share(o,True)-share(f,True) for f,o in q],20)
test('정방향대 세기 O/F %',[100*band(o)/band(f) for f,o in q],75,True)
for a in ['O1g1.7','O1g2']:test(a,scores(a),60)
for x in ['0.75','0.5','0.25']:
    test('O'+x+' − O1',diff('O'+x,'O1'),20)
    test('F'+x+' − F1',diff('F'+x,'F1'),-10)
    for k in ('fwd','rev'):test('O'+x+' '+k,scores('O'+x,k),75)
