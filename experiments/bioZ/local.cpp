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
int main(){
 ofstream u("local.csv");
 //z<<"depth,seed,layer,truth,raw,raw_tp,gate,gate_tp\n";
 u<<"depth,seed,outputs,broken,method,needed,corrected,unchanged,damaged,exact,cuts,probes,train_errors\n";
 for(int d:{4,8,12,20})for(int seed=600;seed<800;seed++){
 mt19937 g(870000+seed+1000*d);Net n(d,g);
 const auto&orig=n.x[d];array<L,36> single;
 for(int i=0;i<36;i++)single[i]=n.run(1ULL<<i);
  vector<int> cases(256),order(36);iota(cases.begin(),cases.end(),0);iota(order.begin(),order.end(),0);
 shuffle(cases.begin(),cases.end(),g);B train;for(int i=0;i<128;i++)train.set(cases[i]);
 static ofstream collapse("local_collapse.csv");
 collapse<<d<<','<<seed<<','<<(orig[0]^orig[1] | (orig[0]^orig[2]) | (orig[0]^orig[3])).count()<<'\n';
 for(int outs:{1,4})for(int faults:{1,2}){
 shuffle(order.begin(),order.end(),g);Cut goal;for(int i=0;i<faults;i++)goal.set(order[i]);
 auto teacher=n.run(goal);B error=diff(orig,teacher,outs);
 if((error&train).none()||(error&~train).none())continue;
 auto log=[&](string mode,Cut c,int trials){
 B wrong=diff(n.run(c),teacher,outs);
 u<<d<<','<<seed<<','<<outs<<','<<faults<<','<<mode<<','<<(error&~train).count()<<','<<(error&~train&~wrong).count()<<','<<(~error&~train).count()<<','<<(~error&~train&wrong).count()<<','<<(c==goal)<<','<<c.count()<<','<<trials<<','<<(wrong&train).count()<<'\n';};
 log("frozen",{},0);
 shuffle(order.begin(),order.end(),g);
 // Only correct/incorrect for the whole output word. Per-edge paired replay.
 Cut c;int steps=0;
 for(int pass=0;pass<3;pass++){
 shuffle(order.begin(),order.end(),g);bool changed=false;
 for(int i:order){
 int before=(diff(n.run(c),teacher,outs)&train).count();
 Cut v=c;v.flip(i);int after=(diff(n.run(v),teacher,outs)&train).count();
 steps+=256;
 if(after<before){c=v;changed=true;}}
 if(!changed)break;
 }
 log("paired",c,steps);
 for(int budget:{32,128}){
 B sub;for(int k=0;k<budget;k++)sub.set(cases[k]);
 for(int m=0;m<3;m++){
 mt19937 rng(70000000+d*10000+seed);Cut a;int cost=0;
 for(int pass=0;pass<3;pass++){
 vector<int> idx(36);iota(idx.begin(),idx.end(),0);shuffle(idx.begin(),idx.end(),rng);
 for(int i:idx){
 Cut flip;if(m==0)flip.set(i);
 else for(int j=0;j<36;j++)if(rng()%36==0)flip.set(j);
 if(flip.none())continue;
 B old=diff(n.run(a),teacher,outs)&sub, next=diff(n.run(a^flip),teacher,outs)&sub;
 cost+=2*budget;
 if(m==2?next.count()<old.count():((next&~old).none()&&(old&~next).any()))a^=flip;
 }
 }
 log(string(m==0?"veto":m==1?"multi_veto":"multi_net")+to_string(budget),a,cost);
 }
 }
 // reuse the baseline reward for each example. Each trial gets a single success bit.
 for(int budget:{8,32,128}){
 Cut cur;int cost=0;B subset;for(int k=0;k<budget;k++)subset.set(cases[k]);
 for(int pass=0;pass<3;pass++){
 shuffle(order.begin(),order.end(),g);
 int base=(diff(n.run(cur),teacher,outs)&subset).count(), low=base,win=-1;
 for(int i:order){Cut v=cur;v.flip(i);
 int loss=(diff(n.run(v),teacher,outs)&subset).count();
 if(loss<low){low=loss;win=i;}}
 cost+=37*budget;
 if(win!=-1)cur.flip(win);
 if(!pass)log("once"+to_string(budget),cur,cost);
 if(win==-1)break;
 }
 log("best"+to_string(budget),cur,cost);
 }
 }
 }
}
