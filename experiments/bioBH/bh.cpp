#include<bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 int F[16][64];for(auto&row:F)for(int &x:row)cin>>x;
 string m=argv[1];int L=m=="one"?1:m=="two"?2:m=="eight"?8:4;
 mt19937 gen(20261220+atoi(argv[2]));
 cout<<"id,rep,mode,budget,fix,keep,perfect,live,tries,writes\n";
 for(int id=0,g,s,t,k;cin>>g>>s>>t>>k;id++){
 int change=t^F[g][s];assert(__builtin_popcount(change)==1);
 if(m=="clean")t=F[g][s];
 for(int rep=0;rep<96;rep++){
 int stable=s,fast=0,row=gen()%4,tries=0,writes=0;
 for(int j=1;j<=512;j++){
 bool ok=!((F[g][stable^fast]^t)>>row&1);
 bool commit=m=="coin"?gen()%2:ok&&m!="none";
 if(commit){writes+=__builtin_popcount(fast);stable^=fast;fast=0;}
 if(j==128||j==512){
 int e=F[g][stable]^t;
 cout<<id<<','<<rep<<','<<m<<','<<j<<','<<!(e&change)<<','<<3-__builtin_popcount(e&~change)<<','<<!e<<','<<(F[g][stable^fast]==t)<<','<<tries<<','<<writes<<'\n';
 }
 if(j==512)break;
 if(m=="sync"){if(gen()%4==0)fast=0;}
 else if(m!="infinite"){int a=fast;while(a){int bit=a&-a;a-=bit;if(gen()%L==0)fast^=bit;}}
 if(!ok){
 if(m=="independent"){for(int b=1;b<64;b*=2)if(gen()%6==0){fast^=b;tries++;}}
 else{fast^=1<<(gen()%6);tries++;}
 }
 if(ok||m=="iid")row=gen()%4;
 if(!fast&&F[g][stable]==t){if(j<128)cout<<id<<','<<rep<<','<<m<<",128,1,3,1,1,"<<tries<<','<<writes<<'\n';
 cout<<id<<','<<rep<<','<<m<<",512,1,3,1,1,"<<tries<<','<<writes<<'\n';break;}
 }
 }
 }
}
