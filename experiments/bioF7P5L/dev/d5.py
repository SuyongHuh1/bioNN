exec(open('/tmp/l5/h.py').read())
N=128
for bu in (32,64): go('무리읽기 세포 몫 %g'%bu,'ID',1,'RU',1,'BU',bu,NE=N,hist=False)
for mu in (3,6): go('무리읽기 순간 몫 %g'%mu,'ID',1,'MU',mu,NE=N,hist=False)
go('무리읽기 양보 .03','ID',1,'BX',.03,NE=N,hist=False)
go('무리읽기 양보 끝10','ID',1,'BX',10,'BH',20,NE=N,hist=False)
go('무리읽기 풀리지않음','ID',1,'MO',0,'DEL',0,NE=N,hist=False)
go('무리읽기 세포마다 96','ID',1,'CN',96,NE=64,hist=False)
