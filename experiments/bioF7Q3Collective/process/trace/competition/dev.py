import csv, subprocess
with open('config','w') as f:
    for t,thresholds in [('H',[0]),('1',[0]),('2',[.5,.9,1.1]),('3',[6,5,4,3])]:
        trials=[]
        for gain in ([1] if t=='H' else [1.25,2,4,8]):
            for threshold in thresholds:
                data=list(csv.DictReader(subprocess.check_output(['./paths','201','250',t,str(gain),str(threshold),'dev'],text=True).splitlines()))
                assert len(data)==150
                scores=[sum(int(r[k])/(1 if k=='longRun' else 18 if r['kind']=='2' else 12) for r in data if k!='two' or r['kind']=='0')/(50 if k=='two' else 150) for k in ['longRun','tail','late','two']]
                score=sum(scores)/4
                print(t,gain,threshold,*scores,score)
                trials.append((score,gain,threshold))
        print(t,*max(trials,key=lambda x:x[0])[1:],file=f)
