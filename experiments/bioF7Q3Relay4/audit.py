"""Run in Relay4 after compiling the original Relay3/run executable."""
import csv,subprocess,collections,concurrent.futures
def load(path,base,n):
    rows=list(csv.DictReader(open(path)))
    assert len(rows)==15*n
    d={}
    for r in rows:
        k=(int(r['seed']),r['arm'])
        assert k not in d and len(r['answers'])==80 and float(r['err'])<1e-5
        d[k]=r
    tables=[]
    for i in range(base,base+n):
        t=d[i,'F11']['table']
        tables.append(t)
        assert all(d[i,a]['table']==t for a in 'F00 F01 F10 F11 P00 P01 P10 R10 R01 R11 M10 M01 M11 S10 S01'.split())
    assert len(set(tables))==8 and set(collections.Counter(tables).values())=={n//8}
    return [d[i,'F11'] for i in range(base,base+n)]
def verify(r):
    result=subprocess.check_output(['../bioF7Q3Relay3/run',r['seed'],r['table'],'18','C'],text=True)
    lines=list(csv.reader(result.splitlines()))
    assert len(lines)==240
    for row in lines:
        rep,b,a=map(int,row[:3])
        assert row[4]==row[5]==r['answers'][16*rep+4*b+a]
    return 80
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        print('Original Relay3 C matches',sum(pool.map(verify,load('cases.csv',383000,16))))
