from pathlib import Path
import csv,glob
s=Path('../bioF7L18/noteacher/run.cpp').read_text()
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
exec(Path('../bioF7L18E/budget.py').read_text())
# Resolve the next original commit from L18F. Only the diagnostic replay sees this.
lookup=''
for path in sorted(glob.glob('../bioF7L18F/raw-*.csv')):
    rows=list(csv.reader(open(path)))
    by={(r[2],r[3],r[4],r[6]):r[7] for r in rows if r[0]=='single'}
    ks=[r for r in rows if r[0]=='keep']
    for x,y in zip(ks,ks[1:]):
        if x[1:4]!=y[1:4]:continue
        o=by[y[2],y[3],y[4],y[5]]
        lookup+=f'if(seed=={x[1]}&&PG=={x[2]}&&policy=={x[3]}&&step=={x[6]}&&p.q=={x[5]})delayed(p.q,p.o,{y[5]},{o},step,inputs);\n'
s='#include <unistd.h>\n#include <sys/wait.h>\n'+s
edit('struct Z{','int policy=0;struct Z{')
edit('bool stir(int q,int o){','bool stir(int q,int o,bool full=false){')
edit('if(!cm[t])continue;', 'if(full?t>=10+GP:!cm[t])continue;')
edit('for(int type:{0,5}){','policy=PRT; if(policy==4||policy==6)PRT=1;if(policy==5)PRT=3;for(int type:{0,5}){')
edit('unsigned long long digest=0;',Path('helpers.inc').read_text()+'''
 int skip=0,begin[5]={},orig[16]={},item[16]={};
 long countK=0,countF=0;double probK=0,probF=0;
 unsigned long long digest=0;''')
edit('for(int q:z.valid){int g=q/8*NB/N;', 'double sumK[16]={},sumF[16]={};for(int q:z.valid){int g=q/8*NB/N;')
edit('if(H>0&&PRT&&PRT<3&&z.stir(q,o))H=0;', '''if(H>0){
 bool ck=z.stir(q,o),cf=z.stir(q,o,true);
 if(!ck)sumK[g]+=H,countK++;
 if(!cf)sumF[g]+=H,countF++;
 if(PRT==1&&(policy==1?ck:cf))H=0;
}''')
edit('flags[g].push_back(z.stir(q,o));','flags[g].push_back(z.stir(q,o,policy==5));')
edit('gate[g]>PG*tot[g]', 'gate[g]>PG*(policy==6?sumK[g]:tot[g])')
edit('if(PRT==3){\n // Permute','''for(int g=0;g<16;g++){probK+=min(1.,PG*sumK[g]);probF+=min(1.,PG*sumF[g]);}
 if(PRT==3){
 // Permute''')
edit('put(0,-1);if(any)', '''if(got&&!skip){
 for(int g=0;g<NB;g++)if(pv[g].q<0&&nw[g].q>=0){
   orig[g]=step;item[g]=b;
   effect(b,nw[g].q,nw[g].o,step,step,0);
 }aim(b);
}
put(0,-1);if(any)''')
edit('z.bump(p.q,p.o);W++;if(W==4)',r'''
 if(!skip){
    int g=&p-pv.data();
    effect(item[g],p.q,p.o,orig[g],step,1);
    begin[W+1]=step;
    if(policy<=3){
      '''+lookup+r'''
      fflush(stdout);
      pid_t pid=fork();assert(pid>=0);
      if(pid==0)skip=W+1;
      else {int status;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&WEXITSTATUS(status)==0);}
    }
 }
 if(skip!=W+1)z.bump(p.q,p.o);W++;if(W==4)''')
edit('if(W==4&&step==hit)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}}',r'''if(W==4&&step==hit)for(auto&p:pv)if(p.q>=0){p.q=-1;canceled++;}
 if(policy<=3)for(int id=1;id<=4;id++)if(begin[id]&&(!skip||skip==id)){
   int d=step-begin[id];
   if(d==0||d==32||d==128||d==256){
     auto copy=z;auto t=test(copy);
     printf("path,%d,%.3f,%d,%d,%d,%d,%d,%.17g,%d,%s\n",seed,PG,policy,id,step,d,skip>0,t.loss,t.correct,t.counts.c_str());
     if(skip&&d==256)exit(0);
   }
 }
}''')
edit('if(lim==4096){',r'''if(lim==4096){
 assert(!skip);
 printf("mass,%d,%.3f,%d,%ld,%ld,%.17g,%.17g\n",seed,PG,policy,countK,countF,probK,probF);''')
edit('seed,PG,PRT,int(QP)', 'seed,PG,policy,int(QP)')
print(s)
