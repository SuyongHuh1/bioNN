"""Post hoc paired partition using the same parser as analysis.py."""
import statistics as st
src=open('analysis.py').read()
src=src[:src.index('print(count)')]
hook="""
    for label,index in [('normal',2),('before_gate',3)]:
        for same in (True,False):
            v=[x[index]-y[index] for j,x,y in zip(seq,p,z) if (j==4+int(R[3][t]))==same]
            record(label+('_same' if same else '_other'),sum(v)/len(v))
    delta=sum(x[2]-y[2] for x,y in zip(p,z))
    via=sum(x[4]-y[4] for x,y in zip(p,z))
    record('feedback_difference',via)
    record('replay_difference',delta-via)
    record('lower',delta< -1e-7)
    record('higher',delta>1e-7)
"""
exec(src.replace("    count['edges']+=1",hook+"    count['edges']+=1"))
for k in ['normal_same','normal_other','before_gate_same','before_gate_other','feedback_difference','replay_difference','lower','higher']:
    v=[st.mean(z) for z in metrics[k].values()]
    m=st.mean(v);h=3.2*st.stdev(v)/len(v)**.5
    print(k,m,m-h,m+h)
