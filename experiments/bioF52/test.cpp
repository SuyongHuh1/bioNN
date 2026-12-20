#include "common.h"
int distOut[N],rule;
bool allowed(int i,Net&n){return n.in[i]<0&&n.out[i]<0&&distOut[i]>=3&&distOut[i]<999;}
struct Model{
 int w[N*8][2],vote[N*8]={},protect[N*8]={};
 int x[17][N]={},v[17][N];float th[N];
 Model(Net&n,Sim&base){for(int i=0;i<N;i++){th[i]=base.th[i];for(int k=0;k<8;k++)w[i*8+k][0]=w[i*8+k][1]=base.w[i][k];}}
 int gate(E e,int t){
 if(rule==4)return t%2;
 if(rule!=2)return 0;
 int p=t+3-e.d;
 return p>0&&(x[p-1][e.j]||(p>1&&x[p-2][e.j])||(p>2&&x[p-3][e.j]));
 }
 int run(Net&n,int a){
 int score=0;
 for(int t=0;t<14;t++){
 for(int i=0;i<N;i++){
 int y=0;for(int k=0;k<8;k++){auto e=n.e[i][k];if(x[t+3-e.d][e.j])y+=w[8*i+k][gate(e,t)];}
 v[t+3][i]=y;x[t+3][i]=n.in[i]>=0&&t<10?(n.pat[t<4][0][n.in[i]]^(t<4?a/2:a%2)):n.out[i]>=0&&t<4?0:y>=th[i];
 }
 if(t>=6)for(int j=0;j<8;j++)score+=(2*x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);
 }return score>0;}
 int probe(Net&n,int rev){int mask=0;for(int a=0;a<4;a++)mask|=(run(n,a)==(rev^(a/2)^(a%2)))<<a;return mask;}
 void ballot(int q,bool ok){int d=w[q][0]?1:-1;vote[q]=clamp(vote[q]+(ok?d:-d),-3,3);}
 int pick(Net&n,mt19937&g,bool ok,int step,bool&fb){
 if(ok&&rule!=1&&rule!=3)return -1;
 bool reach[17][N]={},used[N*8]={};int list[N*8],cnt=0;
 for(int t=6;t<14;t++)for(int j=0;j<8;j++)reach[t+3][n.idx[j]]=true;
 for(int t=13;t>=0;t--)for(int i=0;i<N;i++){
 if(!reach[t+3][i]||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))continue;
 int z=v[t+3][i],y=x[t+3][i];if((z+1<th[i])||(z-1>=th[i]))continue;
 for(int k=0;k<8;k++){
 auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=gate(e,t),w0=w[q][b];
 if(w0&&((z+(1-2*x[p][e.j])*w0>=th[i])!=y))reach[p][e.j]=true;
 if(!allowed(i,n)||!x[p][e.j]||used[q])continue;
 if((z+n.sign[e.j]-2*w0>=th[i])!=y){
 list[cnt++]=2*q+b;used[q]=true;
 if(rule==1&&ok)protect[q]=step+9;
 if(rule==3)ballot(q,ok);
 } }}
 if(ok)return -1;
 int q,b=0;
 if(cnt){int t=list[g()%cnt];q=t/2;b=t%2;}
 else{
 fb=true;do{q=g()%(N*8);}while(!allowed(q/8,n));
 if(rule==3)ballot(q,false);
 if(rule==2||rule==4)b=gate(n.e[q/8][q%8],13);
 }
 if(rule==1&&step<protect[q])return -1;
 if(rule==3&&vote[q]*(w[q][0]?1:-1)>-2)return -1;
 return 2*q+b;
 }
};
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("part"+to_string(id)+".csv");
 f<<"seed,type,rev,rule,init,end,errors,edits,fb,fix,gfix,loss,gain,again,clean,ever,distinct,undo\n";
 for(int seed=18100+id;seed<18264;seed+=8)if(seed<18164||seed>=18200)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));
 Sim base(n);base.tune(n,seed);
 for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;
 bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(auto e:n.e[j])if(distOut[e.j]>distOut[j]+1){distOut[e.j]=distOut[j]+1;ch=true;}}
 for(int rev:{0,1})for(rule=0;rule<(seed<18200?1:5);rule++){
 Model s(n,base);mt19937 g(seed+6666),ord(seed+2222);
 int mask=s.probe(n,rev),init=mask,seen=0,ever=mask==15,errs=0,edits=0,fb=0,fix=0,gfix=0,loss=0,gain=0,again=0,clean=0,undo=0,last=-1;
 for(int block=0;block<32;block++){int o[]={0,1,2,3};shuffle(o,o+4,ord);int l=0;
 for(int a:o){
 bool ok=s.run(n,a)==(rev^(a/2)^(a%2));assert(ok==bool(mask&(1<<a)));errs+=!ok;
 bool fallback=false;int j=s.pick(n,g,ok,block*4+l++,fallback);if(j<0)continue;
 assert(!ok);edits++;fb+=fallback;undo+=last==j;last=j;
 int q=j/2,i=q/8,k=q%8;
 s.w[q][j%2]=n.sign[n.e[i][k].j]-s.w[q][j%2];
 int next=s.probe(n,rev);int repaired=(next>>a)&1,drop=__builtin_popcount(mask&~next);
 fix+=repaired;gfix+=repaired&&!fallback;loss+=drop;gain+=__builtin_popcount(next&~mask)-repaired;
 clean+=repaired&&!drop;again+=repaired&&bool(seen&(1<<a));seen|=repaired<<a;mask=next;ever|=mask==15;
 }}
 assert(__builtin_popcount(mask)-__builtin_popcount(init)==fix+gain-loss);
 f<<seed<<','<<type<<','<<rev<<','<<rule<<','<<init<<','<<mask<<','<<errs<<','<<edits<<','<<fb<<','<<fix<<','<<gfix<<','<<loss<<','<<gain<<','<<again<<','<<clean<<','<<ever<<','<<__builtin_popcount(seen)<<','<<undo<<'\n';
 }}}
