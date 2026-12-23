exec(open('/tmp/l5/h.py').read())
go('P5K 함께',NE=128,hist=False)
for ru in (1,2,3):
    for bu in (8,16,32): go('몫 방식%d %d'%(ru,bu),'RU',ru,'BU',bu,NE=128,hist=False)
