"""Post hoc audit of existing F7-1B-2 synchronized paths. No training."""
import csv,glob,collections
out=[]
files=sorted(glob.glob('../bioF71B2/raw/512-*.csv'))
assert len(files)==256
for f in files:
    data=list(csv.reader(open(f)))
    for i in range(0,28,7):
        u,v=data[i+5:i+7]
        assert u[4]=='M0' and v[4]=='M1' and u[-1]==v[-1] and u[5]==v[5]
        if int(u[5]).bit_count()<3:continue
        def first(r):
            before=format(int(r[5]),'x')
            edits=0
            for j,(m,e) in enumerate(zip(r[-2],r[-1])):
                edits+=int(e)
                if m!=before:
                    assert e=='1'
                    return edits,j+1
            return 129,129
        out.append((int(u[10]),*first(u),*first(v)))
assert len(out)==290
print('all eligible, cumulative retention after up to k synchronized edits. Stops carried forward.')
print('k reached both farOnly nearOnly neither farKept nearKept')
for k in [1,2,3,4,5,8,12,16,24,32,48,64,96,128]:
    a,b,c,d=[sum((x>k,y>k)==pair for n,x,_,y,_ in out) for pair in [(1,1),(1,0),(0,1),(0,0)]]
    print(k,sum(r[0]>=k for r in out),a,b,c,d,a+b,a+c)
assert (a+b,a+c)==(34,59)
print('first edit, later losses, retained among 284 edited')
for j in [1,3]:
    print(sum(t[j]==1 for t in out),sum(1<t[j]<129 for t in out),sum(t[0]>0 and t[j]==129 for t in out))
print('first disruption at presentation or earlier: far near')
for h in [1,4,8,16,32,64,128]:
    print(h,*[sum(t[j]<=h for t in out) for j in [2,4]])
