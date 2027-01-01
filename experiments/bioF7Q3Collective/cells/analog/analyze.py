import sys
start,n=map(int,sys.argv[1:])
print('mode ABA ABCA 22 31 13 40 rapidABA rapidABCA')
for m in [0,1,2,3,4,5,8]:
    rows=[list(map(int,r.split())) for r in open(f'{start}-{m}.dat')]
    assert [r[0] for r in rows]==list(range(start,start+n))
    print(m,*list(map(sum,zip(*rows)))[1:])
