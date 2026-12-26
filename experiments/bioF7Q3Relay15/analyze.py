from pathlib import Path
from collections import defaultdict
import csv,statistics as st
def ci(v):
    m=st.mean(v);h=4.5*st.stdev(v)/len(v)**.5
    return f"{m:+.4f}"+f' [{m-h:+.4f},{m+h:+.4f}]'
def read(f):return csv.reader(Path(f).read_text().splitlines())
ref={(int(i),g,a):list(map(float,v[:4])) for i,g,a,*v in list(read('../bioF7Q3Relay14/states491.csv'))[1:] if a in ('early','late','buf')}
def run(block):
    scores=[];weights=[];errs=[];matched=0;trials=[];mismatch=[]
    for i in range(block*1000,block*1000+16):
        d=defaultdict(list)
        for typ,*l in read(f'{i}.txt'):
            if typ=='weight':
                r,u,*v=l
                weights.append(dict(seed=i,r=int(r),path=['AB','gB','AY','gY','BY'][int(u)],**dict(zip('fast ctrlF mid ctrlM slow ctrlS'.split(),map(float,v)))))
            elif typ=='error':errs.append(tuple(map(float,l)))
            else:
                j,r,a,c,w=l
                d[typ,int(r),a].append((int(c),int(w)))
        for (g,r,a),z in d.items():
            base=d[g,r,'base'];rep=4 if a in ('within','full') else 1
            assert len(z)==len(base)*rep
            def ratio(b):return sum(b)*100/len(z)
            b=[c>w for c,w in base for _ in range(rep)]
            h=[c>w for c,w in z]
            row=dict(seed=i,group=g,r=r,arm=a,n=len(z),hit=ratio(h),wrong=ratio(c<w for c,w in z),silent=ratio(c+w==0 for c,w in z),gap=st.mean(c-w for c,w in z),fix=ratio(x and not y for x,y in zip(h,b)),lost=ratio(y and not x for x,y in zip(h,b)))
            if block==491 and a in ('base','all'):
                q=ref[i,g,'buf' if a=='all' else 'early' if r==5 else 'late']
                if all(abs(row[k]-v)<1e-5 for k,v in zip(['n','hit','wrong','silent'],q)):
                    matched+=1
                else:mismatch.append((i,g,r,a))
            scores.append(row)
        for r in (5,40):
            keys=['base','replay','within','full','cut0','cut1','cut2']+(['A','g','Ag','all'] if r==40 else [])
            for j in range(len(d['diff',r,'base'])):
                row=dict(seed=i,r=r,j=j)
                for k in keys:
                    rep=4 if k in ('within','full') else 1
                    row[k]=sum(c>w for c,w in d['diff',r,k][j*rep:(j+1)*rep])
                trials.append(row)
    assert len(errs)==16 and max(e[0] for e in errs)<1e-4 and max(e[1] for e in errs)<1e-6
    for name,rows in [('weights',weights),('scores',scores),('trials',trials)]:
        if name=='scores':
            for row in rows:
                for k in ['hit','wrong','silent','gap','fix','lost']:row[k]=round(row[k],6)
        with open(f'{name}{block}.csv','w') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[-1]));w.writeheader();w.writerows(rows)
    if block==491:
        print('mismatch',mismatch)
        bad={x[0] for x in mismatch}
        for group in ['diff','same','H']:
            print(group,'exclude mismatching seeds, 40-round hits')
            for a in ['base','A','g','Ag','all','replay','within','full','cut0','cut1','cut2']:
                v=[x['hit'] for x in scores if x['seed'] not in bad and x['group']==group and x['r']==40 and x['arm']==a]
                print(a,round(st.mean(v),3))
    print(block,'reference checks',matched,'diff tests at 40',len(trials)//2,'max component/mass errors',*[max(x) for x in zip(*errs)])
    for group in ['diff','same','H']:
        for r in [5,40]:
            sub=[x for x in scores if x['group']==group and x['r']==r]
            def v(a,k='hit'):return [x[k] for x in sub if x['arm']==a]
            def diff(a,b):return [x-y for x,y in zip(v(a),v(b))]
            print(group,r,'hit wrong silent | delta vs base (within/full vs replay)')
            for a in dict.fromkeys(x['arm'] for x in sub):
                print(a,*[round(st.mean(v(a,k)),3) for k in ['hit','wrong','silent']],ci(diff(a,'replay' if a in ('within','full') else 'base')))
            for a in ['replay']+(['rebuild'] if r==40 else []):
                print(a,'discordance',st.mean(v(a,'fix'))+st.mean(v(a,'lost')))
                assert abs(st.mean(diff(a,'base')))<=1
            if r==40:
                print('A-g',ci(diff('A','g')),'A x g',ci([x-y for x,y in zip(diff('Ag','A'),diff('g','base'))]))
    for path,k in [('AB',2),('gB',0),('AY',2),('gY',1),('BY',0)]:
        print(path,'fast mid slow x1000 | target vs others minus shuffle x1000')
        for r in [0,5,40]:
            rows=[x for x in weights if x['path']==path and x['r']==r]
            def contrast(x,cols):
                a=[x[c] for c in cols];return a[k]-(sum(a)-a[k])/2
            print(r,*[round(st.mean(x[c] for x in rows)*1000,4) for c in ('fast','mid','slow')],ci([1000*(contrast(x,['fast','mid','slow'])-contrast(x,['ctrlF','ctrlM','ctrlS'])) for x in rows]))
if __name__=='__main__':
    for block in (491,492):run(block)
