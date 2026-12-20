#include<bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 int F[16][64];for(auto&row:F)for(int &x:row)cin>>x;
 string m=argv[1];bool trace=m.find("trace")==0;bool cycle=m!="traceRandom"||m=="cycle"||m=="leak"||m=="local"||m=="mix"||m=="strict";
 bool replay=cycle||m=="rand1"||m=="rand4";
 int K=m=="only"||m=="rand1"?1:4;
 auto cell=[](int s,int r){int a=(r>>1)^(s&1),b=(r&1)^((s>>1)&1);return (s&4)?a|b:a&b;};
 int sens[64][4]={};
 for(int s=0;s<64;s++)for(int r=0;r<4;r++)for(int q=0;q<6;q++){
 int v=(q/3)*3;if(cell(s>>v,r)!=cell((s^(1<<q))>>v,r))sens[s][r]|=1<<q;
 }
 cout<<"id,dist,mode,condition,n,fix,keep,perfect,intact,tries,writes,replays,external,liveIntact\n";
 for(int id=0,g,s,t,k;cin>>g>>s>>t>>k;id++){
 int memory=F[g][s],ch=t^memory,h=__builtin_ctz(ch);assert(__builtin_popcount(ch)==1);
 for(int c=0;c<3;c++){
 int target=c==2?memory:t,teacher=(target>>h)&1;
 double agg[2][9]={};
 for(int rep=0;rep<48;rep++){
 mt19937 rnd(719000+id*48+rep);
 double z[6]={};int stable=s,fast=0,row=h,streak=0,tries=0,writes=0,nr=0;bool intact=true,li=true;
 for(int j=1;j<=512;j++){
 bool ext=row==h;nr+=!ext;
 int desired=ext?teacher:(memory>>row&1);
 if(c&&ext&&rnd()%20==0)desired^=1;
 int actual=F[g][stable^fast];
 li&=!((actual^memory)&(c==2?15:15^ch));
 bool ok=(actual>>row&1)==desired;
 if(trace){
 for(int k=0;k<6;k++)if(fast>>k&1){
 z[k]=.75*z[k]+.25*ok;
 if(z[k]>=.65){fast^=1<<k;stable^=1<<k;writes++;z[k]=0;}
 }
 intact&=!((F[g][stable]^memory)&(c==2?15:15^ch));
 }else if(ok&&++streak==K){
 writes+=__builtin_popcount(fast);stable^=fast;fast=0;streak=0;
 intact&=!((F[g][stable]^memory)&(c==2?15:15^ch));
 }
 if(j==128||j==512){
 int e=F[g][stable]^target;auto &z=agg[j==512];z[0]+=!(e&ch);z[1]+=1-__builtin_popcount(e&~ch)/3.;z[2]+=!e;z[3]+=intact;z[4]+=tries;z[5]+=writes;z[6]+=nr;z[7]+=j-nr;z[8]+=li;
 }
 if(j==512)break;
 if(!ok||m=="traceLeak"){int a=fast;while(a){int bit=a&-a;a-=bit;if(rnd()%4==0){fast^=bit;z[__builtin_ctz(bit)]=0;}}}
 if(!ok){
 streak=0;
 if(m=="strict")continue;
 int options=63;
 if(m=="local"||(m=="mix"&&rnd()%4!=0))options=sens[stable^fast][row];
 if(options){int b=rnd()%__builtin_popcount(options);while(b--)options&=options-1;z[__builtin_ctz(options)]=0;fast^=options&-options;tries++;}
 }else{row=cycle?(row+1)%4:rnd()%4;if(m=="missing"&&row==(h+3)%4)row=h;}
 }
 }
 for(int i=0;i<2;i++){
 cout<<id<<','<<k<<','<<m<<','<<c<<','<<(i?512:128);
 for(auto v:agg[i])cout<<','<<setprecision(12)<<v/48;
 cout<<'\n';
 }
 }
 }
}
