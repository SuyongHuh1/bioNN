from analysis import *
a=read('check')
k=['seed','type','rev']
t=pd.read_csv('expected.csv')
pd.testing.assert_frame_equal(t.sort_values(k).reset_index(drop=True),a[t.columns].sort_values(k).reset_index(drop=True))
print('F54C matched',len(t))
