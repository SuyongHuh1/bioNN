#include<bits/stdc++.h>
using namespace std;
int gate(int a,int b,int c,int d){return ((a&b)|(c&d)|((a|b)&(c|d)))&65535;}
int dep(int f,int n){
 int r=0;for(int j=0;j<n;j++)for(int i=0;i<(1<<n);i++)
 if(((f>>i)^(f>>(i^(1<<j))))&1){r|=1<<j;break;}return r;
}
vector<int> gen(vector<int> v){
 vector<int>r;int n=v.size();for(int i=0;i<n;i++)v.push_back(v[i]^255);
 for(int i=0;i<2*n;i++)for(int j=i;j<2*n;j++)for(int k=j;k<2*n;k++)for(int l=k;l<2*n;l++)r.push_back(gate(v[i],v[j],v[k],v[l]));
 return r;
}
void static_test(){
 ofstream o("static.csv");o<<"n,sets,total,all3,all3ctx,xor3,mux\n";int mux=0;for(int i=0;i<8;i++)mux|=((i>>((i>>2)&1))&1)<<i;
 auto solve=[&](int n,vector<int>z){int m=z.size();set<int>q(z.begin(),z.end());int a=0,c=0;for(int f:q){a+=dep(f,3)==7;c+=!!(dep(f,3)&4);}o<<n<<','<<m<<','<<q.size()<<','<<a<<','<<c<<','<<q.count(150)<<','<<q.count(mux)<<'\n';};
 auto one=gen({0,170,204,240});solve(1,one);vector<int>two;
 for(int f:one){auto t=gen({0,170,204,240,f});two.insert(two.end(),t.begin(),t.end());}solve(2,two);
 for(int n=3;n<=4;n++){vector<int>out;
 for(int s=0;s<(1<<(4*n));s++){
 int r=0;
 for(int i=0;i<n;i++){int m=s>>(4*i);
 r=gate((m&1)?85:170,(m&2)?51:204,(m&4)?15:240,(m&8)?(255^r):r);}
 out.push_back(r);}
 solve(n,out);}
}
int main(){
 static_test();ofstream o("dynamic.csv"),a("functions.csv");
 o<<"n,mode,sets,t8,all4,ctx,stable,delayed,late4,lateCtx,parity\n";a<<"n,mode,phase,word,ways,example\n";
 // previous-state indices 0..3; 4 constant
 for(int n=1;n<=4;n++)for(int m=0;m<6;m++){
 if(n<4&&m%2)continue;
 map<int,pair<int,int>> t[2];int stable=0;
 for(int s=0;s<(1<<(4*n));s++){
 int x[5]={},y[5]={},z=0,diff=0;
 for(int k=1;k<=14;k++){
 int p=k<=4?0xaaaa:k<=8?0xf0f0:0,q=k<=4?0xcccc:k<=8?0xff00:0;
 for(int i=0;i<n;i++){
 int l=i?i-1:4,r=4;
 if(m%2){l=i==2?0:i==3?2:4;r=i==3?1:4;}
 if(m/2==1){if(r==4)r=i;if(m%2&&i==0)l=1;}
 if(m/2==2){if(r==4)r=i==0?n-1:(i+1)%n;if(m%2&&i==0)l=1;}
 int b=s>>(i*4);
 auto v=[&](int u,int j){return (b>>j&1)?65535^u:u;};
 y[i]=gate(v(p,0),v(q,1),v(x[l],2),v(x[r],3));
 }
 copy_n(y,n,x);
 if(k==8){auto &u=t[0][x[n-1]];u.first++;u.second=s;}
 if(k==9)z=x[n-1];if(k>9)diff|=z^x[n-1];
 }
 if(!diff){stable++;auto &u=t[1][z];u.first++;u.second=s;}
 }
 int full[2]={},ctx[2]={};
 for(int j=0;j<2;j++)for(auto [f,count]:t[j]){
 int d=dep(f,4);full[j]+=d==15;ctx[j]+=(d&3)&&(d&12);
 a<<n<<','<<m<<','<<j<<','<<f<<','<<count.first<<','<<count.second<<'\n';}
 o<<n<<','<<m<<','<<(1<<(4*n))<<','<<t[0].size()<<','<<full[0]<<','<<ctx[0]<<','<<stable<<','<<t[1].size()<<','<<full[1]<<','<<ctx[1]<<','<<t[0].count(0x6996)<<'\n';
 }return 0;}
