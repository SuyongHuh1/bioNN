#include<bits/stdc++.h>
using namespace std;
using B=bitset<256>;using L=array<B,12>;using E=array<B,36>;
using Cut=bitset<36>;
B maj(B a,B b,B c){return (a&b)|(a&c)|(b&c);}
struct Net{
 bool inv[21][36];int D;int p[21][36];L base{};vector<L>x;
 Net(int d,mt19937&g):D(d),x(d+1){
 for(int j=0;j<8;j++)for(int i=0;i<256;i++)base[j][i]=(i>>j)&1;
 x[0]=base;
 for(int l=1;l<=D;l++){
 vector<int>a(l==1?8:12);iota(a.begin(),a.end(),0);
 for(int j=0;j<12;j++){shuffle(a.begin(),a.end(),g);copy_n(a.begin(),3,p[l]+3*j);}
 for(int i=0;i<36;i++)inv[l][i]=g()%2; x[l]=layer(x[l-1],l,{});
 }}
 L layer(const L& s,int l,Cut c){
 L r; for(int j=0;j<12;j++){
 int k=j*3;auto get=[&](int i){return c[i]?B{}:(inv[l][i]?~s[p[l][i]]:s[p[l][i]]);};
 r[j]=maj(get(k),get(k+1),get(k+2));}return r;}
 L run(Cut c,int l=1){L r=layer(x[l-1],l,c);while(++l<=D)r=layer(r,l,{});return r;}
 vector<E> rev(bool gate,int out=0){
 vector<E> m(D+1); L r{};r[out]=x[D][out];
 for(int l=D;l>=1;--l){
 L prev{};for(int j=0;j<12;j++){
 B q=r[j];int k=j*3;
 if(gate)q&=~(x[l-1][p[l][k]]&x[l-1][p[l][k+1]]&x[l-1][p[l][k+2]]);
 for(int i=k;i<k+3;i++){int a=p[l][i];m[l][i]=q&x[l-1][a];prev[a]|=m[l][i];}}
 r=prev;}return m;}
};
B diff(const L&a,const L&b,int n){B v;for(int i=0;i<n;i++)v|=a[i]^b[i];return v;}
