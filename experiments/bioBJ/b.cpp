#include<bits/stdc++.h>
using namespace std;
int main(){
 int F[16][64];for(auto&row:F)for(int&x:row)cin>>x;
 auto cell=[](int s,int r){int a=(r>>1)^(s&1),b=(r&1)^((s>>1)&1);return (s&4)?a|b:a&b;};
 cout<<"id,dist,mode,n,fix,keep,perfect,intact,tries,writes,replays,external,draws,checks,unsafe,veto\n";
 for(int id=0,g,s,t,k;cin>>g>>s>>t>>k;id++){
 int mem=F[g][s],ch=mem^t,h=__builtin_ctz(ch);assert(__builtin_popcount(ch)==1);
 int cnt[3][6][3]={};
 for(int q=0;q<6;q++)for(int r=0;r<4;r++){
 int v=(q/3)*3,y=cell(s>>v,r);
 for(int m:{1,2})if(m==1?y:y!=cell((s^(1<<q))>>v,r)){
 cnt[m][q][2]++;for(int j=0;j<2;j++)cnt[m][q][j]+=r>>j&1;
 }}
 for(int m=0;m<4;m++){
 double agg[2][12]={};
 for(int rep=0;rep<48;rep++){
 mt19937 rng(810000+48*id+rep),sample(930000+48*id+rep);
 int st=s,f=0,tries=0,writes=0,nr=0,draws=0,checks=0,unsafe=0,veto=0,remain=0;
 bool intact=true,pass=true;
 for(int n=1;n<=512;n++){
 int y=F[g][st^f];bool modify=false;
 if(!remain){
 if((y^t)&ch){modify=true;}
 else {remain=m==3?3:1;pass=true;}
 }else{
 nr++;int r;
 if(m==3)r=(h+remain)%4;
 else{
 int mask=f?f:63,rank=sample()%__builtin_popcount(mask);while(rank--)mask&=mask-1;
 int q=__builtin_ctz(mask);int z=f?m:0;
 do{draws++;r=0;for(int j=0;j<2;j++)if(int(sample()%(2+cnt[z][q][2]))<1+cnt[z][q][j])r|=1<<j;}while(r==h);
 }
 pass&=!((y^mem)>>r&1);
 if(--remain==0){
 if(f){checks++;if((y^mem)&~ch){unsafe++;veto+=!pass;}}
 if(pass){writes+=__builtin_popcount(f);st^=f;f=0;intact&=!((F[g][st]^mem)&~ch);}
 else modify=true;
 }
 }
 if(n==128||n==512){
 int e=F[g][st]^t;auto&z=agg[n==512];z[0]+=!(e&ch);z[1]+=1-__builtin_popcount(e&~ch)/3.;z[2]+=!e;z[3]+=intact;z[4]+=tries;z[5]+=writes;z[6]+=nr;z[7]+=n-nr;z[8]+=draws;z[9]+=checks;z[10]+=unsafe;z[11]+=veto;
 }
 if(n==512)break;
 if(modify){int b=f;while(b){int bit=b&-b;b-=bit;if(rng()%4==0)f^=bit;}f^=1<<(rng()%6);tries++;}
 }
 }
 for(int i=0;i<2;i++){cout<<id<<','<<k<<','<<m<<','<<(i?512:128);for(double z:agg[i])cout<<','<<z/48;cout<<'\n';}
 }
 }
}
