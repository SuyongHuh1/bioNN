#include "learner.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]);method=0;
 ofstream f("probe"+to_string(id)+".csv");f<<"seed,type,row,q,group,now,past,hit\n";f<<setprecision(12);
 for(int seed=19600+id;seed<19728;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);Learner z(n,base,22,F,seed);
 float c[4][M];int group[M]={},out[4];
 for(int a=0;a<4;a++){
 out[a]=z.run(a);z.change(-1);copy(z.probe,z.probe+M,c[a]);
 for(int q:valid){
 auto e=n.e[q/8][q%8];int k=0;
 for(int t=e.d;t<22;t++)k+=z.s.x[t+3-e.d][e.j];
 group[q]=group[q]*23+k;}}
 for(int a=0;a<4;a++){
 unordered_map<int,int> cnt;
 for(int q:valid)if(c[a][q]>0)cnt[group[q]]++;
 for(int q:valid)if(c[a][q]>0&&cnt[group[q]]>1){
 double past=0;for(int b=0;b<4;b++)if(a!=b)past+=c[b][q]/3.;
 z.flip(q);int hit=z.run(a)!=out[a];z.flip(q);
 f<<seed<<','<<type<<','<<a<<','<<q<<','<<group[q]<<','<<c[a][q]<<','<<past<<','<<hit<<'\n';
 }}
 }}
