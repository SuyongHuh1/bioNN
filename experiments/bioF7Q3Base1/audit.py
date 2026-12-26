import csv, pathlib, subprocess, sys,collections
def read(name):
    with open(name) as f:return list(csv.DictReader(f))
main=read('cases.csv');more=read('more.csv')
assert len(main)==256 and len(more)==160
for batch in (main,more):
    seen={}
    for r in batch:
        assert r['dead']=='0' and None not in r
        seen.setdefault(r['seed'],r['table'])
        assert seen[r['seed']]==r['table']
    assert sorted(collections.Counter(seen.values()).values())==[2]*8
assert len({(r['seed'],r['task']) for r in main})==96
assert len({(r['seed'],r['task']) for r in more})==80
for src,name in [('analysis','summary'),('compare','more')]:
    assert subprocess.check_output([sys.executable,src+'.py'],text=True)==pathlib.Path(name+'.md').read_text()
assert pathlib.Path('run.cpp').read_text().split('int main(')[0]==pathlib.Path('observer.hpp').read_text()
assert pathlib.Path('replay.txt').read_text().split()==['1'*80,'65','131','2']
assert pathlib.Path('example.txt').read_text().splitlines()==pathlib.Path('cases.csv').read_text().splitlines()[1:4]
trace=read('trace.csv');edges=read('edges.csv')
assert len(trace)==72 and main[0]['bits'][1]=='s'
for r in trace:
    e=[t for t in edges if t['arrival']==r['tick'] and t['target']==r['cell']]
    for t in e:assert int(t['arrival'])-int(t['sent'])==1+int(t['source'])%19
    assert abs(sum(float(t['signal']) for t in e)-float(r['exc']))<.0001
    assert abs(float(r['voltage'])-float(r['threshold'])-float(r['margin']))<.0001
    if 12<=int(r['tick'])<=21:assert int(r['spikes'])==0
print('176회 학습, 416행, 두 집계표와 예시 신호 합 검산 완료')
