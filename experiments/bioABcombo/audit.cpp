#include "base.h"
Result cut(S s,int start,int bias){
 U x[32]={},z=0,d=0;
 for(int k=1;k<=dim+10;k++){
 U p=k<=4?0xaaaa:k<=8?0xf0f0:0,q=k<=4?0xcccc:k<=8?0xff00:0;
 for(int i=dim-1;i>=start;i--){
 auto v=[&](int a,int j){return U(((s>>(4*i+j))&1)?~a:a);};
 x[i]=cell(v(p,0),v(q,1),v(i==start?bias:x[i-1],2),v(x[i],3));}
 if(k==dim+5)z=x[dim-1];if(k>dim+5)d|=z^x[dim-1];}
 return {z,d};
}
S draw(mt19937 &g){S x=0;for(int j=0;j<4;j++)x=(x<<32)|g();return dim==32?x:x&((S(1)<<(dim*4))-1);}
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream f("audit"+to_string(batch)+".csv");f<<"depth,rep,task,rule,scope,all,right,cut0,cut1,front\n";
 for(int depth:{8,16,32})for(int rep=batch;rep<96;rep+=8){
 dim=depth;mt19937 g(931000+dim*1000+rep);S init=draw(g);int task;
 while(true){auto z=simulate(draw(g));if(!z.unst&&depends(z.value)){task=z.value;break;}}
 for(int rule:{0,2,3})for(int scope=0;scope<3;scope++){
 mt19937 rng(23000000+task*32+rep);rng();S s=init;Result cur=simulate(s);int used=0;
 while(used<2048){
 int bit=1<<(rng()%16);used++;if(!(bad(cur,task)&bit))continue;
 S before=s;Result old=cur;bool solved=false;
 for(int k=0;k<(rule?4:1)&&used<2048;k++){
 unsigned u=rng();int j=scope==0?u%(4*dim):scope==1?4*(dim-4)+u%16:u%16;
 s=toggle(s,j);cur=simulate(s);used++;solved=!(bad(cur,task)&bit);if(solved)break;}
 if(!solved&&rule==2){s=before;cur=old;}}
 int e=bad(cur,task);
 f<<depth<<','<<rep<<','<<task<<','<<rule<<','<<scope<<','<<!e<<','<<16-__builtin_popcount(e)<<','<<!bad(cut(s,dim-4,0),task)<<','<<!bad(cut(s,dim-4,65535),task)<<','<<!bad(cut(s,1,0),task)<<'\n';
 }
 }}
