import csv,itertools
q=[137,144,198,252,1864,1897,2231]
X={}
for r in csv.reader(open('sample.csv')):
 if r[0]=='X': X[int(r[1])]=[list(map(int,c.split(':'))) for c in r[2:]]
assert len(X)==128
def m(s):return sum(((v>0)==((i//2%2)^(i%2)))<<i for i,v in enumerate(s))
score={k:[a+b for a,b,*_ in z] for k,z in X.items()}
M={k:m(v) for k,v in score.items()}
assert M[0]==153 and M[127]==187 and all(M[1<<i]==153 for i in range(7))
safe=lambda k: M[k]&9==9
get=lambda k:safe(k) and (M[k]>>4).bit_count()>2
for label,test in [('U',get),('exact',lambda k:M[k]==187)]:
 d=min(k.bit_count() for k in M if test(k))
 print(label,d,[[q[i] for i in range(7) if k>>i&1] for k in M if k.bit_count()==d and test(k)])
n=0
for p in itertools.permutations(range(7)):
 if all(safe(sum(1<<j for j in p[:i])) for i in range(1,8)):n+=1
print('safe orders',n)
add=[sum(score[1<<i][h] for i in range(7))-6*score[0][h] for h in range(8)]
print('additive',add,m(add))
for k in (0,63,64,127):print(k,score[k],M[k])
print('row, starting area scores, final area scores, first internal/output discrepancy (tick,cell)')
for i,v in enumerate(X[127]):
 print(i,X[0][i][:2],v[:2],*[divmod(z,512) if z>=0 else '-' for z in v[2:]])
for k in range(64):
 for i in range(8):assert X[k][i][0]==X[k+64][i][0] and X[k][i][1]==X[0][i][1] and X[k+64][i][1]==X[64][i][1]
