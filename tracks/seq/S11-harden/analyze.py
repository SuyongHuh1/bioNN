import numpy as np,os
w=os.environ.get('RAW','raw');pc=lambda x:bin(int(x)).count('1')*25
N_=['none','soft','full','rand']
def ci(d): return '%.1f +- %.1f'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5)
for D in (32,16):
    L=[l.strip().split(',') for q in range(96000,96080) if os.path.exists(f'{w}/{D}_{q}.csv') for l in open(f'{w}/{D}_{q}.csv')]
    A=[l for l in L if l[0]=='A'];g={}
    for l in L:
        if l[0]=='R': g.setdefault((l[1],l[2]),{})[(int(l[3]),int(l[4]))]=l
    g={k:v for k,v in g.items() if len(v)==8}
    print('D',D,'starts',len(A),'A perfect',sum(l[3]=='15' for l in A),'paired',len(g),'seeds',len({k[0] for k in g}))
    for a in (1,2):
        for h in range(4):
            x=[v[(a,h)] for v in g.values()];fa=np.array([pc(l[6]) for l in x]);mb=np.array([pc(l[7]) for l in x])
            print('  ',['','same','split'][a],N_[h],'A %.1f B %.1f both %d A100 %d B100 %d'%(fa.mean(),mb.mean(),((fa==100)&(mb==100)).sum(),(fa==100).sum(),(mb==100).sum()),'ep %.0f W %.0f blocked %.0f never %d hard0 %.3f hard1 %.3f'%tuple([np.mean([int(l[i]) for l in x]) for i in (8,9,10)]+[sum(l[11]=='-1' for l in x),np.mean([float(l[12]) for l in x]),np.mean([float(l[13]) for l in x])]))
    sd=sorted({k[0] for k in g});m=lambda fn:np.array([np.mean([fn(v) for k,v in g.items() if k[0]==s]) for s in sd])
    F={'A':lambda l:pc(l[6]),'B':lambda l:pc(l[7]),'both%':lambda l:100*(l[6]=='15'==l[7])}
    for h in (1,2,3):
        for nm,f in F.items():
            s_=m(lambda v:f(v[(1,h)])-f(v[(1,0)]));t_=m(lambda v:f(v[(2,h)])-f(v[(2,0)]));print('   ',N_[h],'-none',nm,'same',ci(s_),'| split',ci(t_),'| interaction',ci(t_-s_))
    for a in (1,2):
        print('    full-rand',['','same','split'][a],*[nm+' '+ci(m(lambda v:f(v[(a,2)])-f(v[(a,3)]))) for nm,f in F.items()])
