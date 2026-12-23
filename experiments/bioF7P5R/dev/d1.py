exec(open('/tmp/r5/h.py').read())
for e in ((),('EI',.1),('EI',.1,'EM',1)):
    for rc in (32,16,8): go('조각 8, 입구 %s, 닿는 곳 %d'%(e,rc),'ZP',8,'RC',rc,*e)
go('조각 없음 어긋남','EI',.1,'EM',1)
