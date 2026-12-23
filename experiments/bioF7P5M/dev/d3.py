exec(open('/tmp/m5/h.py').read())
Q=('NE',32,'OV',4)
for v in (1,2):
    print('=== 변형',v)
    for b in (1,3): go('뒤에서도 이음 %g'%b,'MB',512,'YB',.1,'BB',b,*Q,'VA',v)
    for a in (1,3): go('감각 들어오는 길도 배움 %g'%a,'B',0,'AL',a,*Q,'VA',v)
    go('들어오는 길 배움 3, 양보 .1','B',0,'AL',3,'BX',.1,*Q,'VA',v)
