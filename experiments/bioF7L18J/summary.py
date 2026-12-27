import csv,statistics as st
data=list(csv.DictReader(open('events.csv')))
def tot(a,k):return sum(int(r[k]) for r in a)
def count(a,k):return sum(int(r[k])!=0 for r in a)
def report(name,a):
    print(name,len(a),*[count(a,k) for k in ['p','w','feat','bits','sym','rejoin']],tot(a,'sym'),round(tot(a,'sym')/len(a),4),sum(float(x['ratio'])>1.1 for x in a),sum(float(x['ratio'])<.5 for x in a),*[tot(a,k) for k in ('oldLostE','oldLostJ','newE','newJ')],round(st.mean(float(r['M']) for r in a),7))
print('group n picks writes features outputs changedSets rejoin totalSym avgSym amp damp oldLostE oldLostJ newE newJ meanM')
for skip in '01':
    rows=[r for r in data if r['skip']==skip]
    a=[r for r in rows if r['unique']=='1']
    assert len(rows)==64 and all(float(r['ratio'])==0 and int(r['sym'])==0 for r in rows if r['pulse']=='0')
    print('skip',skip,'no switch',64-count(rows,'pulse'),'duplicates',count(rows,'pulse')-len(a))
    report('all',a)
    for col in ['seed','policy']:
        for v in sorted(set(r[col] for r in a)):report(v,[r for r in a if r[col]==v])
    for name,b in [('sameHistory',[r for r in a if r['p']==r['w']=='0']),('sameFeatures',[r for r in a if r['feat']=='0']),('changedWrites',[r for r in a if r['w']!='0'])]:
        if b:report(name,b)
    for k in ['p','w','feat']:
        l=[int(r[k])-int(r['pulse']) for r in a if int(r[k])]
        if l:print(k,'lag min median max',min(l),st.median(l),max(l))
    print('max recurrence error',max(float(r['err']) for r in a))
for r in data:
    if r['skip']=='0' and r['q'] in ['828','3705','681','3717']:
        print(*(k+'='+r[k] for k in ['seed','q','pulse','p','w','feat','ratio','sym','M','MI']))
a=[r for r in data if r['skip']=='0' and r['unique']=='1']
points={(r['seed'],r['pg'],r['policy'],r['id'],r['t']):r for r in csv.DictReader(open('points.csv')) if r['skip']=='0'}
for policy in ['1','3','all']:
    b=[r for r in a if policy in ('all',r['policy'])]
    c=[0]*4
    for r in b:
        key=tuple(r[k] for k in ('seed','pg','policy','id'))
        x,y=points[key+('0',)],points[key+('256',)]
        for orig,e,j in zip(x['rightE'],y['rightE'],y['rightJ']):
            if e!=j:c[2*int(orig=='0')+int(e=='0')]+=1
    print(policy,'old Eonly,Jonly,new Eonly,Jonly',c)
    for label in ['p','w','feat']:
        print(label,[(s,count([r for r in b if r['seed']==s],label)) for s in sorted(set(r['seed'] for r in b))])
print('sameHistory counterexample',[(r['seed'],r['q'],r['ratio']) for r in a if r['p']==r['w']=='0' and float(r['ratio'])>1.1])
