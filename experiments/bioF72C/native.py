"""Post hoc restriction to the original two strength levels."""
import collections,csv,glob
from itertools import product
bc=int.bit_count
out=collections.Counter();seen=set()
for f in sorted(glob.glob('raw/*.csv')):
    for r in csv.reader(open(f)):
        if r[0]!='D':continue
        s,t,v,h,k,m,j,first,x,wx,tx,y,wy,ty,*grid=map(int,r[1:])
        key=(s,t,v,h,*sorted([x,y]))
        if key in seen:continue
        seen.add(key)
        dx=3-2*abs(wx);dy=3-2*abs(wy)
        a,b,c,z=[grid[i] for i in (4+3*dx,4+dy,4+3*dx+dy,4)]
        u,w,g=[bc(i)-bc(z) for i in (a,b,c)]
        joint=c%16==z%16 and g>0
        out['draws']+=1
        if u<0 and w<0:out.update(dict(bad=1,badGain=g>0))
        if a==b==z:out.update(dict(inert=1,inertGain=g>0,inertLoss=g<0,inertJoint=joint,inertJointOriginal=joint and not first))
        if u>0 and w>0:out.update(dict(good=1,goodGain=g>0,goodLoss=g<0))
        if bc(a%16)<bc(z%16) and bc(b%16)<bc(z%16) and joint:
            print('A cost alone, joint success',s,t,v,h,x,y,z,a,b,c,'first loss',first)
print(dict(out))
