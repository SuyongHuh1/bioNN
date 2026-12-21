#include "../bioE0/learner.h"
int main(){
 method=0;rate=.0625;
 int seed,type,rev,m,paths=0;
 char a,tag;
 while(cin>>tag>>seed>>type>>rev>>a>>m){
  assert(tag=='S' && a=='N');
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed);
  Learner z(n,base,22,F,seed);
  assert(m==z.check(rev));paths++;
  int trace[M]={},last[M]={};
  for(int h=1;h<=128;h++){
   int j;cin>>tag>>j;assert(cin);
   bool good=z.run(j)==(rev^(j/2)^(j%2));
   assert(good==bool(m&(1<<j)) && tag==(good?'C':'E'));
   if(good){
    for(int q:valid){
     int i=q/8;auto e=n.e[i][q%8];int delta=(3-2*abs(z.weight(q)))*n.sign[e.j];
     for(int t=3+e.d;t<25;t++)if(z.s.x[t-e.d][e.j]&&
      (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){
       trace[q]=min(3,trace[q]+1);last[q]=h;break;
      }
    }
    continue;
   }
   int end,k;cin>>end>>k;
   int bins[4]={},age=0;
   for(int l=0;l<k;l++){
    int x;cin>>x;int q=x/4;assert(cin && q>=0 && q<M && trace[q]==x%4);
    bins[trace[q]]++;
    if(trace[q]){assert(last[q]);age+=h-last[q];trace[q]--;}
    z.flip(q);
   }
   assert(end==(k?z.check(rev):m));
   if(k){
    cout<<seed<<' '<<type<<' '<<rev<<' '<<h<<' '<<m<<' '<<end;
    for(int b:bins)cout<<' '<<b;
    cout<<' '<<age<<'\n';
   }
   m=end;
  }
 }
 assert(paths==1536);
}
