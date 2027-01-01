#include "../../net.hpp"
#include "variants.hpp"
template<typename M> void run(int seed,int mode,Knob k){
    M base(seed,k,.25,.30);
    for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)base.see(a,g,(g+a/6)%4);
    for(int a:{0,1,2,3,6,7,8,9})base.see(a,6,1);
    for(int t=0;t<20;t++)base.rest();
    for(int dt:{1,400})for(int type:{2,3,4}){
        auto m=base;
        bool all=true;
        for(int t=0;t<(type==4?10:type*3);t++){
            int y=type==4?2:1+(t+1)%type;
            int prev=m.fires;
            for(int j=0;j<12;j++){
                int a=j%4;if(type==4&&a>=2)a+=4;
                m.see(a,6,y,t&&j==0?dt:1);
            }
            for(int i=0;i<5;i++)m.rest();
            bool own=true;
            for(int j=0;j<4;j++)own&=m.ask(type==4&&j>=2?j+4:j,6)==y;
            bool transfer=m.ask(4,6)==(type==4?1:y),keep=m.ask(10,6)==1;
            bool ok=own&&transfer&&keep;all&=ok;
            cout<<mode<<' '<<dt<<' '<<type<<' '<<t+1<<' '<<seed<<' '<<y<<' '<<own<<' '<<transfer<<' '<<keep<<' '<<ok<<' '<<all<<' '<<m.fires-prev<<'\n';
        }
    }
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

    int mode=atoi(argv[1]);
    for(int i=8001;i<=9000;i++){
        if(mode==0)run<Cell>(i,mode,k);
        if(mode==1)run<Latch>(i,mode,k);
        if(mode==2)run<Fixed>(i,mode,k);
    }
}
