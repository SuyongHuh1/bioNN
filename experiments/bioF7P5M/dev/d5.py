exec(open('/tmp/m5/h.py').read())
Q=('NE',32,'OV',4,'B',0)
for v in (0,1,2):
    print('=== 변형',v)
    for g in (5,3,2,1,.5): go('감각의 힘 %g'%g,'IG',g,*Q,'VA',v)
