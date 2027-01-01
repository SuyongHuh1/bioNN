#include "core.hpp"
 auto pred=[&](int i){
    State z{};int y=0;
    for(int j=0;j<4;j++)y+=b.m.step(dig(i,j),0,z)<<(2*j);
    return y;
 };
 int ev=0,carry=0,mask=0,n=0,fin=0,all=0;
 for(int x:train)ev+=pred(x)==2*x;
 for(int x:test){
    int y=pred(x);mask|=(y==2*x)<<n++;
    for(int j=1;j<4;j++)carry+=!((dig(y,j)^dig(2*x,j))&1);
 }
 for(int i:{9,11,13,15}){
    int x=i;bool ok=true;
    for(int j=1;j<=3;j++){x=pred(x);ok&=x==(i<<j);}
    fin+=x==8*i;all+=ok;
 }
 cout<<','<<ev<<','<<carry<<','<<mask<<','<<fin<<','<<all;
}
void paths(int seed,NetRun b){
 #include "paths.inc"
 for(int lap=0;lap<2;lap++){
    for(auto&p:tasks){b.trainPath(p);b.finish();}
    int e=0,r=0,f=0,mask=0,i=0;
    for(auto&p:tasks){
        State z{};
        for(int j=0;j<6;j++)e+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
        r+=b.walk(p,2,3)&&b.walk(p,5,3);
        z={};int x=p.at(0);for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
        f+=x==p.at(3);mask|=b.walk(p,0,120)<<i++;
    }
    cout<<','<<e<<','<<r<<','<<f<<','<<mask;
 }
}
int main(int argc,char**argv){
 gate='K';Limits cut{};int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==4);
 setMode(atoi(argv[1]));
 for(int i=atoi(argv[2]);i<=atoi(argv[3]);i++){
    Task t(i,0);t.base=Analog(i,settings(),3);NetRun b(t,'K',cut);
    cout<<i<<','<<mode;
    num(b,i,0);num(b,i,3);paths(i,b);cout<<'\n';
 }
}
