exec(open('/tmp/n5/h.py').read())
for bx in (.03,0):
    for v in (0,1,2): go('양보 %g 학습변형 %d'%(bx,v),'BX',bx,'VL',v)
print('--- 고차원')
for m,k in ((1024,16),(512,16),(1024,8)): go('%d/%d'%(m,k),'MA',m,'KA',k,'VL',1)
for rf in (4,2,16): go('보는 감각 %d'%rf,'RF',rf,'VL',1)
print('--- 시간')
for g in ((3,3,3),(5,3,1),(1,3,5),(5,1,0)): go('힘 %s'%(g,),'G0',g[0],'G1',g[1],'G2',g[2],'VL',1)
