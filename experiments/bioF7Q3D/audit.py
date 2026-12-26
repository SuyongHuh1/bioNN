"""원자료의 시드, 크기, 판정 비트, 요약 표 검산. 재시뮬레이션 없음."""
import csv, pathlib, subprocess, sys, collections
for i,p in enumerate('ABCD'):
    rows=list(csv.DictReader(open(p+'.csv')))
    assert len(rows)==12*[8,6,12,8][i]
    key=lambda r:(r['arm'],r['stage'],r['group'])
    assert len({(key(r),r['seed']) for r in rows})==len(rows)
    sizes=collections.Counter(int(r['seed']) for r in rows)
    assert sizes=={s:[8,6,12,8][i] for s in range(361000+i*1000,361012+i*1000)}
    for r in rows:
        bits=r['bits']
        if r['dead']=='1':
            assert not bits and float(r['acc'])==0
            continue
        assert r['dead']=='0'
        assert set(bits)<=set('01')
        assert len(bits)==[80,160,40,20 if r['arm'].startswith('fork') else 80][i]
        assert abs(float(r['acc'])-sum(map(int,bits))*100/len(bits))<1e-4
        assert 0<=float(r['rate'])<=1
        assert float(r['active'])<=48*dict(y4=4,y8=8,short4=4).get(r['arm'],4 if r['arm'].startswith('fork') else 2)
    report=subprocess.check_output([sys.executable,'analysis.py',p],text=True)
    assert pathlib.Path(p+'.md').read_text().startswith(report)
    print(p,len(rows),'행 확인')
