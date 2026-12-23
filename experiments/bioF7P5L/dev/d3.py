exec(open('/tmp/l5/h.py').read())
go('P5K 함께',NE=128,hist=False)
for b in (.01,.03,.1,.3): go('양보 %g'%b,'BX',b,NE=128,hist=False)
for b in (3,10): go('양보 끝 %g, 반 20'%b,'BX',b,'BH',20,NE=128,hist=False)
