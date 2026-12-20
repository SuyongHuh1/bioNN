#include "common.h"
int score(int y,int target){return 4-__builtin_popcount(y^target);}
int signum(int x){return (x>0)-(x<0);}
void flip(int j){sgn[j/3]^=1<<(j%3);}
int run(){
 Net n;n.until(49);int h[6];for(auto &v:h){v=n.now()[readout];n.step();}return vote(h);}
int late(int target){
 Net n;n.until(145);Reader r;int m=0;
 for(int i=0;i<28;i++){int y=r.push(n.now()[readout]);if(i>=8)m|=y^target;n.step();}return 4-__builtin_popcount(m);}
using V=array<int,144>;
int main(int argc,char**argv){
 int part=atoi(argv[1]);string fn=to_string(part)+".csv";
 ofstream a("truth"+fn),b("group"+fn),c("fit"+fn);
 a<<"seed,target,layer,base,plus,minus,changed\n";
 b<<"seed,target,k,budget,control,positive,tp,best,random,helpful,improved,pure\n";
 c<<"seed,target,k,mode,attempts,used,accepted,initial,train,late\n";
 for(int seed=9000+part;seed<9240;seed+=8){
 init(seed);int base=run();V truth[15]={},p; iota(p.begin(),p.end(),0);
 for(int l=0;l<4;l++){
 int changed=0;
 for(int j=l*36;j<(l+1)*36;j++){
 flip(j);int z=run();flip(j);changed+=z!=base;
 for(int t=1;t<=14;t++)truth[t][j]=signum(score(z,t)-score(base,t));}
 for(int t=1;t<=14;t++){auto u=truth[t].begin()+36*l;
 a<<seed<<','<<t<<','<<l<<','<<score(base,t)<<','<<count(u,u+36,1)<<','<<count(u,u+36,-1)<<','<<changed<<'\n';}}
 for(int k:{2,4,8,16,48}){
 mt19937 g(seed*100+k);V sums[2][15]={};int plus[15]={},pure[15]={};
 for(int r=1;r<=8*k;r++){
 shuffle(p.begin(),p.end(),g);vector<int> ys,js;
 for(int i=0;i<144;i+=k){
 for(int j=i;j<i+k;j++)flip(p[j]);ys.push_back(run());js.push_back(i/k);
 for(int j=i;j<i+k;j++)flip(p[j]);}
 shuffle(js.begin(),js.end(),g);
 for(int t=1;t<=14;t++){
 auto &tr=truth[t];int n=count(tr.begin(),tr.end(),1);
 for(int i=0;i<144/k;i++){
 int x=signum(score(ys[i],t)-score(base,t)),y=signum(score(ys[js[i]],t)-score(base,t));
 bool all=true;
 for(int j=i*k;j<i*k+k;j++){int q=p[j];sums[0][t][q]+=x;sums[1][t][q]+=y;all&=tr[q]==1;}
 if(x>0){plus[t]++;pure[t]+=all;}}
 if(r==k||r==8*k)for(int ctrl:{0,1}){
 auto &s=sums[ctrl][t];int best=*max_element(s.begin(),s.end()),ties=0,good=0,pos=0,tp=0;
 for(int j=0;j<144;j++){if(s[j]>0){pos++;tp+=tr[j]>0;}if(s[j]==best){ties++;good+=tr[j]>0;}}
 b<<seed<<','<<t<<','<<k<<','<<r*144/k<<','<<ctrl<<','<<pos<<','<<tp<<','<<double(good)/ties<<','<<n/144.<<','<<n<<','<<plus[t]<<','<<pure[t]<<'\n';}
 }
 }
 }}
 for(int seed=9300+part;seed<9420;seed+=8)for(int t=1;t<=14;t++)for(int k:{1,4,16})for(int mode=0;mode<4;mode++){
 init(seed);mt19937 g(seed*100+t);V p;iota(p.begin(),p.end(),0);
 int y=run(),start=score(y,t),used=0,accepted=0;
 for(int i=1;i<=256;i++){
 if(y!=t){
 used++;for(int j=0;j<k;j++){swap(p[j],p[j+g()%(144-j)]);flip(p[j]);}
 int z=run(),bit=1<<(g()%4),d=score(z,t)-score(y,t);
 if(mode==3||(mode==0&&d>0)||(mode==1&&d>=0)||(mode==2&&((y^t)&bit)&&!((z^t)&bit))){y=z;accepted++;}
 else for(int j=0;j<k;j++)flip(p[j]);}
 if(i==256/k||i==256)c<<seed<<','<<t<<','<<k<<','<<mode<<','<<i<<','<<used<<','<<accepted<<','<<start<<','<<score(y,t)<<','<<late(t)<<'\n';
 }
 }
}
