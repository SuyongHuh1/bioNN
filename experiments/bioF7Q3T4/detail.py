"""분할별 기술 통계. 분할당 3개 시드만 사용한다."""
import csv,statistics as st,collections
data=collections.defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):
    data[r['arm']][r['seed']]=r
print('# 보조 진단 · 재분류별 정답률\n\n각 행은 세 시드 평균이다. 서로 다른 행은 다른 망이므로 행 간 차이를 분류만의 효과로 해석하지 않는다.\n')
arms=['edgeX','c1X','c37X','mix37X','off7X','off113X']
print('|A 분류|B 분류|'+'|'.join(arms)+'|')
print('|---|---|'+'---:|'*len(arms))
for t in sorted({r['table'] for r in data['edgeX'].values()}):
    seeds=[s for s,r in data['edgeX'].items() if r['table']==t]
    assert len(seeds)==3
    print('|'+t[::4]+'|'+t[:4]+'|'+'|'.join('%.2f'%st.mean(data[a][s]['normal'].count('1')*1.25 for s in seeds) for a in arms)+'|')
print('\n## 간격별 시간 분포\n\n각 입력 무리의 48개 송신 세포가 갖는 지연 종류 수와, 지연별 개수의 최솟값·최댓값이다. 쓰지 않는 지연도 포함한다.\n')
for step,offset in [(1,0),(37,0),(37,7),(37,113),(7,0),(19,0),(73,0)]:
    groups=[collections.Counter(((step*i+offset)%580)%19 for i in range(j,j+48)) for j in range(0,384,48)]
    v=[g[k] for g in groups for k in range(19)]
    print(f'- 간격 {step}, 시작 {offset} → {[len(g) for g in groups]}, {min(v)}~{max(v)}개')
