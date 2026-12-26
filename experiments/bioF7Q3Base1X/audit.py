import csv,subprocess,sys,statistics as st,collections,pathlib
def read(name):
    with open(name) as f:return list(csv.DictReader(f))
for code,output in [('analysis','summary'),('results','results')]:
    assert subprocess.check_output([sys.executable,code+'.py'],text=True)==pathlib.Path(output+'.md').read_text()
for k in '01':
    rows=read('cases'+k+'.csv')
    assert len(rows)==416
    for s in range(376000,376016):
        d={v['arm']:v for v in rows if int(v['seed'])==s}
        assert len(d)==26
        for a,v in d.items():
            assert v['reverse']==k and v['dead']=='0'
            src=a[0]=='1' if a.isdigit() else (a[0]=='O')^(a[1:] in ('direct','into'))
            assert v['weight']==d['1111' if src else '0000']['weight']
            assert float(v['overlap'])<=min(float(v['a']),float(v['b']))+.0001
assert len(read('mass.csv'))==128 and len(read('scores.csv'))==160
print('# 사후 진단 · 같은 입력 쌍의 두 순서\n')
print('같은 시드·반복·조합에서 정방향과 역방향을 짝지었다. 양쪽 정답과 한쪽만 정답인 비율, 둘 다 단독 승자가 있을 때 같은 출력 채널을 낸 비율이다. 두 방향의 정답은 반대다. 뒤의 비율은 분모가 작을 수 있다.\n')
print('|약화 계수|증폭|양쪽 정답 %|한쪽만 %|둘 다 단독 승자 수|그중 동일 답 %|\n|---|---|---:|---:|---:|---:|')
for rho,gain in [('1','1'),('1','1.7'),('1','2'),('0.75','1'),('0.5','1'),('0.25','1')]:
    rows=[r for r in read('scores.csv') if (r['task'],r['rho'],r['gain'])==('O',rho,gain)]
    assert len(rows)==16 and all(r['dead']=='0' for r in rows)
    c=collections.Counter(x+y for r in rows for x,y in zip(r['fwd'],r['rev']))
    assert sum(c.values())==1280
    single=sum(c[t] for t in ('01','10','00','11'))
    same='%.2f'%(100*(c['01']+c['10'])/single) if single else '—'
    print(f"|{rho}|{gain}|{c['11']/12.8:.2f}|{sum(n for k,n in c.items() if k.count('1')==1)/12.8:.2f}|{single}|{same}|")
