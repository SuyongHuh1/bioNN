"""python3 confirm.py co first n out.csv | all first"""
import sys; from final import *; import coworld as wo
SETS={'Join':OFF,'Final':FINAL,'Final, no move':dict(FINAL,move=0),'Calm':CALM}; D3=DEV[1:]
def one(j):
    s,G,fr,law,dev,names=j; r,cue,st=wo.make(s,G,fr,law); A=24; ev=wo.interleave(r,st); new,old,settle=wo.trials(r,cue,G); rows=[]
    want={'S':(1,0,1),'E':(1,1,0),'none':(0,0,0)}; iu=np.triu_indices(A,1); same=np.zeros((A,A),bool)
    for c in cue: same[np.ix_(c,c)]=True
    for n in names:
        m=Join(A,G+1,s+1,dev,**SETS[n]); m.live(ev,32); m.live(settle,4); m.live([],4); b=ties(m)>.1; ok={}; once=[]
        gr=[tuple(int(b[c[i],c[j_]]) for i,j_ in((0,1),(1,2),(0,2)))==want[k] for c,k in zip(cue,wo.KINDS)]; false=(b&~same)[iu].sum()/(~same)[iu].sum()
        for e in (1,0):
            z=m.copy(e+5); sq=[(c[0],G,int(new[t])) for t,c in enumerate(cue)]; z.live(sq,0)
            if e: O=z.out()[:,G]; once=[O[c[0]]==old[t][0] for t,c in enumerate(cue)]
            z.live(sq*2,0); z.live([(c[1],G,int(new[t] if e else old[t][1])) for t,c in enumerate(cue)]*3,0); O=z.out()[:,G]; z.live([],6); Q=z.out()[:,G]
            for t,(c,k) in enumerate(zip(cue,wo.KINDS)):
                w=[new[t],new[t] if e else old[t][1],new[t] if e and k=='S' else old[t][2]]; ok[t,e]=(all(O[c[i]]==w[i] for i in range(3)),O[c[2]]==w[2],all(Q[c[i]]==w[i] for i in range(3)))
        four=[all(ok[t,e][0] for t in (i,i+3) for e in (0,1)) for i in range(3)]; rest=[all(ok[t,e][2] for t in (i,i+3) for e in (0,1)) for i in range(3)]; P=lambda ts,e: np.mean([ok[t,e][1] for t in ts])
        rows.append([s,G,fr,law,dev,n.replace(',',''),np.mean(gr[:3]),np.mean(gr[3:6]),np.mean(gr[6:]),false,np.mean(four),np.mean(rest),P((0,1,2),1),P((0,1,2),0),P((3,4,5),1),P((3,4,5),0),np.mean([ok[t,e][1] for t in (6,7) for e in (0,1)]),np.mean(once)])
    return rows
HEAD='seed,G,frames,law,dev,set,midS,midE,none,false,four,fourrest,A,B,C,D,unrelated,once'
if __name__=='__main__':
    if sys.argv[1]=='co':
        lo,n=int(sys.argv[2]),int(sys.argv[3]); S4=list(SETS); J_=[(s,16,513,'both',d,S4) for d in D3 for s in range(lo,lo+n)]
        J_+=[(s,G,513,'both',D3[0],['Join','Final']) for G in (1,4,8,32) for s in range(lo,lo+n)]+[(s,G,fr,'both',D3[0],['Final']) for G,fr in ((1,8193),(64,129)) for s in range(lo,lo+n)]+[(s,16,513,l,D3[0],['Join','Final']) for l in ('iid','skew','burst') for s in range(lo,lo+n)]
        with open(sys.argv[4],'w') as f: f.write(HEAD+'\n'); [f.write(','.join(map(str,r))+'\n') for x in pool(one,J_) for r in x]
    else:
        import exams as E
        O=E.bench.run({'Join':OFF,'Final':FINAL,'Calm':CALM},int(sys.argv[2]),ne=40,nl=12,nm=16,Fs=(3,5,6),dev=D3); import pickle; pickle.dump(O,open(sys.argv[3],'wb'))
