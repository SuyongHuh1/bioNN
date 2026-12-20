#include "../bioE3/net.h"
using V=array<int,8>;
struct Gate{V w{};int t=0;};
using Space=map<int,Gate>;
int main(int argc,char**argv){
 int seed=atoi(argv[1]);Net net(seed,512,16);V s;
 for(int i=0;i<8;i++)s[i]=1-2*net.pat[0][1][i];
 for(int it=0;it<(seed?12:3);it++){
 auto start=chrono::steady_clock::now();V x[8];string key;int goal=0;
 if(seed){
 for(int r=0;r<8;r++){
 int ty,rev,i,y;char stage;uint64_t bits;
 assert(cin>>ty>>rev>>stage>>i>>y>>bits);string rest;getline(cin,rest);assert(i==r);
 string id=to_string(seed)+","+to_string(ty)+","+to_string(rev)+","+stage;
 if(r==0)key=id;assert(key==id);goal=(rev?9:6)+16*(seed%2?9:6);
 for(int k=0;k<8;k++)x[r][k]=2*__builtin_popcount((bits>>(8*k))&255)-8;
 assert(inner_product(s.begin(),s.end(),x[r].begin(),0)==y);
 }}else{
 key="0,0,"+to_string(it)+",F";goal=it==2?170:102;
 for(int i=0;i<8;i++){x[i].fill(0);if(it!=1){x[i][0]=2*(i%2);x[i][1]=2*((i/2)%2);}}
 }
 map<string,Space> S;
 auto mask=[](const V& v,int t){int a=0;for(int r=0;r<8;r++)a|=int(v[r]>t)<<r;return a;};
 for(int b=0;b<=3;b++){
 string label="B"+to_string(b);int radix=b==0?1:b==1?2:b==2?3:5;
 Space&zero=S[b?label+"z":"B0"];Space&freeT=S[b?label:"T"];
 int n=1;for(int i=0;i<8;i++)n*=radix;
 for(int h=0;h<n;h++){
 V w,v;int z=h;
 for(int k=0;k<8;k++){int d=z%radix;z/=radix;w[k]=b==3?d-2:s[k]*(d+(b<2));}
 for(int r=0;r<8;r++)v[r]=inner_product(w.begin(),w.end(),x[r].begin(),0);
 int p=mask(v,0);
 if(!zero.count(p))zero[p]={w,0};
 auto add=[&](int t){int m=mask(v,t);if(!freeT.count(m))freeT[m]={w,t};};
 add(-129);for(int t:v)add(t);
 }}
 for(string label:{"B4s","B4"}){
 auto &base=S[label=="B4s"?"B2":"B3"];auto &dst=S[label];
 map<int,V> functions;
 for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int t=-3;t<=2;t++){
 int f=0;for(int i=0;i<4;i++)f|=((a*(i%2)+b*(i/2))>t)<<i;
 functions[f]={a,b,t};}
 assert(functions.size()==14);
 for(auto &[u,g]:base)for(auto &[v,h]:base){
 int parts[]={255^(u|v),u&~v,v&~u,u&v};
 for(auto &[f,c]:functions){int m=0;for(int i=0;i<4;i++)if(f>>i&1)m|=parts[i];
 if(!dst.count(m))dst[m]={{u,v,c[0],c[1]},c[2]};}
 }}
 for(int m=0;m<256;m++){
 bool ok=true;for(int i=0;i<8;i++)for(int j=0;j<i;j++)if(x[i]==x[j]&&((m>>i^m>>j)&1))ok=false;
 if(ok)S["B5"][m]={};}
 for(auto [a,b]:vector<pair<string,string>>{{"B0","T"},{"T","B1"},{"B0","B1z"},{"B1z","B2z"},{"B2z","B3z"},{"B1","B2"},{"B2","B3"},{"B2","B4s"},{"B3","B4"},{"B4s","B4"},{"B4","B5"}})
 for(auto &[m,g]:S[a])assert(S[b].count(m));
 for(auto &[name,sp]:S){
 int best=-1,top=-1;
 for(auto &[m,g]:sp){int a=4-__builtin_popcount((goal^m)&15),b=4-__builtin_popcount((goal^m)>>4);
 int obj=10*(a+b)+min(a,b);if(obj>top){best=m;top=obj;}}
 if(!seed){if(it==0){assert(!S["B3"].count(goal)&&S["B4"].count(goal));}if(it==1)assert(!S["B5"].count(goal));if(it==2)assert(S["B3"].count(goal));}
 cout<<key<<","<<name<<","<<goal<<","<<best<<","<<sp.size();
 auto emit=[&](Gate g){for(int t:g.w)cout<<","<<t;cout<<","<<g.t;};
 Gate g=sp.at(best);emit(g);
 if(name[1]=='4'){auto&base=S[name=="B4s"?"B2":"B3"];emit(base.at(g.w[0]));emit(base.at(g.w[1]));}else{emit({});emit({});}
 cout<<"\n";
 }
 assert(chrono::duration<double>(chrono::steady_clock::now()-start).count()<120);
 }}
