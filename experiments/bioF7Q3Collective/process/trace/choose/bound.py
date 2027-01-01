import csv,statistics as st
d={}
for s,m,h,k,*v in csv.reader(open('../reinstate/follow.csv')):
 if k in ['0','8']:d[int(s),int(m),int(h),int(k)]=int(v[-1])
for m in (24,36):
 for h in range(3):
    pairs=[(d[s,m,h,0],d[s,m,h,8]) for s in range(29501,30001)]
    print(m,h,*['%.2f'%(100*st.mean(x.bit_count()/21 for x in col)) for col in zip(*[(a,b,a|b,a&~b,b&~a) for a,b in pairs])])
