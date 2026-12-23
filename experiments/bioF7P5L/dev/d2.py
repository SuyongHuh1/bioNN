exec(open('/tmp/l5/h.py').read())
for mu in (2,3,4,6): go('순간 몫 %g'%mu,'MU',mu,NE=128,hist=False)
for mu in (2,3,4): go('순간 몫 %g 우연 .1'%mu,'MU',mu,'PR',.1,NE=128,hist=False)
for mv in (2,4): go('순간 몫 3 감각도 %g'%mv,'MU',3,'MV',mv,NE=128,hist=False);go('순간 몫 3 감각도 %g 우연'%mv,'MU',3,'MV',mv,'PR',.1,NE=128,hist=False)
