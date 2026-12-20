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
 if(true)return x+(1.f-x)*y;
 return max(x,y);
 }
 mt19937 extra; int blank=0,miss=0,many=0,fill=0,cap=0;
 int touched[M]={};int errors=0,zero=0,multi=0;
 Net&n;Sim s;int end;Mode mode;mt19937 g;
 int age[M]={},th[N];vector<int> pending;int proposals=0,random=0,adj=0,stabilized=0,expired=0;
 Learner(Net&n,Sim&base,int end,Mode m,int seed):n(n),s(base),end(end),mode(m),g(seed+6666){extra.seed(seed+456789);for(int i=0;i<N;i++)th[i]=ceil(s.th[i]);}
 int source(int q){return n.e[q/8][q%8].j;}
 int& weight(int q){return s.w[q/8][q%8];}
 void flip(int q){touched[q]++;depthSum+=distOut[q/8];weight(q)=(mode==R?1:3)*n.sign[source(q)]-weight(q);}
 int readMode=0,views=0;
 int run(int a){
 s.run(n,a,end);
 int pos[4],neg[4],np=0,nn=0,sum=0;
 for(int j=0;j<8;j++){
 int v=0;for(int t=end-8;t<end;t++)v+=2*s.x[t+3][n.idx[j]]-1;
 if(n.pat[0][1][j]){neg[nn++]=-v;sum-=v;}else{pos[np++]=v;sum+=v;}}
 assert(nn==4&&np==4);
 int votes=0;views=sum>0;
 for(int k=0;k<3;k++){bool r=sum-pos[k]-neg[k]>0;votes+=r;views|=int(r)<<(2+k);}
 views|=(votes>=2)<<1;return (views>>readMode)&1;
 }
 int bestTime[M];float highest[M];
 double bins[2][M]={},sham[2][M]={};
 unsigned char used[M]={};int diffuse=0,observed=0;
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
 std::fill(highest,highest+M,0.f);float back[25][N]={},score[M]={};int list[M],cnt=0;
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
 if(u>highest[q]){highest[q]=u;bestTime[q]=t;}if(u>0){if(!score[q])list[cnt++]=q;score[q]=mergeCredit(score[q],u,false);}
 }}
 if(step<0){copy(score,score+M,probe);return;}
 }
 }
 int propose(bool correct,int policy){
 int changed=0;
 for(int q:valid){
 trace[q]*=.9892280131939755;
 for(int j=0;j<2;j++){bins[j][q]*=.9892280131939755;sham[j][q]*=.9892280131939755;}
 if(!probe[q])continue;
 int count=0;
 for(auto e:n.e[q/8])count+=s.x[bestTime[q]+3-e.d][e.j];
 assert(count>=1);
 int k=count>=3,r=extra()&1;
 if(correct){trace[q]+=probe[q];bins[k][q]+=probe[q];sham[r][q]+=probe[q];continue;}
 used[q]|=1<<k;
 if(bins[0][q]!=bins[1][q])diffuse++;
 observed++;
 double h=policy==0?0:policy==1?trace[q]:policy==2?bins[k][q]:sham[r][q];
 if(double(g())/4294967296.<-expm1(-rate*probe[q]/(1+h))){
 flip(q);changed++;trace[q]=bins[0][q]=bins[1][q]=sham[0][q]=sham[1][q]=0;
 }
 }
 if(!correct){errors++;zero+=!changed;proposals+=changed;}
 return changed;
 }
 float probe[M];double trace[M]={};
};
