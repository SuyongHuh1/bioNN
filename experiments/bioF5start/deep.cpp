#include "common.h"
int distOut[N],cutoff;
int pick(Sim&s,Net&n,int mode,mt19937&g,int &fallback){
 int choices[N*8],cnt=0;
 if(mode){
 bool reach[17][N]={},used[N*8]={};
 if(mode==2)for(int t=6;t<14;t++)for(int j=0;j<8;j++)reach[t+3][n.idx[j]]=true;
 for(int t=13;t>=0;t--)for(int i=0;i<N;i++){
 if((mode==2&&!reach[t+3][i])||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))continue;
 int v=s.v[t+3][i],y=s.x[t+3][i];
 if((v+1<s.th[i])||(v-1>=s.th[i]))continue;
 for(int k=0;k<8;k++){
 auto e=n.e[i][k];int p=t+3-e.d;
 if(mode==2&&s.w[i][k]&&((v+(1-2*s.x[p][e.j])*s.w[i][k]>=s.th[i])!=y))reach[p][e.j]=true;
 if(distOut[i]<cutoff||distOut[i]>=999||n.in[i]>=0||n.out[i]>=0||!s.x[p][e.j]||used[i*8+k])continue;
 if((v+n.sign[e.j]-2*s.w[i][k]>=s.th[i])!=y){choices[cnt++]=i*8+k;used[i*8+k]=true;}
 }}}
 if(cnt)return choices[g()%cnt];
 fallback+=mode!=0;int q;do{q=g()%(N*8);}while(distOut[q/8]<cutoff||distOut[q/8]>=999||n.in[q/8]>=0||n.out[q/8]>=0);return q;
}
int correct(Sim&s,Net&n,int a,int rev){return s.run(n,a,14)==(rev^(a/2)^(a%2));}
int eval(Sim&s,Net&n,int rev){int c=0;for(int a=0;a<4;a++)c+=correct(s,n,a,rev);return c;}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("deep_"+to_string(id)+".csv");f<<"seed,type,d,home,rev,mode,initial,acc32,acc,perfect,edits,fallback,fix,cutoff,guidedfix\n";
 for(int seed=18100+id;seed<18164;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);
 for(int d:{4})if(ports(n,seed,d)){
 Sim base(n);
 for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;
 bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(auto e:n.e[j])if(distOut[e.j]>distOut[j]+1){distOut[e.j]=distOut[j]+1;ch=true;}}
 for(int home:{1}){
 if(home)base.tune(n,seed);
 for(cutoff=1;cutoff<=3;cutoff++)for(int rev:{0,1})for(int mode:{0,1,2}){
 Sim s=base;mt19937 g(seed+6666),ord(seed+2222);int gf=0,edits=0,fb=0,fix=0,initial=eval(s,n,rev),mid=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);for(int a:o){
 if(correct(s,n,a,rev))continue;
 int last=fb;int q=pick(s,n,mode,g,fb),i=q/8,k=q%8;
 
 s.w[i][k]=n.sign[n.e[i][k].j]-s.w[i][k];edits++;
 int ok=correct(s,n,a,rev);fix+=ok;gf+=ok&&(last==fb)&&mode>0; 
 }if(b==7)mid=eval(s,n,rev);}
 int end=eval(s,n,rev);
 f<<seed<<','<<type<<','<<d<<','<<home<<','<<rev<<','<<mode<<','<<initial/4.<<','<<mid/4.<<','<<end/4.<<','<<(end==4)<<','<<edits<<','<<fb<<','<<fix<<','<<cutoff<<','<<gf<<'\n';
 }}}}}
