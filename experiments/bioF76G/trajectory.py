"""Post hoc descriptive K by step plus an independent endpoint check."""
import collections,glob,gzip,statistics as st
def good(m):
    return (m%16 & base%16)==base%16 and bin(m//16).count('1')>bin(base//16).count('1')
def average(rows):
    return list(map(st.mean,zip(*rows)))
data=collections.defaultdict(list)
online=collections.defaultdict(list)
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(fn,'rt'):
        kind,*fields=line.strip().split(',')
        x=list(map(int,fields))
        if kind=='H':seed,_,_,base=x
        if kind in ('W','U','F'):
            if kind=='F':run={}
            run[kind]=good(x[-1])
            if kind=='U':online[seed].append([run[k] for k in 'WUF'])
        if kind=='E':n=len(x)-1;alts=[]
        if kind=='D':
            seq=list(map(good,[x[1]]+x[3:]))
            if x[0]==-1:ref=seq
            else:
                alts.append(seq)
                if len(alts)==n and any(z[0] for z in alts):
                    data[seed].append([average([z for z in alts if z[0]]),average(alts),ref])
assert sum(map(len,data.values()))==66
assert sum(map(len,online.values()))==3072
print('step,D,R,F')
for i in range(17):
    res=average([average([[x[i] for x in a] for a in trials]) for trials in data.values()])
    print(i,*('%.7f'%x for x in res),sep=',')
check=[res,average([average(trials) for trials in online.values()])]
summary=[line.split()[1:4] for line in open('summary.txt') if line.startswith('K ')]
assert summary==[['%.7f'%x for x in arm] for arm in check]
