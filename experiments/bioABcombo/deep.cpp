#include "base.h"
S draw(mt19937 &g){S x=0;for(int j=0;j<4;j++)x=(x<<32)|g();return dim==32?x:x&((S(1)<<(dim*4))-1);}
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream f("d"+to_string(batch)+".csv"),a("impact"+to_string(batch)+".csv");f<<head;
 dim=4;for(int x=0;x<65536;x++)table[x]=simulate(x,&cacheT[x]);
 a<<"depth,rep,task,attempts,layer,changed,stable,local\n";
 for(int depth:{4,8,16,32})for(int rep=batch;rep<96;rep+=8){
 dim=depth;mt19937 g(931000+dim*1000+rep);S init=draw(g);int attempts=0,task;
 while(true){S teacher=draw(g);Result z=eval(teacher);attempts++;if(!z.unst&&depends(z.value)){task=z.value;break;}assert(attempts<1000000);}
 Trace t,u;auto ref=simulate(init,&t);
 for(int i=0;i<dim;i++){
 int changed=0,stable=0,local=0;
 for(int j=0;j<4;j++){auto z=simulate(toggle(init,4*i+j),&u);
 int diff=0;for(int k=1;k<=dim+10;k++)diff|=t.v[k][i]^u.v[k][i];
 int impact=(ref.unst^z.unst)|((ref.value^z.value)&~(ref.unst|z.unst));
 assert(!(impact&~diff));
 changed+=__builtin_popcount(impact);stable+=__builtin_popcount((ref.value^z.value)&~(ref.unst|z.unst));local+=__builtin_popcount(diff);}
 a<<dim<<','<<rep<<','<<task<<','<<attempts<<','<<i<<','<<changed<<','<<stable<<','<<local<<'\n';}
 for(int mode=0;mode<=4;mode++)for(int rule=0;rule<4;rule++)trial(task,rep,init,mode,rule,2048,f);
 }}
