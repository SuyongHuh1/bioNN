#include "common.h"
const int M=N*8;
enum Mode{R,P,D,F,E1,EF,S,U,Z,I};
string names[]={"A","P","D","M","E","EF","S","U","Z","I"};
int distOut[N];bool okcell[N];vector<int> valid;
void setup(Net&n){
 for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;
 bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(auto e:n.e[j])if(distOut[e.j]>distOut[j]+1){distOut[e.j]=distOut[j]+1;ch=true;}}
 valid.clear();for(int i=0;i<N;i++){okcell[i]=n.in[i]<0&&n.out[i]<0&&distOut[i]>=3&&distOut[i]<999;if(okcell[i])for(int k=0;k<8;k++)valid.push_back(i*8+k);}
}
struct Learner{
 Net&n;Sim s;int end;Mode mode;mt19937 g;
 int age[M]={},th[N];vector<int> pending;int proposals=0,random=0,adj=0,stabilized=0,expired=0;
 Learner(Net&n,Sim&base,int end,Mode m,int seed):n(n),s(base),end(end),mode(m),g(seed+6666){for(int i=0;i<N;i++)th[i]=ceil(s.th[i]);}
 int source(int q){return n.e[q/8][q%8].j;}
 int& weight(int q){return s.w[q/8][q%8];}
 void flip(int q){weight(q)=(3)*n.sign[source(q)]-weight(q);}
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
 bool pair=mode>=EF;
 int selected[2]={-1,-1};
 if(mode!=U){
 float back[25][N]={},score[M]={};int list[M],cnt=0;
 for(int t=end-8;t<end;t++)for(int j=0;j<8;j++)back[t+3][n.idx[j]]=1;
 for(int t=end-1;t>=0;t--)for(int i=0;i<N;i++){
 float a=(mode==R||mode==F)?1.f:back[t+3][i];if(!a||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))continue;
 int v=s.v[t+3][i],y=s.x[t+3][i];
 int margin=y?v-th[i]:th[i]-1-v;
 float soft=a/((1+margin)*(1+margin));
 for(int k=0;k<8;k++){
 auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=s.x[p][e.j],w=s.w[i][k];
 bool hit=(v+(1-2*b)*w>=th[i])!=y;
 float r=hit?a:mode<=P?0:soft*.25f;
 if(p>=3&&w&&r>back[p][e.j])back[p][e.j]=r;
 if(!b||!okcell[i]||age[q])continue;
 int delta=(3)*n.sign[e.j]-2*w;
 float u=((v+delta>=th[i])!=y)?a:mode<=P?0:soft*.25f;
 if(mode==R)u=1;if(u>score[q]){if(!score[q])list[cnt++]=q;score[q]=u;}
 }}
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
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("run"+to_string(id)+".csv");f<<"seed,type,end,rev,mode,init,live,final,proposals,random,adj,stable,expired,left,changed,needed,dual,learnedDual\n";
 for(int seed=18500+id;seed<18564;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4)){cerr<<"skip "<<seed<<" "<<type<<endl;continue;}setup(n);
 Sim base(n);base.tune(n,seed);
 for(int end:{14,22})for(int rev:{0,1})for(int m=0;m<5;m++){
 Learner z(n,base,end,Mode(m),seed);mt19937 ord(seed+2222),coin(seed+332);
 int init=z.check(rev);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool right=z.run(a)==(rev^(a/2)^(a%2));if(m==Z)right=coin()%2;
 // choose using the exact weights of this trial; expired contacts remain excluded on this proposal
 int old=z.pending.size();if(!right)z.change(b*4);
 if(old){vector<int> fresh(z.pending.begin()+old,z.pending.end());z.pending.resize(old);z.commit(right);z.pending.insert(z.pending.end(),fresh.begin(),fresh.end());}
 }}
 int live=z.check(rev);for(int q:z.pending)z.flip(q);int final=z.check(rev);
 assert(m<E1||z.proposals==z.stabilized+z.expired+int(z.pending.size()));
 int count=0,dep[4]={};
 for(int q:valid)if(z.weight(q)!=base.w[q/8][q%8]){
 count++;z.flip(q);int loss=final&~z.check(rev);z.flip(q);for(int a=0;a<4;a++)dep[a]+=(loss>>a)&1;}
 int needed=0,dual=0;for(int a=0;a<4;a++){needed|=(dep[a]>0)<<a;dual|=(dep[a]>1)<<a;}
 f<<seed<<','<<type<<','<<end<<','<<rev<<','<<names[m]<<','<<init<<','<<live<<','<<final<<','<<z.proposals<<','<<z.random<<','<<z.adj<<','<<z.stabilized<<','<<z.expired<<','<<z.pending.size()<<','<<count<<','<<needed<<','<<dual<<','<<(dual&~init)<<'\n';
 }}}
