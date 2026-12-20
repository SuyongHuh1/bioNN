import pandas as pd
a=pd.read_csv('expected.csv')
b=pd.concat(pd.read_csv(f'check{i}.csv') for i in range(8))
key=['seed','type','rev']
pd.testing.assert_frame_equal(a.sort_values(key).reset_index(drop=True),b[a.columns].sort_values(key).reset_index(drop=True))
print('matched',len(a))
