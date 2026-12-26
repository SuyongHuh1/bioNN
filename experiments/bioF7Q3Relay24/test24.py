from pathlib import Path
import sys,random,csv,statistics as st
from concurrent.futures import ProcessPoolExecutor
from front import Front,receive
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Relay22'))
from oscillate import downstream
from phase import train,signals,timing,calibrate,tagged

def task24(seed):
    rng=random.Random(seed)
    data=[]
    for half in range(2):
        kinds=['single']*21+['diff']*(10+half)+['same']*(11-half)
        rng.shuffle(kinds)
        for kind in kinds:
            a,g=str(len(data)),str(rng.randrange(2))
            b,c=rng.sample(range(16),2)
            y,z=rng.sample(range(16),2)
            paths=[(7,b,y),(21,b if kind=='same' else c,z)]
            if kind=='single':paths=[rng.choice(paths)]
            data.append((kind,a,g,[(d,str(p),str(q)) for d,p,q in paths]))
    return data

def emit(data,times):
    rows,starts=[],[]
    for (_,a,g,paths),t in zip(data,times):
        if t is None:continue
        for d,b,y in paths:
            rows.append((a,g,[(d,b),(d+9,y)]))
            starts.append(t)
    return signals(rows,starts),starts,rows

def score(m,data):
    good=[]
    for k,a,g,paths in data:
        target=[e for d,b,y in paths for e in [(d,1,b),(d+9,2,y)]]
        good.append(m.recall(a,g)==target)
    return [100*st.mean(x) for x in [good,good[:42],good[42:]]+
            [[v for v,r in zip(good,data) if r[0]==k] for k in ('single','diff','same')]]

def run(seed):
    mask=calibrate(1024,seed+10000)
    if len(set(mask))!=1:raise ValueError('no common delay calibration')
    pair=mask[0]
    data=task24(seed)
    out=[]
    for gap in ('jitter',14,10):
        times=timing(len(data),seed+123,gap)
        original=emit(data,times)[0]
        for arm in 'ABCDEFG':
            ctrl=Front(arm,pair,seed+300000)
            shifted=[ctrl.pulse(t) for t in times]
            waits=[v-t for v,t in zip(shifted,times) if v is not None]
            conflicts=sum(t-ctrl.delta in set(shifted) for t in shifted if t is not None)
            src,ts,rows=emit(data,shifted)
            rx=receive(original,Front(arm,pair,seed+300000),pair)
            if arm in 'AB':assert src==rx
            for place,pulses in [('source',src),('receiver',rx)]:
                jobs=downstream(pulses,mask,seed,'random')
                if arm in 'EFG' and place=='source':
                    assert conflicts==0 and sorted(jobs)==tagged(rows,ts)
                m,c=train(jobs,seed+100000,1)
                out.append([seed,gap,place,arm,*score(m,data),st.mean(waits),max(waits),conflicts,
                            len(jobs),sum(map(len,m.edges.values())),len(m.port),c['cancel'],len(times)-len(waits)])
    return out

def report(out):
    with open('raw.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('seed gap location arm total old new single diff same avg_wait peak_wait conflicts jobs edges pairs cancel dropped'.split())
        for rows in out:w.writerows(rows)
    print('gap location arm total old new single diff same avg_wait max_wait conflicts jobs edges pairs cancel dropped passed')
    for col in zip(*out):
        print(*col[0][1:4],*[round((max if i==7 else st.mean)(x),3) for i,x in enumerate(list(zip(*col))[4:])],sum(min(r[4:7])>=95 for r in col))
    for place in ('source','receiver'):
        for arm in 'EFG':
            diff=[]
            for rows in out:
                scores={r[3]:r[4] for r in rows if r[1]=='jitter' and r[2]==place}
                diff.append(scores[arm]-scores['A'])
            print(place,arm,'delta SE',round(st.mean(diff),4),round(st.stdev(diff)/len(diff)**.5,4))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:report(list(pool.map(run,range(512000,512064))))
