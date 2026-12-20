#include "common.h"
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("bc"+to_string(id)+".csv");f<<"seed,type,d,home,hops,r10,r24,cells,spikes,changed,damage,injured,joint\n";
 for(int seed=18000+id;seed<18064;seed+=8)for(int type=0;type<6;type++){
 Net n(seed,N,16);wire(n,seed,type);
 for(int d:{0,2,4})if(ports(n,seed,d)){
 double hops=0;for(int j=0;j<8;j++)hops+=n.dist[n.idx[j]]/8.;
 Sim s(n);
 for(int home:{0,1}){
 if(home)s.tune(n,seed);
 int y[4][T][8],sp=0,change=0,damage=0,inj=0;bool active[N]={};int first[2][T][N];
 for(int a=0;a<4;a++){
 s.run(n,a);
 for(int t=4;t<T;t++){
 for(int j=0;j<8;j++)y[a][t][j]=s.x[t+3][n.idx[j]];
 for(int i=0;i<N;i++){int b=s.x[t+3][i];sp+=b;active[i]|=b;
 if(!(a%2))first[a/2][t][i]=b;else if(n.in[i]<0)change+=first[a/2][t][i]!=b;}
 }}
 mt19937 g(seed+332);for(int b=0;b<8;b++){
 int i=g()%N,k=g()%8,w=s.w[i][k];s.w[i][k]=0;int diff=0;
 for(int a=0;a<4;a++){s.run(n,a);for(int t=4;t<T;t++)for(int j=0;j<8;j++)diff+=y[a][t][j]!=s.x[t+3][n.idx[j]];}
 damage+=diff;inj+=diff>0;s.w[i][k]=w;}
 int joint=0;for(int t=6;t<14;t++)for(int j=0;j<8;j++)joint+=abs(y[0][t][j]-y[1][t][j]-y[2][t][j]+y[3][t][j]);
 f<<seed<<','<<type<<','<<d<<','<<home<<','<<hops;
 for(int end:{14,T}){int hit=0;for(int a:{0,2})for(int j=0;j<8;j++)for(int t=4;t<end;t++)if(y[a][t][j]!=y[a+1][t][j]){hit++;break;}f<<','<<hit/16.;}
 f<<','<<count(active,active+N,true)<<','<<sp<<','<<change<<','<<damage/6144.<<','<<inj/8.<<','<<joint/256.<<'\n';
 }}}}
