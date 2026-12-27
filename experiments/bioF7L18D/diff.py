import sys
from pathlib import Path
names='type rev step seen input mix prop active fire read out cand dir sel second sc rv W rej w'.split()
def scan(d,mode):
    seen=set()
    with (d/('S.'+mode+'.log')).open() as a,(d/('N.'+mode+'.log')).open() as b:
        for one,two in zip(a,b):
            if one==two:continue
            x,y=one.split(),two.split()
            if x[0]=='init':
                print(one,two)
                continue
            if x[:3]!=y[:3]:break
            for key,u,v in zip(names,x,y):
                if u!=v and key not in seen:
                    print(mode,*x[:5],key,u,v)
                    seen.add(key)
            if {'sel','fire','w'}<=seen:break
if __name__=='__main__':
    for mode in 'BK':scan(Path(sys.argv[1]),mode)
