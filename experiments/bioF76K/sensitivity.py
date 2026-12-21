"""Exploratory checks on repeated inputs and sign persistence."""
import gzip,glob,csv,collections,statistics as st
lines=collections.defaultdict(list);flips=[];target=None
for fn in sorted(glob.glob('seeds-*.csv.gz')):
    for line in gzip.open(fn,'rt'):
        k,*a=line.strip().split(',')
        if k=='B':seed,typ,rev,base=map(int,a)
        if k=='R':r=int(a[0])
        if k=='T':h,j,f=map(int,a[:3])
        if k=='Q':
            q=int(a[0]);c=int(a[4]);F,X=map(float,a[7:9]);u=int(a[9])/2**32
            key=(seed,typ,rev,r,q)
            lines[key].append((j,F-X))
            if (u<F)!=(u<X):flips.append((key,h,j,f,c,F,X,u))
assert len(lines)==2935
print('decision differences',flips)
print('total expected disagreements under redrawn common uniforms on fixed path',sum(abs(x) for vs in lines.values() for j,x in vs))
for mode in ['all','one_row','multiple_rows']:
    group=collections.defaultdict(list);n=0;uniform=0;pos=0
    for key,obs in lines.items():
        strong=[(j,x) for j,x in obs if abs(x)>1e-7]
        if len(strong)<2:continue
        single=len({j for j,x in strong})==1
        if mode=='one_row' and not single or mode=='multiple_rows' and single:continue
        n+=1
        uniform+=len({x>0 for j,x in strong})==1
        pos+=sum(x for j,x in obs)>0
        group[key[0]].append(abs(sum(x for _,x in obs))/sum(abs(x) for _,x in obs))
    print(mode,'seeds cases single_sign net_positive mean_ratio',len(group),n,uniform,pos,st.mean(st.mean(z) for z in group.values()) if group else None)
