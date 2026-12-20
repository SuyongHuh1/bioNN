#include<bits/stdc++.h>
using namespace std;
int main(){
int F[16][64];for(auto &a:F)for(auto&x:a)cin>>x;
cout<<"id,mode,noise,step,rest,fix,keep,perfect,intact,flips\n";
for(int id=0,g,s,t,k;cin>>g>>s>>t>>k;id++)for(int noise=0;noise<2;noise++)for(int m=0;m<3;m++){
 int target=noise?F[g][s]:t,ch=F[g][s]^t;
 double sums[2][3][5]={};
 for(int rep=0;rep<48;rep++){
 mt19937 rng(1000000+id*48+rep),cue(3000000+id*48+rep);
 int a=s,edits=0;bool intact=true;
 for(int j=1;j<=512;j++){
 int r=cue()%4;bool ok=!((F[g][a]^target)>>r&1);
 if(noise&&cue()%20==0)ok=!ok;
 for(int b=1;b<64;b*=2){
 unsigned x=rng();if((!ok&&m!=2)?(x<715827883u):(m!=1&&x<262144u)){a^=b;edits++;}}
 intact&=!((F[g][a]^target)&(noise?15:15^ch));
 if(j==128||j==512){
 int w=a;for(int i=0;i<3;i++){
 if(i&&m!=1){
 double p=(1-pow(1-2./16384,i==1?64:960))/2;
 for(int b=1;b<64;b*=2)if(rng()/4294967296.<p)w^=b;}
 auto&z=sums[j==512][i];int e=F[g][w]^target;z[0]+=!(e&ch);z[1]+=1-__builtin_popcount(e&~ch)/3.;z[2]+=!e;z[3]+=intact;z[4]+=edits;
 }}
 }
 }
 for(int i=0;i<2;i++)for(int j=0;j<3;j++){cout<<id<<','<<m<<','<<noise<<','<<(i?512:128)<<','<<(j==0?0:j==1?64:1024);for(double x:sums[i][j])cout<<','<<setprecision(12)<<x/48;cout<<'\n';}
}}
