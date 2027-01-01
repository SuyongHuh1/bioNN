import math,itertools,collections
from pathlib import Path
lut=[round(255*math.exp(-j/8)) for j in range(49)]
worst=0; norm=0;gate=0;count=0
for tail in itertools.product(range(49),repeat=3):
    g=(0,)+tail
    ex=[math.exp(-j/8) for j in g]
    ref=[x/sum(ex) for x in ex]
    s=sum(lut[j] for j in g)
    out=[]
    for j in g:
        rem=lut[j];code=0
        for step in range(6):
            rem*=2;code*=2
            if rem>=s:rem-=s;code+=1
        code+=2*rem>=s
        assert code==(128*lut[j]+s)//(2*s)
        out.append(code/64)
    worst=max(worst,max(abs(x-y) for x,y in zip(out,ref)))
    norm=max(norm,abs(sum(out)-1))
    gate+=sum((1-x<.2)!=(1-y<.2) for x,y in zip(out,ref))
    count+=4
print(len(lut),count,worst,norm,gate)
