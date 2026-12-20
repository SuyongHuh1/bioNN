#include "common.h"
int main(int argc,char**argv){
 int batch=atoi(argv[1]);ofstream f("a"+to_string(batch)+".csv");
 f<<"seed,target,delay,first,late,terminal,repeat\n";
 vector<int> ds={-1,0,1,2,3,4,5,6,9,12,18,24,48,96};
 for(int seed=7200+batch;seed<7320;seed+=8)for(int target=1;target<=14;target++){
 init(seed);mt19937 g(seed*10000+target);int hit[14],late[14]={},terminal=0,rep[14]={};fill_n(hit,14,-1);
 for(int e=0;e<=256;e++){
 Net on; on.until(24);int held[6];for(int j=0;j<6;j++){held[j]=on.now()[readout];on.k=22+on.k%2;on.step();}
 Net n;int h[180]={};S ring[6];int repeat=999;
 for(int k=1;k<=169;k++){
 n.step();h[k]=n.now()[readout];
 if(k>=31&&ring[k%6]==n.now()){repeat=k-6;for(int j=k+1;j<=169;j++)h[j]=h[j-6];break;}
 ring[k%6]=n.now();}
 bool good=true;for(int j=145;j<165&&good;j++)good=vote(h+j)==target;
 if(e==256)terminal=good;
 for(int i=0;i<14;i++){
 if(repeat<=25+ds[i])rep[i]++;
 if(hit[i]<0&&vote(i?h+25+ds[i]:held)==target){hit[i]=e;late[i]=good;}
 }
 if(e%4==0)g();
 int loc=order[0];int p=g()%48;loc=p/12*12+order[p%12];sgn[loc]^=1<<(g()%3);
 }
 for(int i=0;i<14;i++)f<<seed<<','<<target<<','<<ds[i]<<','<<hit[i]<<','<<late[i]<<','<<terminal<<','<<rep[i]<<'\n';
 }}
