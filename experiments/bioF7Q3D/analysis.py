import csv, statistics as st, math, sys
from collections import defaultdict
for ph in sys.argv[1:] or 'ABCD':
 data=defaultdict(dict)
 for r in csv.DictReader(open(ph+'.csv')):
  assert None not in r and all(v is not None for v in r.values()),r
  a=r['arm']
  if ph=='C':a+=r['stage']+r['group']
  assert r['seed'] not in data[a]
  data[a][r['seed']]=r
  if r['dead']=='0':
   assert math.isclose(100*r['bits'].count('1')/len(r['bits']),float(r['acc']),abs_tol=.0001)
   assert float(r['silent'])<=float(r['tie'])<=100-float(r['acc'])+.001
 assert len(data)==dict(A=8,B=6,C=12,D=8)[ph]
 print('\n##',ph)
 print('\n|조건|정답 %|침묵 %|동률 포함 무승부 %|훈련 발화 ‰|활성 세포|자기|타 조합|폭주 시드|')
 print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
 for a,rows in data.items():
  assert len(rows)==12
  vals=[]
  for key in ('acc','silent','tie','rate','active','own','other'):
   v=[float(r[key]) for r in rows.values() if r[key]!='']
   vals.append('%.3f'%(st.mean(v)*(1000 if key=='rate' else 1)) if v else '—')
  print('|'+a+'|'+'|'.join(vals)+'|'+str(sum(int(r['dead']) for r in rows.values()))+'|')
 def test(a,sign,bound,b=None):
  if b:assert data[a].keys()==data[b].keys()
  v=[float(r['acc'])-(float(data[b][s]['acc']) if b else 0) for s,r in data[a].items()]
  x=st.mean(v);d=4.5*st.stdev(v)/math.sqrt(len(v))
  ans='미결'
  if x-d>bound:ans='지지' if sign=='>' else '기각'
  if x+d<bound:ans='지지' if sign=='<' else '기각'
  print(f"- {a}"+(f" − {b}" if b else "")+f" {sign} {bound} → {x:.2f} [{x-d:.2f}, {x+d:.2f}] {ans}")
 print()
 if ph=='A':
  test('full','>',75)
  for a in data:
   if a!='full':test('full','>',10,a)
 if ph=='B':
  test('y2','>',70);test('y2','>',15,'y8');test('short2','<',10,'y8')
 if ph=='C':
  test('seq00','>',75);test('seq10','<',50);test('newseq10','>',15,'seq10');test('seq11','<',10,'newseq11')
  for p in ['seq','newseq']:
   pairs=[(r['bits'],data[p+'10'][s]['bits']) for s,r in data[p+'00'].items()]
   if all(a and b for a,b in pairs):
    print('-',p,'처음 정답에서 끝 정답, 끝 오답, 처음 오답에서 끝 정답, 끝 오답',*[sum(u+v==k for a,b in pairs for u,v in zip(a,b)) for k in ('11','10','01','00')])
 if ph=='D':
  test('forkhe','>',15,'forkbase');test('xorbase','<',10,'xorhe');test('forkhe','>',75);test('xorhe','>',75)
