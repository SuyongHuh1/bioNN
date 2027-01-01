import csv,subprocess
def test(t,v):
    rows=list(csv.DictReader(subprocess.check_output(['./paths','101','150',t,str(v),str(v),'dev'],text=True).splitlines()))
    assert len(rows)==150
    a=sum(int(r['normal']) for r in rows)/150
    b=sum(int(r['late'])/(18 if r['kind']=='2' else 12) for r in rows)/150
    print(t,v,a,b,(a+b)/2)
    return (a+b)/2
e=max([.0005,.005,.05],key=lambda v:test('B',v))
p=max([.05,.15,.30],key=lambda v:test('C',v))
print(e,p)
