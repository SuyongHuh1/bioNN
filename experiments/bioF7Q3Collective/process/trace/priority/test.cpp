#include "core.hpp"
 cut(b,1,[&](int loss,int live){
    auto pred=[&](int x){
        State z{};int y=0;
        for(int j=0;j<4;j++)y+=b.m.step(dig(x,j),0,z)<<(2*j);
        return y;
    };
    int hit[2]{},nov=0,fin=0,all=0;
    for(int i:train)hit[label[i]==1]+=pred(i)==2*i;
    for(int i:test)nov+=pred(i)==2*i;
    for(int i=1;i<16;i+=2){
        int x=i;bool ok=true;
        for(int j=1;j<=3;j++){x=pred(x);ok&=x==(i<<j);}
        fin+=x==8*i;all+=ok;
    }
    cout<<seed<<','<<mode<<','<<tagArm<<",N,"<<loss<<','<<live<<','<<hit[1]<<','<<hit[0]<<','<<nov<<','<<fin<<','<<all<<'\n';
 });
}
void paths(int seed,NetRun b,int m){
 #include "../split/paths.inc"
 mt19937 tag(seed+1234);
 for(int j=0;j<21;j+=7)assignLabels({j,j+1,j+2,j+3,j+4,j+5,j+6},tag,2);
 auto done=[&](int j,int n){int k=0;for(int i=j;i<j+n;i++)k+=b.walk(tasks[i],0,120);return k;};
 int init=0,mid=0;
 for(int lap=0;lap<2;lap++)for(int i=0;i<21;i++){
    selectSignal(i);b.trainPath(tasks[i]);b.finish();
    if(!lap&&i==6)init=done(0,7);
    if(!lap&&i==20)mid=done(0,7);
 }
 if(m<=-10||(!m&&!tagArm)){
    cout<<seed<<','<<m<<",0,C,0,0";
    for(int cue=0;cue<3;cue++){
        int first=0,last=0,pair=0;
        for(auto&p:tasks){
            int n=0;
            for(int j:{2,5}){
                State z{};
                if(cue){b.m.step(p.a(cue==1?0:1),p.g,z);b.m.step(p.a(cue==1?1:0),p.g,z);}
                int x=p.at(j);bool ok=true;
                for(int k=0;k<3;k++){
                    x=b.m.step(4*p.c+x,p.g,z);ok&=x==p.at(j+k+1);
                    if(k==1)first+=ok;
                }
                last+=ok;n+=ok;
            }
            pair+=n==2;
        }
        cout<<','<<first<<','<<last<<','<<pair;
    }
    cout<<'\n';
 }
 if(m<=-10)return;
 cut(b,7,[&](int loss,int live){
    int v[2][4]{};
    for(int i=0;i<21;i++){
        auto&p=tasks[i];auto &a=v[label[i]!=1];State z{};
        for(int j=0;j<6;j++)a[0]+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
        a[1]+=b.walk(p,2,3)&&b.walk(p,5,3);
        z={};int x=p.at(0);
        for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
        a[2]+=x==p.at(3);a[3]+=b.walk(p,0,120);
    }
    cout<<seed<<','<<m<<','<<tagArm<<",P,"<<loss<<','<<live;
    for(auto&a:v)for(int x:a)cout<<','<<x;
    cout<<','<<init<<','<<mid<<','<<done(0,7)<<','<<done(14,7)<<'\n';
 });
}
int main(int argc,char**argv){
 gate='K';Limits cut{};int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==5);
 int m=atoi(argv[1]);tagArm=atoi(argv[2]);
 for(int i=atoi(argv[3]);i<=atoi(argv[4]);i++){
    setMode(m<=-10?-2:m);
    if(m<=-10){for(int d=0;d<48;d++)route[d]=d< -m;mt19937 r(i+827);shuffle(route,route+48,r);}
    Task t(i,0);t.base=Analog(i,settings(),3);NetRun b(t,'K',cut);
    if(m>-10)num(b,i,3);
    paths(i,b,m);
 }
}
