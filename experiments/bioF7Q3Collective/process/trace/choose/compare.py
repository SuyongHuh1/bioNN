import numpy as np
a=np.loadtxt('held.csv',delimiter=',')
d=np.loadtxt('direct.csv',delimiter=',').reshape(-1,3,8)
for j,v in enumerate([a[:,10]<.5,a[:,15]>.1,a[:,11]<=3]):
 assert np.array_equal(a[:,:5],d[:,j,:5])
 print('rule',j,'gate mismatches',sum(v!=d[:,j,6]),'duration mismatches',sum(np.where(v,a[:,7],a[:,6])!=d[:,j,7]))
 assert np.array_equal(v,d[:,j,6]) and np.array_equal(np.where(v,a[:,7],a[:,6]),d[:,j,7])
