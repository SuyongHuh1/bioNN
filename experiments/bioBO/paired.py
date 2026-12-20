import pandas as pd
def read(k):
 a=pd.concat([pd.read_csv(k+str(d)+'.csv') for d in [1,4,8,12,20]])
 return a[a.minhop>=4].set_index(['seed','d','t','mode']).sort_index()
x,y=read('p'),read('f')
assert x.index.equals(y.index)
assert (x[x.signal==1].fix==y[x.signal==1].fix).all()
print(len(x)//8)
print(pd.DataFrame({'orig':x.fix,'fallback':y.fix,'signal':x.signal}).groupby('mode').mean())
