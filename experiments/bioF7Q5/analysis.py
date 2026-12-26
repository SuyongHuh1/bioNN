import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(dict))
for r in csv.DictReader(open('cases.csv')):
    for k in list(r)[2:]:V[r['arm']][k][r['seed']]=float(r[k])*(100 if k in('seen','seen_silent','new','new_silent') else 1)
def ci(x,d=1):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:.{d}f} [{a-h:.{d}f}, {a+h:.{d}f}]'
D=lambda p,q,k,k2=None,d=1:ci((V[p][k][s]-V[q][k2 or k][s] for s in V[p][k]),d)
print('겪은 조합, 처음 보는 조합 % (평균 ±4.5 표준오차) | 침묵 | 폭주 | 이어진 세기 같은 무리, 다른 무리, 결과에서 A로')
for a in V:print(f'{a:18s}',ci(V[a]['seen'].values()),'|',ci(V[a]['new'].values()),'|',*(f'{sum(V[a][k].values())/len(V[a][k]):.0f}' for k in('seen_silent','new_silent')),'|',int(sum(V[a]['dead'].values())),'|',*(f'{sum(V[a][k].values())/len(V[a][k]):.4f}' for k in('link_same','link_other','outcome_to_A')))
print('1',ci(V['q3_links']['new'].values()),D('q3_links','q3','new'),'겪은 것',D('q3_links','q3','seen'));print('2',ci(V['q3_wrong']['new'].values()))
print('3 r9_links-r9 겪은 것',D('r9_links','r9','seen'));print('4 q3 결과→A',max(V['q3']['outcome_to_A'].values()))
print('5 sym 처음',ci(V['sym']['new'].values()),'같은-다른',D('sym','sym','link_same','link_other',4))
print('6 recall 같은-다른',D('recall','recall','link_same','link_other',4),'처음',ci(V['recall']['new'].values()),'| strong',ci(V['recall_strong']['new'].values()))
