#include "net_simple.hpp"
#include "fixed.hpp"
int main(int argc,char**argv){
 if(argc!=5)return 1;
 stage=atoi(argv[1]);bits=atoi(argv[2]);
 int first=atoi(argv[3]),N=atoi(argv[4]);
         Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

 if(stage==1){k.race=2;k.half=.25;k.jit=0;}
 for(int seed=first;seed<first+N;seed++){
    Fixed base(seed,k,.25,.30);
    for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)base.see(a,g,(g+a/6)%4);
    for(int a:{0,1,2,3,6,7,8,9})base.see(a,6,1);
    for(int t=0;t<20;t++)base.rest();
    bool init=true;for(int a:{0,1,2,3,4,10})init&=base.ask(a,6)==1;
    cout<<stage<<' '<<bits<<' '<<seed<<' '<<init;
    int retained=0;
    for(int type:{2,3,22,31,13,40,1}){
        auto m=base;bool all=true;
        vector<int> ids;
        if(type<10)ids={0,1,2,3};
        else{for(int a=0;a<type/10;a++)ids.push_back(a);for(int a=0;a<type%10;a++)ids.push_back(6+a);}
        int count=type==22?10:type>=10?1:type==1?6:type*3;
        for(int t=0;t<count;t++){
            int y=type>=10?2:1+(t+1)%max(2,type);
            for(int j=0;j<12;j++)m.see(ids[j%4],6,y,t&&j==0&&type!=1?400:1);
            for(int j=0;j<5;j++)m.rest();
            for(int a:ids)all&=m.ask(a,6)==y;
            all&=m.ask(4,6)==(type>=10&&type/10<3?1:y);
            all&=m.ask(10,6)==(type>=10&&type%10>=3?2:1);
        }
        cout<<' '<<all;
        for(int g=0;g<6;g++)for(int a=0;a<12;a++)retained+=m.ask(a,g)==(g+a/6)%4;
    }
    cout<<' '<<retained<<'\n';
 }
}
