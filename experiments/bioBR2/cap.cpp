#include "common.h"
int check(Net n,int start,int target,int len){
 n.until(start);Reader r;int errors=0;
 for(int j=0;j<len+8;j++){
 int y=r.push(n.now()[readout]);if(j>=8)errors|=y^target;n.step();}
 return errors;
}
void pulse(Net& n,int value,int mask){
 S prev=n.now();n.step();
 for(int i=(readout%4);i<48;i+=4){
 auto v=[&](int j){return prev[id[1][i][j]]^((sgn[i]>>j&1)?15:0);};
 int y=fire(v(0),v(1),v(2),value);
 int &z=n.now()[12+i];z=(z&~mask)|(y&mask);}
}
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream b("tmpb"+to_string(batch)+".csv"),c("cap"+to_string(batch)+".csv");
 b<<"seed,target,mode,wrong,immediate,late,allgood\n";
 c<<"seed,target,mode,edits,late,correct\n";
 for(int seed=7500+batch;seed<7560;seed+=8)for(int target=1;target<=14;target++){
 init(seed);Net base;base.until(49);int wrong=check(base,49,target,1);base.until(57);
 for(int mode=0;mode<3;mode++){
 Net n=base;for(int j=0;j<6;j++)pulse(n,mode==2?15^target:target,mode?wrong:0);
 int im=check(n,58,target,1),late=check(n,145,target,20);
 b<<seed<<','<<target<<','<<mode<<','<<__builtin_popcount(wrong)<<','<<__builtin_popcount(wrong&~im)<<','<<__builtin_popcount(wrong&~late)<<','<<!late<<'\n';
 }
 for(int mode=0;mode<4;mode++){
 init(seed);mt19937 g(seed*10000+target);int edits=0;
 for(int q=0;q<256&&edits<4;q++){
 int bit=1<<(g()%4),i=g()%48,j=g()%3;
 Net free;free.until(49);int err=check(free,49,target,1);
 if(!err)break;
 if(!(err&bit))continue;
 if(mode){
 free.until(57);Net forced=free;S pre;
 for(int k=0;k<6;k++){pre=forced.now();pulse(forced,target,bit);free.step();}
 int post=forced.now()[12+i];
 if(!((post^free.now()[12+i])&bit))continue;
 bool aligned=!((pre[id[1][i][j]]^((sgn[i]>>j&1)?15:0)^post)&bit);
 if((mode==2&&aligned)||(mode==3&&!aligned))continue;
 }
 sgn[i]^=1<<j;edits++;
 }
 int late=check(Net{},145,target,20);
 c<<seed<<','<<target<<','<<mode<<','<<edits<<','<<!late<<','<<4-__builtin_popcount(late)<<'\n';
 }
 }}
