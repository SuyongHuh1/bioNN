#include "core.hpp"
int completed(NetRun&b,const vector<Path>&tasks,int n){
 int mask=0;
 for(int i=0;i<n;i++)mask|=b.walk(tasks[i],0,120)<<i;
 return mask;
}
void paths(int seed,NetRun&b){
 #include "../split/paths.inc"
 for(int lap=0;lap<2;lap++){
    for(int i=0;i<21;i++){
        b.trainPath(tasks[i]);b.finish();
        if(!lap&&i==6){snapshot();cout<<','<<completed(b,tasks,7);}
    }
    int e=0,r=0,f=0;
    for(auto&p:tasks){
        State z{};
        for(int j=0;j<6;j++)e+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
        r+=b.walk(p,2,3)&&b.walk(p,5,3);
        z={};int x=p.at(0);for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
        f+=x==p.at(3);
    }
    snapshot();cout<<','<<e<<','<<r<<','<<f<<','<<completed(b,tasks,21);
 }
}
int main(int argc,char**argv){
 gate='K';Limits cut{};int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==6);
 char p=argv[1][0];int count=atoi(argv[2]);
 for(int i=atoi(argv[3]);i<=atoi(argv[4]);i++){
    Task t(i,0);t.base=Analog(i,settings(),3);NetRun b(t,'K',cut);
    start(i,count,p);
    cout<<i<<','<<p<<','<<count<<','<<bits();
    num(b,i,3);testN(b);
    if(*argv[5]=='M'){
        b=NetRun(t,'K',cut);start(i,count,p);paths(i,b);
    }else{
        auto frozen=b;long long initial=bits();int prior=flips;
        paths(i,b);testN(b);
        for(int j=0;j<48;j++)route[j]=initial>>j&1;
        flips=prior;policy='B';paths(i,frozen);testN(frozen);
    }
    cout<<'\n';
 }
}
