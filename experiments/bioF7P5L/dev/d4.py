exec(open('/tmp/l5/h.py').read())
go('진단: 세포 무리로 읽기','ID',1,NE=128,hist=False)
for mv in (2,4,8): go('감각만 순간 몫 %g'%mv,'MV',mv,NE=128,hist=False)
for bu in (8,16): go('감각만 평생 몫 %g'%bu,'RU',1,'BU',bu,'BV',2,NE=128,hist=False)
