#include "common.h"
int check(Net n,int start,int target,int len){
 n.until(start);Reader r;int errors=0;
 for(int j=0;j<len+8;j++){
 int y=r.push(n.now()[readout]);if(j>=8)errors|=y^target;n.step();}
 return errors;
}
int where;
void pulse(Net& n,int value,int mask){
 S prev=n.now();n.step();
 for(int i=(readout%4);i<48;i+=4){
 if((where==1&&12+i!=readout)||(where==2&&12+i==readout))continue;
 auto v=[&](int j){return prev[id[1][i][j]]^((sgn[i]>>j&1)?15:0);};
 int y=fire(v(0),v(1),v(2),value);
 int &z=n.now()[12+i];z=(z&~mask)|(y&mask);}
}
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream b("extra"+to_string(batch)+".csv");
 b<<"seed,target,mode,wrong,immediate,late,allgood\n";

 for(int seed=8100+batch;seed<8700;seed+=8)for(int target=1;target<=14;target++){
 init(seed);Net base;base.until(49);int wrong=check(base,49,target,1);base.until(57);
 for(int mode=1;mode<=6;mode++){
 where=(mode-1)/2;Net n=base;for(int j=0;j<6;j++)pulse(n,mode%2==0?15^target:target,mode?wrong:0);
 int im=check(n,58,target,1),late=check(n,145,target,20);
 b<<seed<<','<<target<<','<<mode<<','<<__builtin_popcount(wrong)<<','<<__builtin_popcount(wrong&~im)<<','<<__builtin_popcount(wrong&~late)<<','<<!late<<'\n';
 }
}}
