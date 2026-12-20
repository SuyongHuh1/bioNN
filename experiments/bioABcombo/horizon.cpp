#include "base.h"
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream f("h"+to_string(batch)+".csv");f<<"task,rep,span,mode,all,correct,changes,rollbacks\n";dim=4;set<int>tasks;
 for(int j=0;j<65536;j++){auto z=table[j]=simulate(j);if(!z.unst&&depends(z.value))tasks.insert(z.value);}
 assert(tasks.size()==245);int idx=0;
 for(int t:tasks)if(idx++%8==batch)for(int r=0;r<32;r++)
 for(int span:{1,2,4,8,16,32})for(int mode=0;mode<3;mode++){
 mt19937 g(32700000+t*32+r);int s=g()%65536,ed=0,used=0,undo=0;
 while(used<4096){
 int bit=1<<(g()%16);used++;if(!(bad(table[s],t)&bit))continue;
 int old=s;bool success=false;
 for(int k=0;k<span&&used<4096;k++){
 s^=1<<(g()%16);ed++;
 if(mode==2&&k+1<span)continue;
 used++;
 if(!(bad(table[s],t)&bit)){success=true;break;}
 }
 if(mode!=1&&!success){s=old;undo++;}
 }
 int e=bad(table[s],t);f<<t<<','<<r<<','<<span<<','<<mode<<','<<!e<<','<<16-__builtin_popcount(e)<<','<<ed<<','<<undo<<'\n';
 }}
