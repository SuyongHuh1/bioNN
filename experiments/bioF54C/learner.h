#include "common.h"
const int M=N*8;
enum Mode{R,P,D,F,E1,EF,S,U,Z,I};
string names[]={"R","P","D","F","E","EF","S","U","Z","I"};
int distOut[N];bool okcell[N];vector<int> valid;
void setup(Net&n){
 for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;
 bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(auto e:n.e[j])if(distOut[e.j]>distOut[j]+1){distOut[e.j]=distOut[j]+1;ch=true;}}
 valid.clear();for(int i=0;i<N;i++){okcell[i]=n.in[i]<0&&n.out[i]<0&&distOut[i]>=3&&distOut[i]<999;if(okcell[i])for(int k=0;k<8;k++)valid.push_back(i*8+k);}
}
double rate;
int method;
struct Learner{
 vector<double> waits,scaled;double mass=-1,eff=0; int depthSum=0;
 float mergeCredit(float x,float y,bool path){
 if(method>=6)return x+(1.f-x)*y;
 return max(x,y);
 }
 mt19937 extra; int blank=0,miss=0,many=0,fill=0,cap=0;
 int zero=0,multi=0;
 Net&n;Sim s;int end;Mode mode;mt19937 g;
 int age[M]={},th[N];vector<int> pending;int proposals=0,random=0,adj=0,stabilized=0,expired=0;
 Learner(Net&n,Sim&base,int end,Mode m,int seed):n(n),s(base),end(end),mode(m),g(seed+6666){extra.seed(seed+456789);for(int i=0;i<N;i++)th[i]=ceil(s.th[i]);}
 int source(int q){return n.e[q/8][q%8].j;}
 int& weight(int q){return s.w[q/8][q%8];}
 void flip(int q){depthSum+=distOut[q/8];weight(q)=(mode==R?1:3)*n.sign[source(q)]-weight(q);}
 int run(int a){
 int early=s.run(n,a,end);if(end==14)return early;
 int score=0;for(int t=end-8;t<end;t++)for(int j=0;j<8;j++)score+=(2*s.x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);return score>0;
 }
 int check(int rev){int mask=0;for(int a=0;a<4;a++)mask|=(run(a)==(rev^(a/2)^(a%2)))<<a;return mask;}
 bool active(int q){auto e=n.e[q/8][q%8];for(int t=e.d;t<end;t++)if(s.x[t+3-e.d][e.j])return true;return false;}
 void commit(bool ok){
 int j=0;for(int q:pending){
 if(ok&&active(q)){age[q]=0;stabilized++;}
 else if(!--age[q]){flip(q);expired++;}
 else pending[j++]=q;
 }pending.resize(j);}
 int uniform(int banned=-1){int q;do{q=g()%M;}while(!okcell[q/8]||age[q]||q==banned);return q;}
 bool linked(int q,int r){return q/8==r/8||source(q)==r/8||source(r)==q/8;}
 void change(int step){
 bool pair=mode==F||mode>=EF;
 int selected[2]={-1,-1};
 if(mode!=U){
 float back[25][N]={},score[M]={};int list[M],cnt=0;
 for(int t=end-8;t<end;t++)for(int j=0;j<8;j++)back[t+3][n.idx[j]]=1;
 for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){
 float a=back[t+3][i];if(!a||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))continue;
 int v=s.v[t+3][i],y=s.x[t+3][i];
 int margin=y?v-th[i]:th[i]-1-v;
 float soft=a/((1+margin)*(1+margin));
 for(int k=0;k<8;k++){
 auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=s.x[p][e.j],w=s.w[i][k];
 bool hit=(v+(1-2*b)*w>=th[i])!=y;
 float r=hit?a:mode<=P?0:soft*.25f;
 if(p>=3&&w)back[p][e.j]=mergeCredit(back[p][e.j],r,true);
 if(!b||!okcell[i]||age[q])continue;
 int delta=(mode==R?1:3)*n.sign[e.j]-2*w;
 float u=((v+delta>=th[i])!=y)?a:mode<=P?0:soft*.25f;
 if(u>0){if(!score[q])list[cnt++]=q;score[q]=mergeCredit(score[q],u,false);}
 }}
 if(mass<0){
 mass=0;double squares=0;
 for(double x:score){assert(isfinite(x)&&x>=0);mass+=x;squares+=x*x;}
 eff=squares?mass*mass/squares:0;
 }
 if(mode!=D){
 int policy=method%6, winner=-1,k=0;
 double first=INFINITY,total=0;
 const double window=policy>=4?rate*(-expm1(-1.)):rate;
 for(int i=0;i<N;i++)if(okcell[i]){
 double local=INFINITY;int best=-1;
 for(int q=i*8;q<i*8+8;q++)if(score[q]>0){
 double u=double(g())/4294967296.;
 double t=-log1p(-u)/score[q];
 if(policy==2)assert((t<rate)==(u< -expm1(-rate*score[q])));
 if(policy==1){
 total+=score[q];if(t<first){first=t;winner=q;}
 }else if(t<window){
 if(policy==3||policy==5){if(t<local){local=t;best=q;}}
 else{flip(q);k++;}
 }
 }
 if(best>=0){flip(best);k++;}
 }
 if(policy==1&&winner>=0){flip(winner);k++;waits.push_back(first);scaled.push_back(first*total);}
 blank+=!cnt;zero+=!k;multi+=k>1;proposals+=k;return;
 }
 blank+=!cnt;
 for(int j=0;j<=int(pair);j++){
 bool local=j&&mode!=I;double total=0;
 for(int k=0;k<cnt;k++){int q=list[k];if(!j||(q!=selected[0]&&(!local||linked(selected[0],q))))total+=score[q];}
 if(total>0){
 if(mode<=P)selected[j]=list[g()%cnt];
 else{
 double draw=total*(double(g())/4294967296.);
 for(int k=0;k<cnt;k++){int q=list[k];if(j&&(q==selected[0]||(local&&!linked(selected[0],q))))continue;
 selected[j]=q;if((draw-=score[q])<=0)break;}
 }
 }else{selected[j]=uniform(j?selected[0]:-1);random++;}
 }
 }else{selected[0]=uniform();selected[1]=uniform(selected[0]);random+=2;}
 if(pair){assert(selected[0]!=selected[1]);adj+=linked(selected[0],selected[1]);}
 for(int j=0;j<=int(pair);j++){int q=selected[j];assert(q>=0&&okcell[q/8]&&!age[q]);flip(q);proposals++;
 if(mode>=E1){age[q]=mode==S?1:8;pending.push_back(q);}}
 }
};
