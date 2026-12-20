#include<bits/stdc++.h>
using namespace std;
struct E{int j,d;};
struct Net{
 int n,r,sign[1024],th[1024],in[1024],out[1024],idx[8],pat[2][2][8],dist[1024];
 E e[1024][8];
 Net(int s,int N,int R):n(N),r(R){
 mt19937 g(77890+s),h(93200+s),gen(180000+s),dl(851000+s),u(71923+s);
 int p[1024];iota(p,p+n,0);
 for(int i=0;i<n;i+=16){
 shuffle(p+i,p+i+16,g);fill(th+i,th+i+8,2);fill(th+i+8,th+i+16,4);shuffle(th+i,th+i+16,h);}
 for(int i=0;i<n;i++){
 sign[p[i]]=i%16<2?-1:1;in[i]=(i<16&&!(i%2))?i/2:-1;dist[i]=in[i]>=0?0:999;
 int a[32],c=0;for(int j=0;j<n;j++)if(i!=j&&min(abs(i-j),n-abs(i-j))<=r)a[c++]=j;
 for(int k=0;k<8;k++){swap(a[k],a[k+gen()%(c-k)]);e[i][k]={a[k],1+int(dl()%3)};}
 }
 for(int k=0;k<2;k++)for(int t=0;t<2;t++){
 int *a=pat[t][k];for(int i=0;i<8;i++)a[i]=i%2;
 do{shuffle(a,a+8,u);}while(t&&inner_product(a,a+8,pat[0][k],0)!=2);
 }
 bool change=true;while(change){change=false;for(int i=0;i<n;i++)for(auto a:e[i])if(dist[i]>1+dist[a.j]){dist[i]=1+dist[a.j];change=true;}}
 }
 int pick(int s,int depth){
 vector<int> v;fill(out,out+n,-1);
 for(int i=0;i<n;i++)if(dist[i]==depth)v.push_back(i);
 mt19937 gen(900000+s+depth*20000);shuffle(v.begin(),v.end(),gen);
 if(v.size()>=8)for(int j=0;j<8;j++){idx[j]=v[j];out[idx[j]]=j;assert(in[idx[j]]<0);}
 return v.size();}
};
struct S{
 int x[4][1024]={},t=0;float s[1024][8]={},h[1024]={};
 template<int M> void step(const Net&n,int task,int cue,int target){
 int*y=x[t%4];
 for(int i=0;i<n.n;i++){
 int a[8];float sum=0;
 for(int k=0;k<8;k++){auto e=n.e[i][k];a[k]=x[(t+4-e.d)%4][e.j];sum+=a[k]*n.sign[e.j]*(1+.70f*s[i][k]);}
 int u=n.in[i],v=n.out[i];
 y[i]=(cue>=0&&u>=0)?n.pat[task][0][u]^cue:(target!=-1&&v>=0)?(target==-2?0:n.pat[task][1][v]^target):sum>=n.th[i]-.5f;
 if constexpr(M>=0){
 for(int k=0;k<8;k++){
 float& b=s[i][k];float l=M==3?a[k]*h[i]:a[k];
 b*=.9986471129f;if(y[i])b+=.025f*(n.sign[n.e[i][k].j]*(2*l-1)-b);
 }if constexpr(M==3)h[i]+=.25f*(y[i]-h[i]);}
 }t++;}
};
template<int M>void train(S&z,const Net&n,int order[][4],int task,int rev){
 for(int j=0;j<16;j++)for(int a:order[j]){
 for(int t=0;t<4;t++)z.step<M>(n,1,a/2,-2);
 for(int t=0;t<12;t++)z.step<M>(n,0,t<6?a%2:-1,t<6?a%2^rev^(task*(a/2)):-1);
 }}
void test(ostream&f,S &z,const Net&n,int task,int rev){
 for(int i=0;i<n.n;i++)for(float&v:z.s[i])v*=exp2f(-.125f);
 int y[4][98][8];
 for(int a=0;a<4;a++){
 z.t=0;memset(z.x,0,sizeof z.x);
 for(int t=0;t<4;t++)z.step<-1>(n,1,a/2,-2);
 for(int t=0;t<98;t++){
 z.step<-1>(n,0,t<6?a%2:-1,-1);
 for(int j=0;j<8;j++)y[a][t][j]=z.x[(z.t-1)%4][n.idx[j]];
 }}
 for(int end:{10,24,96}){
 int cnt=0;for(int a:{0,2})for(int j=0;j<8;j++)for(int t=0;t<end;t++)if(y[a][t][j]!=y[a+1][t][j]){cnt++;break;}
 f<<','<<cnt/16.;}
 int score[12]={},joint=0,cue=0,act=0;
 for(int t=2;t<98;t++)for(int j=0;j<8;j++){
 int c=0,b=0;
 for(int a=0;a<4;a++){
 int v=y[a][t][j];score[(t-2)/8]+=v==(n.pat[0][1][j]^rev^(a%2)^(task*(a/2)));
 c+=(1-2*(a%2))*v;b+=(1-2*((a%2)^(a/2)))*v;if(t<10)act+=v;}
 if(t<10){joint+=abs(b);cue+=abs(c);}
 }
 f<<','<<joint/256.<<','<<cue/256.<<','<<act/256.;
 for(int v:score)f<<','<<v/256.;f<<'\n';
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("part"+to_string(id)+".csv"),g("availability"+to_string(id)+".csv");
 g<<"seed,r,n,depth,count\n";f<<setprecision(12)<<"seed,r,n,depth,m,task,rev,r10,r24,r96,joint,cue,active";
 for(int i=0;i<12;i++)f<<",a"<<i;f<<'\n';
 for(int seed=17000+id;seed<17128;seed+=8){
 mt19937 gen(seed+4182);int order[16][4];for(auto&a:order){iota(a,a+4,0);shuffle(a,a+4,gen);}
 for(int r:{16,7})for(int N:{128,256,512,1024}){
 Net n(seed,N,r);
 for(int d:{1,2,4,8}){
 int count=n.pick(seed,d);g<<seed<<','<<r<<','<<N<<','<<d<<','<<count<<'\n';if(count<8)continue;
 for(int mode=-1;mode<=3;mode+=mode==-1?1:3)for(int task=0;task<=(mode>=0);task++)for(int rev=0;rev<=(mode>=0);rev++){
 S z;if(mode==0)train<0>(z,n,order,task,rev);if(mode==3)train<3>(z,n,order,task,rev);
 f<<seed<<','<<r<<','<<N<<','<<d<<','<<mode<<','<<task<<','<<rev;test(f,z,n,task,rev);
 }}}}return 0;}
