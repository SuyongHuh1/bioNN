#include "common.h"
using ll=long long;
const int M=4096;
struct Arc{int i,d,q;};
struct Engine{
 Net &n; Sim s;int stop,begin,h[N],delay[N],theta[N],score[4];
 vector<Arc> children[N];vector<int> valid;
 int val[4][22][N],fire[4][25][N]={};
 int delta[22][N]={},stamp[22][N]={},id=0,pool[22][N],sz[22]={};
 int init=0;
 Engine(Net&n0,Sim&base,int end):n(n0),s(base),stop(end),begin(end-8){
 for(int i=0;i<N;i++){
 h[i]=delay[i]=n.out[i]>=0?0:999;theta[i]=ceil(s.th[i]);
 for(int k=0;k<8;k++){auto e=n.e[i][k];children[e.j].push_back({i,e.d,i*8+k});}}
 bool ch=true;while(ch){ch=false;for(int i=0;i<N;i++)for(auto e:n.e[i]){
 if(h[e.j]>h[i]+1)h[e.j]=h[i]+1,ch=true;
 if(delay[e.j]>delay[i]+e.d)delay[e.j]=delay[i]+e.d,ch=true;}}
 for(int i=0;i<N;i++)if(h[i]>=3&&h[i]<999&&n.in[i]<0&&n.out[i]<0)for(int k=0;k<8;k++)valid.push_back(8*i+k);
 for(int a=0;a<4;a++){
 int raw=s.run(n,a,end);score[a]=0;
 for(int t=0;t<end;t++)for(int i=0;i<N;i++){
 val[a][t][i]=s.v[t+3][i];fire[a][t+3][i]=s.x[t+3][i];
 if(t>=begin&&n.out[i]>=0)score[a]+=(2*fire[a][t+3][i]-1)*(1-2*n.pat[0][1][n.out[i]]);
 }
 init|=(score[a]>0)<<a;if(end==14)assert(raw==(score[a]>0));}
 }
 inline void add(int t,int i,int v){
 if(t+delay[i]>=stop||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0))return;
 if(stamp[t][i]!=id){stamp[t][i]=id;delta[t][i]=0;pool[t][sz[t]++]=i;}delta[t][i]+=v;
 }
 int probe(int q,int r=-1,int dir=1){
 int mask=0;
 for(int a=0;a<4;a++){
 id++;int y=score[a];
 for(int j:{q,r})if(j>=0){int i=j/8;auto e=n.e[i][j%8];
 for(int t=e.d;t+delay[i]<stop;t++)if(fire[a][t+3-e.d][e.j])add(t,i,n.sign[e.j]*dir);}
 for(int t=0;t<stop;t++){
 for(int k=0;k<sz[t];k++){int i=pool[t][k];int diff=(val[a][t][i]+delta[t][i]>=theta[i])-fire[a][t+3][i];if(!diff)continue;
 if(t>=begin&&n.out[i]>=0)y+=diff*2*(1-2*n.pat[0][1][n.out[i]]);
 for(auto a2:children[i])add(t+a2.d,a2.i,diff*n.sign[i]*(1+((a2.q==q||a2.q==r)?dir:0)));
 }sz[t]=0;
 }mask|=(y>0)<<a;
 }return mask;}
 int slow(int q,int r=-1,int dir=1){
 for(int j:{q,r})if(j>=0)s.w[j/8][j%8]*=1+dir;int mask=0;
 for(int a=0;a<4;a++){s.run(n,a,stop);int z=0;
 for(int t=begin;t<stop;t++)for(int j=0;j<8;j++)z+=(2*s.x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);mask|=(z>0)<<a;}
 for(int j:{q,r})if(j>=0)s.w[j/8][j%8]=n.sign[n.e[j/8][j%8].j];return mask;}
 // All edges whose doubling can produce a first divergence on the trajectory with q doubled.
 vector<int> pivot(int q=-1){
 bool marked[M]={};vector<int> ret;
 if(q>=0)s.w[q/8][q%8]*=2;
 for(int a=0;a<4;a++){
 s.run(n,a,stop);
 for(int t=0;t<stop;t++)for(int i=0;i<N;i++){
 if(t+delay[i]>=stop||h[i]<3||n.in[i]>=0)continue;
 int v=s.v[t+3][i];if(v!=theta[i]&&v!=theta[i]-1)continue;
 for(int k=0;k<8;k++){auto e=n.e[i][k];int j=i*8+k;
 if(j!=q&&!marked[j]&&s.x[t+3-e.d][e.j]&&((v+n.sign[e.j]>=theta[i])!=(v>=theta[i]))){ret.push_back(j);marked[j]=true;}
 }}}
 if(q>=0)s.w[q/8][q%8]=n.sign[n.e[q/8][q%8].j];return ret;}
};
struct Count{ll total=0,fix=0,safe=0,perfect=0,exclusive=0;int q=-1,r=-1,mask=-1;};
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("up"+to_string(part)+".csv");
 f<<"seed,type,end,init,a,rev,kind,total,fix,safe,perfect,exclusive,q,r,mask\n";
 for(int seed=18300+part;seed<18364;seed+=8)for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);if(!ports(n,seed,4)){cerr<<"unavailable "<<seed<<" "<<type<<endl;continue;}Sim s(n);s.tune(n,seed);
 for(int end:{14,22}){
 auto ptr=make_unique<Engine>(n,s,end);auto &E=*ptr;auto &v=E.valid;
 int m=v.size(),init=E.init,single[M]={};Count cnt[4][4];bool P[M]={};int rev[4],lossmask[4];
 for(int a=0;a<4;a++){rev[a]=1^((init>>a)&1)^(a/2)^(a%2);lossmask[a]=15^init^(rev[a]?9:6);}
 auto safe=[&](int a,int z){int diff=init^z;return bool(diff&(1<<a))&&!(diff&lossmask[a]);};
 auto rec=[&](int kind,int q,int r,int z,ll num=1){
 for(int a=0;a<4;a++){
 Count &c=cnt[a][kind];c.total+=num;
 if(!((init^z)&(1<<a)))continue;c.fix+=num;
 if(!safe(a,z))continue;c.safe+=num;c.perfect+=num*(z==(rev[a]?9:6));
 if(kind>=2&&!safe(a,single[q])&&!safe(a,single[r]))c.exclusive+=num;
 if(c.q<0&&num){c.q=q;c.r=r;c.mask=z;}
 }};
 mt19937 g(seed+type+end);
 for(int q:v){single[q]=E.probe(q);rec(0,q,-1,single[q]);rec(1,q,-1,E.probe(q,-1,-1));}
 for(int b=0;b<24;b++){int q=v[g()%m],r=v[g()%m];if(q==r)r=-1;
 assert(E.probe(q,r)==E.slow(q,r));assert(E.probe(q,-1,1)==E.slow(q,-1,1));}
 {
 auto piv=E.pivot();for(int q:piv)P[q]=true;
 for(int q:v){assert(P[q]||single[q]==init);
 for(int r=q+1;r/8==q/8;r++)rec(2,q,r,E.probe(q,r));}
 // Cross pairs: neither pivotal => unchanged. Both pivotal => explicit. One pivotal => check second on modified trajectory.
 ll neither=0;
 for(int q:v)if(!P[q]){int nn=m-piv.size();for(int r=q/8*8;r<q/8*8+8;r++)nn-=!P[r];neither+=nn;}
 rec(3,-1,-1,init,neither/2);
 for(int q:piv){
 int mult=m-piv.size();for(int r=q/8*8;r<q/8*8+8;r++)mult-=!P[r];
 for(int r:piv)if(q<r&&q/8!=r/8)rec(3,q,r,E.probe(q,r));
 bool Q[M]={};for(int r:E.pivot(q))if(!P[r]&&r/8!=q/8){Q[r]=true;mult--;rec(3,q,r,E.probe(q,r));}
 assert(mult>=0);if(mult){int witness=-1;for(int r:v)if(!P[r]&&!Q[r]&&r/8!=q/8){witness=r;break;}assert(witness>=0);rec(3,q,witness,single[q],mult);}
 }
 assert(cnt[0][2].total+cnt[0][3].total==1LL*m*(m-1)/2);
 }
 for(int a=0;a<4;a++)for(int k=0;k<4;k++){
 auto c=cnt[a][k];if(c.safe){assert(c.q!=c.r);assert(E.slow(c.q,c.r,k==1?-1:1)==c.mask);assert(safe(a,c.mask));}
 f<<seed<<','<<type<<','<<end<<','<<init<<','<<a<<','<<rev[a]<<','<<k<<','<<c.total<<','<<c.fix<<','<<c.safe<<','<<c.perfect<<','<<c.exclusive<<','<<c.q<<','<<c.r<<','<<c.mask<<'\n';}
 }}}
