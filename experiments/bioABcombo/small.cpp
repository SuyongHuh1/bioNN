#include "base.h"
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream f("s"+to_string(batch)+".csv");f<<head;dim=4;set<int>tasks;
 for(int j=0;j<65536;j++){
 Result r=table[j]=simulate(j,&cacheT[j]);if(!r.unst&&depends(r.value))tasks.insert(r.value);}
 assert(tasks.size()==245);
 int i=0;for(int task:tasks)if((i++)%8==batch)for(int rep=0;rep<32;rep++){
 mt19937 rng(23000000+task*32+rep);int s=rng()%65536;
 for(int mode=0;mode<=4;mode++)for(int rule=0;rule<4;rule++)trial(task,rep,s,mode,rule,4096,f);}
}
